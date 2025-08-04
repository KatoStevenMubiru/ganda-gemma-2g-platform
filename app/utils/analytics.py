import json
import logging
import time
from datetime import datetime
from typing import Dict, Any, Optional
from flask import current_app

class AnalyticsService:
    """
    Analytics service for tracking user interactions and system performance
    
    Tracks:
    1. User engagement patterns
    2. Service usage statistics  
    3. AI model performance
    4. Network reliability metrics
    5. Cost analysis data
    """
    
    def __init__(self):
        self.logger = logging.getLogger('analytics')
        
    def log_interaction(self, 
                       channel: str,           # 'ussd', 'sms', 'whatsapp'
                       phone_number: str,      # User identifier
                       input_text: str,        # User's input
                       response_text: str,     # System response
                       service_type: str,      # 'agricultural', 'health', 'education'
                       session_id: str = None,
                       metadata: Dict[str, Any] = None) -> None:
        """
        Log user interaction for analysis
        
        This data helps us:
        1. Understand user needs and behavior
        2. Optimize AI responses
        3. Identify popular services
        4. Track system performance
        """
        
        if not current_app.config.get('ENABLE_ANALYTICS', True):
            return
        
        interaction_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'channel': channel,
            'phone_number': self._anonymize_phone(phone_number),  # Privacy protection
            'input_text': self._sanitize_text(input_text, 100),      # Limit for privacy
            'response_text': self._sanitize_text(response_text, 100), # Limit for storage
            'service_type': service_type,
            'session_id': session_id,
            'input_length': len(input_text) if input_text else 0,
            'response_length': len(response_text) if response_text else 0,
            'metadata': metadata or {}
        }
        
        # Log to structured format for analysis
        self.logger.info(f"INTERACTION: {json.dumps(interaction_data)}")
        
        # Store in database for deeper analysis (if enabled and available)
        try:
            self._store_interaction(interaction_data)
        except Exception as e:
            self.logger.error(f"Failed to store interaction: {str(e)}")
    
    def log_ai_performance(self,
                          prompt: str,
                          response: str,
                          service_type: str,
                          processing_time: float,
                          tokens_used: int,
                          success: bool,
                          error: str = None) -> None:
        """
        Log AI model performance metrics
        
        Critical for:
        1. Model optimization
        2. Cost tracking
        3. Quality assessment
        4. Error pattern identification
        """
        
        if not current_app.config.get('ENABLE_ANALYTICS', True):
            return
        
        performance_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'service_type': service_type,
            'prompt_length': len(prompt) if prompt else 0,
            'response_length': len(response) if response else 0,
            'processing_time_ms': processing_time * 1000,
            'tokens_used': tokens_used,
            'success': success,
            'error': error,
            'cost_estimate': self._calculate_cost(tokens_used)
        }
        
        self.logger.info(f"AI_PERFORMANCE: {json.dumps(performance_data)}")
    
    def log_session_metrics(self,
                           session_id: str,
                           channel: str,
                           duration_seconds: int,
                           interaction_count: int,
                           completion_reason: str) -> None:
        """
        Log session-level metrics
        
        Helps understand:
        1. User engagement duration
        2. Session completion rates
        3. Drop-off points
        4. Channel effectiveness
        """
        
        if not current_app.config.get('ENABLE_ANALYTICS', True):
            return
        
        session_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'session_id': session_id,
            'channel': channel,
            'duration_seconds': duration_seconds,
            'interaction_count': interaction_count,
            'completion_reason': completion_reason,  # 'timeout', 'user_exit', 'error', 'completed'
            'engagement_rate': interaction_count / max(duration_seconds / 60, 1)  # interactions per minute
        }
        
        self.logger.info(f"SESSION_METRICS: {json.dumps(session_data)}")
    
    def log_error(self,
                  error_type: str,
                  error_message: str,
                  context: Dict[str, Any] = None) -> None:
        """Log system errors for monitoring and debugging"""
        
        error_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'error_type': error_type,
            'error_message': error_message[:500],  # Limit error message length
            'context': context or {}
        }
        
        self.logger.error(f"SYSTEM_ERROR: {json.dumps(error_data)}")
    
    def log_service_usage(self,
                         service_type: str,
                         feature: str,
                         success: bool,
                         response_time_ms: float = None) -> None:
        """Log service-level usage metrics"""
        
        if not current_app.config.get('ENABLE_ANALYTICS', True):
            return
        
        usage_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'service_type': service_type,
            'feature': feature,
            'success': success,
            'response_time_ms': response_time_ms
        }
        
        self.logger.info(f"SERVICE_USAGE: {json.dumps(usage_data)}")
    
    def _anonymize_phone(self, phone_number: str) -> str:
        """
        Anonymize phone number for privacy while preserving analytics value
        
        Strategy: Keep country code and last 2 digits, hash the middle
        Example: +256701234567 -> +256XXX567
        """
        if not phone_number or len(phone_number) < 8:
            return "XXXX"
        
        # Remove any non-digit characters except +
        clean_number = ''.join(c for c in phone_number if c.isdigit() or c == '+')
        
        if len(clean_number) < 8:
            return "XXXX"
        
        return f"{clean_number[:4]}XXX{clean_number[-3:]}"
    
    def _sanitize_text(self, text: str, max_length: int) -> str:
        """Sanitize text for logging (remove PII, limit length)"""
        if not text:
            return ""
        
        # Remove potential PII patterns (basic approach)
        sanitized = text
        
        # Remove phone numbers
        import re
        sanitized = re.sub(r'\+?[\d\s\-\(\)]{10,}', '[PHONE]', sanitized)
        
        # Remove email addresses
        sanitized = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '[EMAIL]', sanitized)
        
        # Limit length
        return sanitized[:max_length]
    
    def _calculate_cost(self, tokens_used: int) -> float:
        """
        Estimate API call cost based on token usage
        
        Helps with:
        1. Budget planning
        2. Cost optimization
        3. ROI analysis
        """
        # Placeholder cost calculation (adjust based on your API pricing)
        cost_per_1k_tokens = 0.002  # $0.002 per 1K tokens
        return (tokens_used / 1000) * cost_per_1k_tokens
    
    def _store_interaction(self, interaction_data: Dict[str, Any]) -> None:
        """
        Store interaction data in database for analysis
        
        In production, this would write to:
        1. Time-series database (InfluxDB) for metrics
        2. Data warehouse for business intelligence
        3. Real-time dashboards for monitoring
        """
        try:
            # For now, just additional logging
            # In production, implement database storage
            if current_app.redis:
                # Store recent interactions in Redis for quick access
                key = f"analytics:interactions:{datetime.utcnow().strftime('%Y%m%d')}"
                current_app.redis.lpush(key, json.dumps(interaction_data))
                current_app.redis.ltrim(key, 0, 999)  # Keep last 1000 interactions per day
                current_app.redis.expire(key, 86400 * 7)  # Keep for 7 days
        
        except Exception as e:
            self.logger.error(f"Failed to store interaction in Redis: {str(e)}")
    
    def get_daily_stats(self, date: str = None) -> Dict[str, Any]:
        """Get daily statistics from Redis (if available)"""
        
        if not current_app.redis:
            return {'error': 'Redis not available'}
        
        try:
            target_date = date or datetime.utcnow().strftime('%Y%m%d')
            key = f"analytics:interactions:{target_date}"
            
            # Get interactions from Redis
            interactions_json = current_app.redis.lrange(key, 0, -1)
            interactions = []
            
            for interaction_json in interactions_json:
                try:
                    interactions.append(json.loads(interaction_json))
                except json.JSONDecodeError:
                    continue
            
            # Calculate basic statistics
            total_interactions = len(interactions)
            channels = {}
            services = {}
            
            for interaction in interactions:
                channel = interaction.get('channel', 'unknown')
                service = interaction.get('service_type', 'unknown')
                
                channels[channel] = channels.get(channel, 0) + 1
                services[service] = services.get(service, 0) + 1
            
            return {
                'date': target_date,
                'total_interactions': total_interactions,
                'channel_distribution': channels,
                'service_distribution': services,
                'data_source': 'redis_cache'
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def health_check(self) -> Dict[str, Any]:
        """Check analytics service health"""
        
        return {
            'service': 'analytics',
            'status': 'healthy',
            'enabled': current_app.config.get('ENABLE_ANALYTICS', True),
            'storage': {
                'redis': 'available' if current_app.redis else 'unavailable',
                'database': 'not_implemented'
            },
            'features': {
                'interaction_logging': True,
                'performance_tracking': True,
                'session_metrics': True,
                'error_logging': True,
                'daily_stats': bool(current_app.redis)
            }
        }

# Global analytics instance
analytics = AnalyticsService()