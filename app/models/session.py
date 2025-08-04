from datetime import datetime
from typing import Dict, Any, Optional

class SessionData:
    """Session data model for USSD/SMS conversations"""
    
    def __init__(self, session_id: str, phone_number: str, service_type: str = 'main'):
        self.session_id = session_id
        self.phone_number = phone_number
        self.service_type = service_type
        self.created_at = datetime.utcnow()
        self.last_activity = datetime.utcnow()
        self.conversation_history = []
        self.current_menu = 'main'
        self.user_data = {}
        self.language = 'luganda'
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert session to dictionary for Redis storage"""
        return {
            'session_id': self.session_id,
            'phone_number': self.phone_number,
            'service_type': self.service_type,
            'created_at': self.created_at.isoformat(),
            'last_activity': self.last_activity.isoformat(),
            'conversation_history': self.conversation_history,
            'current_menu': self.current_menu,
            'user_data': self.user_data,
            'language': self.language
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SessionData':
        """Create session from dictionary data"""
        session = cls(
            session_id=data['session_id'],
            phone_number=data['phone_number'],
            service_type=data.get('service_type', 'main')
        )
        
        # Parse timestamps
        if 'created_at' in data:
            session.created_at = datetime.fromisoformat(data['created_at'])
        if 'last_activity' in data:
            session.last_activity = datetime.fromisoformat(data['last_activity'])
        
        # Set other attributes
        session.conversation_history = data.get('conversation_history', [])
        session.current_menu = data.get('current_menu', 'main')
        session.user_data = data.get('user_data', {})
        session.language = data.get('language', 'luganda')
        
        return session
    
    def add_conversation_exchange(self, user_input: str, ai_response: str):
        """Add a conversation exchange to history"""
        exchange = {
            'timestamp': datetime.utcnow().isoformat(),
            'user_input': user_input,
            'ai_response': ai_response
        }
        self.conversation_history.append(exchange)
        
        # Keep only last 5 exchanges
        if len(self.conversation_history) > 5:
            self.conversation_history = self.conversation_history[-5:]
        
        self.last_activity = datetime.utcnow()
    
    def update_menu(self, menu: str):
        """Update current menu state"""
        self.current_menu = menu
        self.last_activity = datetime.utcnow()