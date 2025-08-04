from flask import current_app
from typing import Dict, Any, List
from app.services.session_manager import SessionManager
from app.services.agricultural_service import AgriculturalService

class USSDHandler:
    """
    USSD request handler with intelligent navigation and state management
    
    Handles the complex state machine of USSD interactions:
    1. Menu navigation with * separators
    2. Session state preservation
    3. Service routing based on user choices
    4. Error recovery and fallback options
    """
    
    def __init__(self):
        self.agricultural_service = AgriculturalService()
    
    def handle_request(self, session_id: str, phone_number: str, text: str) -> str:
        """
        Main USSD request handler
        
        USSD Request Flow:
        1. *123# -> text=""  (initial request)
        2. User selects 1 -> text="1"
        3. User selects 2 -> text="1*2"
        4. User types "help" -> text="1*2*help"
        """
        try:
            # Initialize session manager
            session_manager = SessionManager(current_app.redis) if current_app.redis else None
            
            if not session_manager:
                return "END Empeereza teriwo. Webale oggezeko."
            
            # Get or create session
            session_data = session_manager.get_session(session_id)
            if not session_data:
                session_data = session_manager.create_session(session_id, phone_number)
                current_app.logger.info(f"Created new USSD session: {session_id} for {phone_number}")
            
            # Critical: Extend session timeout on every interaction
            session_manager.extend_session(session_id)
            
            # Parse user input into navigation structure
            user_input = self._parse_input(text)
            
            # Route to appropriate handler based on navigation depth
            response = self._route_request(user_input, session_data.to_dict(), session_manager)
            
            current_app.logger.info(f"USSD Response for {phone_number}: {response[:50]}...")
            return response
            
        except Exception as e:
            current_app.logger.error(f"USSD Handler Error for {session_id}: {str(e)}")
            return "END Waliwo ensobi. Webale oggezeko."
    
    def _parse_input(self, text: str) -> Dict[str, Any]:
        """Parse USSD input text into structured navigation data"""
        if not text:
            return {'type': 'initial', 'path': [], 'depth': 0}
        
        path = text.split('*')
        return {
            'type': 'navigation',
            'path': path,
            'depth': len(path),
            'current_input': path[-1] if path else '',
            'full_text': text
        }
    
    def _route_request(self, user_input: Dict[str, Any], session_data: Dict[str, Any], session_manager: SessionManager) -> str:
        """Route request to appropriate handler based on navigation depth"""
        path = user_input.get('path', [])
        depth = user_input.get('depth', 0)
        
        if depth == 0:
            # Initial request - show main menu
            return self._get_main_menu()
        
        elif depth == 1:
            # Main category selection
            return self._handle_main_menu_selection(path[0], session_data, session_manager)
        
        elif depth == 2:
            # Sub-category selection
            return self._handle_sub_menu_selection(path[0], path[1], session_data, session_manager)
        
        else:
            # Custom input or deep navigation
            return self._handle_deep_navigation(path, session_data, session_manager)
    
    def _get_main_menu(self) -> str:
        """Generate main menu with welcoming message"""
        return ("CON Karibu ku Ganda-Gemma!\n"
                "Londoola ekikwata ku ggwe:\n"
                "1. Obulimi\n"
                "2. Obulamu\n"
                "3. Ebyenjigiriza\n"
                "4. Kyuusa olulimi\n"
                "0. Vaayo")
    
    def _handle_main_menu_selection(self, selection: str, session_data: Dict[str, Any], session_manager: SessionManager) -> str:
        """Handle main menu selection"""
        if selection == '1':
            # Agriculture service
            session_data['service_type'] = 'agricultural'
            session_manager.update_session(session_data['session_id'], session_data)
            return self.agricultural_service.get_main_menu()
        
        elif selection == '2':
            # Health service (placeholder)
            return ("CON Empeereza y'obulamu:\n"
                    "1. Ebibuuzo by'obulamu\n"
                    "2. Amagezi g'obulamu\n"
                    "3. Ddagala\n"
                    "0. Ddayo")
        
        elif selection == '3':
            # Education service (placeholder)
            return ("CON Ebyenjigiriza:\n"
                    "1. Okubala\n"
                    "2. Okusoma\n"
                    "3. Sayansi\n"
                    "0. Ddayo")
        
        elif selection == '4':
            # Language selection
            return ("CON Londoola olulimi:\n"
                    "1. Luganda\n"
                    "2. English\n"
                    "0. Ddayo")
        
        elif selection == '0':
            # Exit
            session_manager.delete_session(session_data['session_id'])
            return "END Webale okukozesa Ganda-Gemma!"
        
        else:
            return "END Tewaaliwo. Webale."
    
    def _handle_sub_menu_selection(self, main_selection: str, sub_selection: str, session_data: Dict[str, Any], session_manager: SessionManager) -> str:
        """Handle sub-menu selections"""
        
        if main_selection == '1':  # Agriculture
            if sub_selection == '6':
                # Custom question prompt
                return "CON Wandiika ekibuuzo kyo ku by'obulimi:"
            elif sub_selection == '0':
                # Back to main menu
                return self._get_main_menu()
            else:
                # Quick topic selection
                response = self.agricultural_service.handle_quick_topic(sub_selection, session_data)
                
                # Log interaction for analytics
                topic_name = self.agricultural_service.quick_topics.get(sub_selection, 'Unknown')
                session_manager.add_to_conversation(
                    session_data['session_id'],
                    f"Selected topic: {topic_name}",
                    response
                )
                
                return response
        
        elif main_selection == '4':  # Language selection
            if sub_selection == '1':
                session_data['language'] = 'luganda'
                session_manager.update_session(session_data['session_id'], session_data)
                return "END Olulimi lukyusiddwa ku Luganda. Webale!"
            elif sub_selection == '2':
                session_data['language'] = 'english'
                session_manager.update_session(session_data['session_id'], session_data)
                return "END Language changed to English. Thank you!"
            elif sub_selection == '0':
                return self._get_main_menu()
        
        # Default fallback
        return "END Tewaaliwo. Webale."
    
    def _handle_deep_navigation(self, path: List[str], session_data: Dict[str, Any], session_manager: SessionManager) -> str:
        """Handle deep navigation and custom input"""
        
        # Check if this is agricultural custom question
        if len(path) >= 3 and path[0] == '1' and path[1] == '6':
            # Agricultural custom question
            question = '*'.join(path[2:])  # Reconstruct the question from path
            
            # Check for emergency
            if self.agricultural_service.detect_emergency(question):
                emergency_response = self.agricultural_service.get_emergency_response(
                    question, 
                    session_data.get('language', 'luganda')
                )
                response = f"END YAMBI: {emergency_response}"
            else:
                response = self.agricultural_service.handle_custom_question(question, session_data)
            
            # Log interaction
            session_manager.add_to_conversation(
                session_data['session_id'],
                question,
                response
            )
            
            return response
        
        # Default fallback for other deep navigation
        return "END Tewaaliwo. Webale oggezeko."
    
    def _format_response(self, response: str, max_length: int = 140) -> str:
        """Format response for USSD character limits"""
        if len(response) <= max_length:
            return response
        
        # Try to cut at word boundary
        words = response.split()
        formatted = ""
        
        for word in words:
            if len(formatted + word + ' ') <= max_length - 3:  # Reserve space for '...'
                formatted += word + ' '
            else:
                break
        
        return formatted.strip() + '...' if formatted else response[:max_length-3] + '...'
    
    def _validate_input(self, input_text: str) -> bool:
        """Validate user input for security and format"""
        if not input_text:
            return True  # Empty input is valid (initial request)
        
        # Check length (USSD has limits)
        if len(input_text) > 500:
            return False
        
        # Check for malicious patterns (basic validation)
        malicious_patterns = ['<script', 'javascript:', 'onclick=', 'onerror=']
        input_lower = input_text.lower()
        
        for pattern in malicious_patterns:
            if pattern in input_lower:
                return False
        
        return True