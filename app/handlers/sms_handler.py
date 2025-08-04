import africastalking
from flask import current_app
from typing import Dict, Any, Optional
from app.services.session_manager import SessionManager
from app.services.agricultural_service import AgriculturalService
from app.services.ai_service import AIService

class SMSHandler:
    """
    SMS conversation handler with intelligent service routing
    
    Handles:
    1. Automatic service type detection from message content
    2. Conversation continuity across multiple SMS exchanges
    3. Emergency detection and prioritization
    4. Response formatting for SMS character limits
    """
    
    def __init__(self):
        self.agricultural_service = AgriculturalService()
        self.ai_service = AIService()
        
        # Initialize Africa's Talking
        username = current_app.config.get('AT_USERNAME')
        api_key = current_app.config.get('AT_API_KEY')
        
        if username and api_key:
            africastalking.initialize(username, api_key)
            self.sms = africastalking.SMS
        else:
            self.sms = None
            current_app.logger.warning("Africa's Talking not configured for SMS")
    
    def handle_incoming_sms(self, phone_number: str, message: str, message_id: str = None) -> Dict[str, Any]:
        """
        Handle incoming SMS message
        
        Args:
            phone_number: Sender's phone number
            message: SMS message content
            message_id: Unique message identifier
            
        Returns:
            Dict with processing results
        """
        try:
            # Validate and sanitize input
            if not self._validate_input(message):
                return {
                    'success': False,
                    'error': 'Invalid input',
                    'response_sent': False
                }
            
            message = self._sanitize_input(message)
            
            # Initialize session manager
            session_manager = SessionManager(current_app.redis) if current_app.redis else None
            
            if not session_manager:
                # Fallback without session management
                return self._handle_without_session(phone_number, message)
            
            # Get or create SMS session (different from USSD sessions)
            session_id = f"sms_{phone_number}_{message_id or 'default'}"
            session_data = session_manager.get_session(session_id)
            
            if not session_data:
                # Create new SMS session
                session_data = session_manager.create_session(
                    session_id, 
                    phone_number, 
                    self._detect_service_type(message)
                )
            
            # Detect service type from message if not already set
            if session_data.service_type == 'main':
                session_data.service_type = self._detect_service_type(message)
                session_manager.update_session(session_id, session_data)
            
            # Generate response based on service type
            response = self._generate_response(message, session_data, session_manager)
            
            # Send SMS response
            sms_sent = self._send_sms_response(phone_number, response)
            
            # Log interaction for analytics
            if session_manager:
                session_manager.add_to_conversation(session_id, message, response)
            
            return {
                'success': True,
                'service_type': session_data.service_type,
                'response': response,
                'response_sent': sms_sent,
                'session_id': session_id
            }
            
        except Exception as e:
            current_app.logger.error(f"SMS Handler Error for {phone_number}: {str(e)}")
            
            # Send error response
            error_response = "Waliwo ensobi. Webale oggezeko." 
            self._send_sms_response(phone_number, error_response)
            
            return {
                'success': False,
                'error': str(e),
                'response_sent': True
            }
    
    def _detect_service_type(self, message: str) -> str:
        """Automatically detect service type from message content"""
        message_lower = message.lower()
        
        # Agricultural keywords
        agricultural_keywords = [
            'crop', 'farm', 'plant', 'harvest', 'disease', 'pest', 'fertilizer',
            'seeds', 'irrigation', 'weather', 'soil', 'market', 'price',
            # Luganda agricultural terms
            'obulimi', 'ebimera', 'okusimba', 'okukungula', 'obulwadde', 
            'ebiragalalagala', 'ettaka', 'enkuba', 'ddobo', 'kasooli', 'nakati'
        ]
        
        # Health keywords
        health_keywords = [
            'health', 'sick', 'medicine', 'doctor', 'hospital', 'pain', 'fever',
            'cough', 'headache', 'treatment', 'clinic', 'symptoms',
            # Luganda health terms
            'obulamu', 'obulwadde', 'ddagala', 'musawo', 'eddwaliro', 
            'obubune', 'omusujja', 'omutwe', 'okujjanjaba'
        ]
        
        # Education keywords
        education_keywords = [
            'school', 'learn', 'study', 'math', 'science', 'reading', 'writing',
            'homework', 'exam', 'student', 'teacher', 'education',
            # Luganda education terms
            'essomero', 'okuyiga', 'okusoma', 'okuwandiika', 'ekizikiza',
            'omuyizi', 'omusomesa', 'ebyenjigiriza'
        ]
        
        # Count keyword matches
        agri_count = sum(1 for keyword in agricultural_keywords if keyword in message_lower)
        health_count = sum(1 for keyword in health_keywords if keyword in message_lower)
        edu_count = sum(1 for keyword in education_keywords if keyword in message_lower)
        
        # Return service with highest keyword count
        if agri_count > health_count and agri_count > edu_count:
            return 'agricultural'
        elif health_count > edu_count:
            return 'health'
        elif edu_count > 0:
            return 'education'
        else:
            return 'agricultural'  # Default to agricultural for Uganda context
    
    def _generate_response(self, message: str, session_data, session_manager: SessionManager) -> str:
        """Generate appropriate response based on service type and context"""
        
        # Check for emergency first
        if self._is_emergency(message, session_data.service_type):
            return self._handle_emergency(message, session_data)
        
        # Handle based on service type
        if session_data.service_type == 'agricultural':
            return self._handle_agricultural_sms(message, session_data)
        
        elif session_data.service_type == 'health':
            return self._handle_health_sms(message, session_data)
        
        elif session_data.service_type == 'education':
            return self._handle_education_sms(message, session_data)
        
        else:
            # General AI response
            return self._handle_general_sms(message, session_data)
    
    def _handle_agricultural_sms(self, message: str, session_data) -> str:
        """Handle agricultural SMS with domain expertise"""
        
        # Check for emergency
        if self.agricultural_service.detect_emergency(message):
            emergency_response = self.agricultural_service.get_emergency_response(
                message, session_data.language
            )
            return f"YAMBI: {emergency_response}"
        
        # Use agricultural service for response
        response = self.agricultural_service.handle_custom_question(message, session_data.to_dict())
        
        # Remove "END" prefix from USSD response for SMS
        if response.startswith("END "):
            response = response[4:]
        
        return self._format_sms_response(response)
    
    def _handle_health_sms(self, message: str, session_data) -> str:
        """Handle health-related SMS (placeholder implementation)"""
        
        # Use AI service with health-specific prompts
        ai_result = self.ai_service.generate_response(
            prompt=message,
            service_type='health',
            language=session_data.language,
            max_length=160
        )
        
        if ai_result['success']:
            # Always append doctor recommendation for health queries
            response = ai_result['response']
            if session_data.language == 'luganda':
                response += "\n\nGenda ewa musawo."
            else:
                response += "\n\nSee a doctor."
            return response
        else:
            return ai_result['response']  # Error message
    
    def _handle_education_sms(self, message: str, session_data) -> str:
        """Handle education-related SMS (placeholder implementation)"""
        
        ai_result = self.ai_service.generate_response(
            prompt=message,
            service_type='education',
            language=session_data.language,
            max_length=160
        )
        
        return ai_result['response']
    
    def _handle_general_sms(self, message: str, session_data) -> str:
        """Handle general SMS queries"""
        
        ai_result = self.ai_service.generate_response(
            prompt=message,
            service_type='general',
            language=session_data.language,
            max_length=160
        )
        
        return ai_result['response']
    
    def _handle_without_session(self, phone_number: str, message: str) -> Dict[str, Any]:
        """Handle SMS without session management (fallback)"""
        
        service_type = self._detect_service_type(message)
        
        # Simple AI response without session context
        ai_result = self.ai_service.generate_response(
            prompt=message,
            service_type=service_type,
            language='luganda',  # Default
            max_length=160
        )
        
        response = ai_result['response']
        sms_sent = self._send_sms_response(phone_number, response)
        
        return {
            'success': True,
            'service_type': service_type,
            'response': response,
            'response_sent': sms_sent
        }
    
    def _send_sms_response(self, phone_number: str, message: str) -> bool:
        """Send SMS response using Africa's Talking"""
        if not self.sms:
            current_app.logger.warning("SMS service not available")
            return False
        
        try:
            # Format phone number
            if not phone_number.startswith('+'):
                phone_number = '+' + phone_number
            
            # Send SMS
            response = self.sms.send(message, [phone_number])
            
            # Check if SMS was sent successfully
            if response['SMSMessageData']['Recipients']:
                recipient = response['SMSMessageData']['Recipients'][0]
                if recipient['status'] == 'Success':
                    current_app.logger.info(f"SMS sent successfully to {phone_number}")
                    return True
                else:
                    current_app.logger.error(f"SMS failed to {phone_number}: {recipient['status']}")
                    return False
            
            return False
            
        except Exception as e:
            current_app.logger.error(f"Error sending SMS to {phone_number}: {str(e)}")
            return False
    
    def _format_sms_response(self, response: str, max_length: int = 160) -> str:
        """Format response for SMS character limits"""
        if len(response) <= max_length:
            return response
        
        # Try to cut at sentence boundary
        sentences = response.split('. ')
        formatted = ""
        
        for sentence in sentences:
            potential = formatted + sentence + '. '
            if len(potential) <= max_length - 3:  # Reserve space for '...'
                formatted = potential
            else:
                break
        
        if formatted:
            return formatted.strip()
        
        # Fallback: cut at word boundary
        words = response.split()
        formatted = ""
        
        for word in words:
            potential = formatted + word + ' '
            if len(potential) <= max_length - 3:
                formatted = potential
            else:
                break
        
        return formatted.strip() + '...' if formatted else response[:max_length-3] + '...'
    
    def _is_emergency(self, message: str, service_type: str) -> bool:
        """Detect if message indicates emergency"""
        emergency_keywords = [
            'urgent', 'emergency', 'help', 'dying', 'critical', 'severe',
            'yambi', 'ewuunyisa', 'yanguwa'
        ]
        
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in emergency_keywords)
    
    def _handle_emergency(self, message: str, session_data) -> str:
        """Handle emergency messages with priority response"""
        
        if session_data.service_type == 'agricultural':
            return self.agricultural_service.get_emergency_response(message, session_data.language)
        
        elif session_data.service_type == 'health':
            if session_data.language == 'luganda':
                return "YAMBI: Genda ewa eddwaliro amangu oba yita 911."
            else:
                return "EMERGENCY: Go to hospital immediately or call 911."
        
        else:
            if session_data.language == 'luganda':
                return "YAMBI: Yita bamulundi ba gavumenti 911 oba genda ewa empeereza ezirimu."
            else:
                return "EMERGENCY: Call emergency services 911 or go to nearest service center."
    
    def _validate_input(self, message: str) -> bool:
        """Validate SMS input"""
        if not message or len(message.strip()) == 0:
            return False
        
        if len(message) > 1000:  # Reasonable SMS limit
            return False
        
        return True
    
    def _sanitize_input(self, message: str) -> str:
        """Sanitize SMS input"""
        # Remove potential harmful characters but keep most text intact
        # SMS is more lenient than web input
        return message.strip()[:500]  # Limit length