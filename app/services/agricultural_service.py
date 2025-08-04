from typing import Dict, Any, List
from .ai_service import AIService
import json
import os
from datetime import datetime

class AgriculturalService:
    """
    Agricultural domain service with specialized farming knowledge
    
    Handles:
    1. Crop-specific advice and timing
    2. Disease and pest identification
    3. Weather-dependent recommendations
    4. Market price information
    5. Seasonal farming calendars
    """
    
    def __init__(self):
        self.ai_service = AIService()
        self.content = self._load_content()
        
        # Quick-access topics optimized for common farmer questions
        self.quick_topics = {
            '1': 'Emmere z\'amakungula',      # Harvest timing
            '2': 'Obulwadde bw\'ebimera',    # Plant diseases
            '3': 'Ebiragalalagala n\'eddagala', # Pesticides
            '4': 'Embeera y\'obudde',        # Weather
            '5': 'Bbeeyi z\'ebyamaguzi'      # Market prices
        }
        
        # Ugandan agricultural calendar
        self.planting_calendar = {
            'kasooli': {'plant': [3, 4, 9, 10], 'harvest': [6, 7, 12, 1]},
            'ddobo': {'plant': [3, 4], 'harvest': [8, 9]},
            'nakati': {'plant': [2, 3, 8, 9], 'harvest': [5, 6, 11, 12]}
        }
    
    def _load_content(self) -> Dict[str, Any]:
        """Load pre-built agricultural knowledge base"""
        try:
            content_path = os.path.join(os.path.dirname(__file__), '../../data/content/agricultural_content.json')
            with open(content_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            # Graceful degradation - service works without static content
            return {}
    
    def get_main_menu(self) -> str:
        """Generate main agricultural menu"""
        menu = "CON Londoola ku by'obulimi:\n"
        for key, topic in self.quick_topics.items():
            menu += f"{key}. {topic}\n"
        menu += "6. Buuza ekibuuzo\n0. Ddayo"
        return menu
    
    def handle_quick_topic(self, topic_id: str, session_data: Dict[str, Any]) -> str:
        """Handle quick topic selection with contextual responses"""
        if topic_id not in self.quick_topics:
            return "END Tewaaliwo. Webale."
        
        # Get seasonal context
        seasonal_context = self._get_seasonal_context(topic_id)
        
        # Check for pre-built content
        quick_topics = self.content.get('quick_topics', {})
        if topic_id in quick_topics:
            base_response = quick_topics[topic_id]['summary']
            if seasonal_context:
                response = f"{base_response}\n\n{seasonal_context}"
            else:
                response = base_response
        else:
            # Generate with AI
            topic = self.quick_topics[topic_id]
            prompt = f"Ntegeeza ku {topic}"
            if seasonal_context:
                prompt += f". Olwa kiseera kino: {seasonal_context}"
            
            ai_result = self.ai_service.generate_response(
                prompt=prompt,
                service_type='agricultural',
                language=session_data.get('language', 'luganda'),
                max_length=140
            )
            response = ai_result['response']
        
        return f"END {response}\n\nWebale okukozesa ekiseera."
    
    def handle_custom_question(self, question: str, session_data: Dict[str, Any]) -> str:
        """Handle custom agricultural questions with full AI processing"""        
        # Build conversation context
        context = self._build_context(session_data.get('conversation_history', []))
        
        # Identify crop mentioned for targeted advice
        mentioned_crops = self._identify_crops(question)
        crop_context = ""
        if mentioned_crops:
            crop_context = f"Ebimera ebyogerwako: {', '.join(mentioned_crops)}. "
        
        # Add seasonal context
        seasonal_info = self._get_current_season_advice()
        
        # Enhanced prompt with all context
        enhanced_prompt = f"{crop_context}{question}"
        if seasonal_info:
            enhanced_prompt += f"\n\nEkiseera kino: {seasonal_info}"
        
        ai_result = self.ai_service.generate_response(
            prompt=enhanced_prompt,
            context=context,
            service_type='agricultural',
            language=session_data.get('language', 'luganda')
        )
        
        if not ai_result['success']:
            return "END Waliwo ensobi. Webale oggezeko.\n\nWebale okukozesa."
        
        return f"END {ai_result['response']}\n\nWebale okukozesa ekiseera."
    
    def _get_seasonal_context(self, topic_id: str) -> str:
        """Get season-appropriate context for farming advice"""
        current_month = datetime.now().month
        
        if topic_id == '1':  # Harvest timing
            if current_month in [6, 7, 8]:
                return "Kiseera kya kukungula. Weekuume emmere mulungi."
            elif current_month in [11, 12, 1]:
                return "Ekiseera eky'okukungula ekyo kyokubiri."
        
        elif topic_id == '4':  # Weather
            if current_month in [3, 4, 5]:
                return "Ekiseera ky'enkuba ezissooka. Kiseera kya kusimba."
            elif current_month in [9, 10, 11]:
                return "Ekiseera ky'enkuba ezokubiri."
            else:
                return "Ekiseera ky'ekyeya. Teeka amazzi ku by'onaasimba."
        
        return ""
    
    def _identify_crops(self, question: str) -> List[str]:
        """Identify crops mentioned in question for targeted advice"""
        common_crops = {
            'kasooli': ['kasooli', 'beans', 'ebijjanjalo'],
            'ddobo': ['ddobo', 'maize', 'corn'],
            'nakati': ['nakati', 'vegetables', 'enva'],
            'munyeera': ['munyeera', 'tomatoes'],
            'ebinyeebwa': ['ebinyeebwa', 'bananas', 'matooke']
        }
        
        question_lower = question.lower()
        identified = []
        
        for main_crop, variations in common_crops.items():
            if any(variant in question_lower for variant in variations):
                identified.append(main_crop)
        
        return identified
    
    def _build_context(self, conversation_history: List[Dict[str, Any]]) -> str:
        """Build conversation context for continuity"""
        if not conversation_history:
            return ""
        
        context_parts = []
        for exchange in conversation_history[-3:]:  # Last 3 exchanges
            context_parts.append(f"Kibuuzo: {exchange['user_input']}")
            context_parts.append(f"Ddamu: {exchange['ai_response']}")
        
        return "\n".join(context_parts)
    
    def _get_current_season_advice(self) -> str:
        """Get current season farming advice"""
        current_month = datetime.now().month
        
        seasonal_calendar = self.content.get('seasonal_calendar', {})
        month_names = {
            1: 'january', 2: 'february', 3: 'march', 4: 'april',
            5: 'may', 6: 'june', 7: 'july', 8: 'august',
            9: 'september', 10: 'october', 11: 'november', 12: 'december'
        }
        
        current_month_name = month_names.get(current_month, 'march')
        month_data = seasonal_calendar.get(current_month_name, {})
        
        if month_data:
            activities = month_data.get('activities', [])
            if activities:
                return f"Emirimu gya mwezi guno: {', '.join(activities[:2])}"
        
        # Fallback seasonal advice
        if current_month in [3, 4, 5]:
            return "Enkuba ezissooka. Kiseera kya kusimba ddobo, kasooli."
        elif current_month in [9, 10, 11]:
            return "Enkuba ezokubiri. Kiseera kya kusimba ebimera ebikyamyaavu."
        else:
            return "Ekiseera ky'ekyeya. Weekuume amazzi ku by'osimbye."
    
    def get_weather_info(self, location: str = "Uganda") -> str:
        """Get weather information (placeholder for weather API integration)"""
        current_month = datetime.now().month
        
        if current_month in [3, 4, 5, 9, 10, 11]:
            return "Embeera y'obudde leero: Enkuba entono ejja. Kirungi okurimanga."
        else:
            return "Embeera y'obudde leero: Ekyeya. Fukirira amazzi ku by'osimbye."
    
    def get_market_prices(self, crop: str = "") -> str:
        """Get current market prices (placeholder for market API integration)"""
        # Sample prices (would be live data in production)
        prices = {
            'ddobo': 'UGX 2,500/kg',
            'kasooli': 'UGX 1,800/kg', 
            'nakati': 'UGX 3,200/kg',
            'munyeera': 'UGX 2,800/kg'
        }
        
        if crop.lower() in prices:
            return f"Bbeeyi ya {crop}: {prices[crop.lower()]}"
        else:
            price_list = "\n".join([f"{crop}: {price}" for crop, price in prices.items()])
            return f"Bbeeyi z'emmere leero:\n{price_list}"
    
    def detect_emergency(self, question: str) -> bool:
        """Detect if question indicates an emergency situation"""
        emergency_keywords = [
            'dying', 'dead', 'disease', 'pest', 'outbreak', 'urgent',
            'help', 'emergency', 'dying crops', 'failed harvest',
            'kufuuka', 'bulwadde', 'biwuka', 'yambi'
        ]
        
        question_lower = question.lower()
        return any(keyword in question_lower for keyword in emergency_keywords)
    
    def get_emergency_response(self, question: str, language: str = 'luganda') -> str:
        """Generate emergency response for urgent agricultural issues"""
        emergency_responses = self.content.get('emergency_responses', {})
        
        question_lower = question.lower()
        
        # Detect type of emergency
        if any(word in question_lower for word in ['drought', 'dry', 'ekyeya']):
            response_data = emergency_responses.get('drought', {})
        elif any(word in question_lower for word in ['flood', 'water', 'amazzi']):
            response_data = emergency_responses.get('floods', {})
        elif any(word in question_lower for word in ['pest', 'insect', 'biwuka']):
            response_data = emergency_responses.get('pests', {})
        else:
            # General emergency response
            if language == 'luganda':
                return "Kino kya yambi. Raga omulimi omukulu oba extension officer amangu."
            else:
                return "This is urgent. Contact agricultural extension officer immediately."
        
        return response_data.get(language, response_data.get('english', 'Contact agricultural extension officer.'))