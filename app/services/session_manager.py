import json
import redis
from datetime import datetime, timedelta
from typing import Dict, Optional, Any, List
from app.models.session import SessionData

class SessionManager:
    """Manages user sessions with automatic cleanup and context preservation"""
    
    def __init__(self, redis_client: redis.Redis, timeout: int = 180):
        """
        Initialize session manager
        
        Args:
            redis_client: Redis connection for fast storage
            timeout: Session timeout in seconds (180s = 3min for USSD limit)
        """
        self.redis = redis_client
        self.timeout = timeout
    
    def create_session(self, session_id: str, phone_number: str, service_type: str = 'main') -> SessionData:
        """
        Create a new user session
        
        Args:
            session_id: Unique identifier from Africa's Talking
            phone_number: For SMS responses and user identification
            service_type: Determines which AI service to use
            
        Returns:
            SessionData object
        """
        session_data = SessionData(session_id, phone_number, service_type)
        
        # Store in Redis with automatic expiration
        self.redis.setex(
            f"session:{session_id}",
            self.timeout,
            json.dumps(session_data.to_dict())
        )
        
        return session_data
    
    def get_session(self, session_id: str) -> Optional[SessionData]:
        """
        Retrieve session data
        
        Returns None if session expired or doesn't exist
        """
        try:
            session_json = self.redis.get(f"session:{session_id}")
            if session_json:
                session_dict = json.loads(session_json)
                return SessionData.from_dict(session_dict)
        except Exception as e:
            # Log error but don't crash - graceful degradation
            print(f"Error retrieving session {session_id}: {str(e)}")
        
        return None
    
    def update_session(self, session_id: str, session_data: SessionData) -> bool:
        """
        Update session data and refresh timeout
        
        Args:
            session_id: Session identifier
            session_data: Updated session data
            
        Returns:
            bool: Success status
        """
        try:
            session_data.last_activity = datetime.utcnow()
            
            # Reset the expiration timer
            self.redis.setex(
                f"session:{session_id}",
                self.timeout,
                json.dumps(session_data.to_dict())
            )
            return True
        except Exception as e:
            print(f"Error updating session {session_id}: {str(e)}")
            return False
    
    def add_to_conversation(self, session_id: str, user_input: str, ai_response: str) -> bool:
        """
        Add exchange to conversation history for AI context
        
        Args:
            session_id: Session identifier
            user_input: User's input text
            ai_response: AI's response text
            
        Returns:
            bool: Success status
        """
        session_data = self.get_session(session_id)
        if session_data:
            session_data.add_conversation_exchange(user_input, ai_response)
            return self.update_session(session_id, session_data)
        return False
    
    def extend_session(self, session_id: str) -> bool:
        """
        Extend session timeout - called on every user interaction
        
        Critical for USSD where users may take time to type responses
        """
        try:
            return bool(self.redis.expire(f"session:{session_id}", self.timeout))
        except Exception:
            return False
    
    def delete_session(self, session_id: str) -> bool:
        """
        Explicitly delete session (user chose to exit)
        """
        try:
            return bool(self.redis.delete(f"session:{session_id}"))
        except Exception:
            return False
    
    def get_user_sessions(self, phone_number: str) -> List[SessionData]:
        """
        Get all active sessions for a user
        
        Useful for SMS where multiple conversations are possible
        """
        sessions = []
        try:
            pattern = "session:*"
            for key in self.redis.scan_iter(match=pattern):
                session_json = self.redis.get(key)
                if session_json:
                    session_dict = json.loads(session_json)
                    if session_dict.get('phone_number') == phone_number:
                        sessions.append(SessionData.from_dict(session_dict))
        except Exception as e:
            print(f"Error retrieving user sessions for {phone_number}: {str(e)}")
        
        return sessions
    
    def cleanup_expired_sessions(self) -> int:
        """
        Manual cleanup of expired sessions (Redis handles this automatically)
        
        Returns:
            int: Number of sessions cleaned up
        """
        # Redis handles expiration automatically, but this method
        # can be used for manual cleanup or statistics
        count = 0
        try:
            pattern = "session:*"
            for key in self.redis.scan_iter(match=pattern):
                ttl = self.redis.ttl(key)
                if ttl == -1:  # No expiration set
                    self.redis.expire(key, self.timeout)
                elif ttl == -2:  # Key doesn't exist
                    count += 1
        except Exception as e:
            print(f"Error during session cleanup: {str(e)}")
        
        return count