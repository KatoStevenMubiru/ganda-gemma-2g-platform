from flask import Blueprint, request, jsonify, current_app
from datetime import datetime

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/', methods=['GET'])
def admin_dashboard():
    """Admin dashboard overview"""
    try:
        # Get system status
        redis_status = "connected" if current_app.redis and current_app.redis.ping() else "disconnected"
        
        # Get configuration status
        config_status = {
            'at_configured': bool(current_app.config.get('AT_API_KEY')),
            'ai_configured': bool(current_app.config.get('GANDA_GEMMA_URL')),
            'whatsapp_configured': bool(current_app.config.get('WHATSAPP_ACCESS_TOKEN')),
            'redis_configured': redis_status == "connected"
        }
        
        return jsonify({
            'service': 'Ganda-Gemma 2G Platform',
            'version': '1.0.0',
            'environment': current_app.config.get('ENVIRONMENT'),
            'timestamp': datetime.utcnow().isoformat(),
            'system_status': {
                'redis': redis_status,
                'services': {
                    'sms': 'active',
                    'ussd': 'active', 
                    'whatsapp': 'enabled' if current_app.config.get('ENABLE_WHATSAPP') else 'disabled',
                    'analytics': 'enabled' if current_app.config.get('ENABLE_ANALYTICS') else 'disabled'
                }
            },
            'configuration': config_status,
            'endpoints': {
                'sms': '/api/sms/',
                'ussd': '/api/ussd/',
                'whatsapp': '/api/whatsapp/',
                'callbacks': '/api/callbacks/',
                'health': '/health'
            }
        })
        
    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500

@admin_bp.route('/sessions', methods=['GET'])
def get_sessions():
    """Get active sessions (requires Redis)"""
    try:
        if not current_app.redis:
            return jsonify({
                'error': 'Redis not available'
            }), 503
        
        # Get all session keys
        session_keys = current_app.redis.keys('session:*')
        sessions = []
        
        for key in session_keys:
            try:
                session_data = current_app.redis.get(key)
                if session_data:
                    import json
                    sessions.append(json.loads(session_data))
            except Exception as e:
                current_app.logger.error(f"Error reading session {key}: {str(e)}")
        
        return jsonify({
            'active_sessions': len(sessions),
            'sessions': sessions[:10],  # Limit to first 10 for performance
            'note': 'Showing first 10 sessions only'
        })
        
    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500

@admin_bp.route('/sessions/cleanup', methods=['POST'])
def cleanup_sessions():
    """Manually cleanup expired sessions"""
    try:
        if not current_app.redis:
            return jsonify({
                'error': 'Redis not available'
            }), 503
        
        # Get session manager
        from app.services.session_manager import SessionManager
        session_manager = SessionManager(current_app.redis)
        
        # Cleanup expired sessions
        cleaned = session_manager.cleanup_expired_sessions()
        
        return jsonify({
            'message': 'Session cleanup completed',
            'sessions_cleaned': cleaned
        })
        
    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500

@admin_bp.route('/config', methods=['GET'])
def get_config():
    """Get sanitized configuration (no secrets)"""
    try:
        safe_config = {
            'ENVIRONMENT': current_app.config.get('ENVIRONMENT'),
            'DEBUG': current_app.config.get('DEBUG'),
            'SESSION_TIMEOUT': current_app.config.get('SESSION_TIMEOUT'),
            'MAX_RESPONSE_LENGTH': current_app.config.get('MAX_RESPONSE_LENGTH'),
            'SUPPORTED_LANGUAGES': current_app.config.get('SUPPORTED_LANGUAGES'),
            'ENABLE_WHATSAPP': current_app.config.get('ENABLE_WHATSAPP'),
            'ENABLE_ANALYTICS': current_app.config.get('ENABLE_ANALYTICS'),
            'ENABLE_CACHING': current_app.config.get('ENABLE_CACHING'),
            'LOG_LEVEL': current_app.config.get('LOG_LEVEL'),
            # Service availability (boolean only, no secrets)
            'AT_CONFIGURED': bool(current_app.config.get('AT_API_KEY')),
            'AI_CONFIGURED': bool(current_app.config.get('GANDA_GEMMA_URL')),
            'REDIS_CONFIGURED': bool(current_app.redis),
            'WHATSAPP_CONFIGURED': bool(current_app.config.get('WHATSAPP_ACCESS_TOKEN'))
        }
        
        return jsonify({
            'configuration': safe_config,
            'note': 'Sensitive values are hidden for security'
        })
        
    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500

@admin_bp.route('/test/ai', methods=['POST'])
def test_ai():
    """Test AI service connectivity"""
    try:
        data = request.get_json()
        prompt = data.get('prompt', 'Oli otya?')
        service_type = data.get('service_type', 'agricultural')
        language = data.get('language', 'luganda')
        
        # Import AI service
        from app.services.ai_service import AIService
        ai_service = AIService()
        
        # Test AI response
        result = ai_service.generate_response(
            prompt=prompt,
            service_type=service_type,
            language=language
        )
        
        return jsonify({
            'test_request': {
                'prompt': prompt,
                'service_type': service_type,
                'language': language
            },
            'ai_result': result
        })
        
    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500

@admin_bp.route('/test/sms', methods=['POST'])
def test_sms():
    """Test SMS sending capability"""
    try:
        data = request.get_json()
        phone_number = data.get('phone_number')
        message = data.get('message', 'Test message from Ganda-Gemma admin')
        
        if not phone_number:
            return jsonify({
                'error': 'phone_number is required'
            }), 400
        
        # Import SMS handler
        from app.handlers.sms_handler import SMSHandler
        sms_handler = SMSHandler()
        
        # Send test SMS
        success = sms_handler._send_sms_response(phone_number, message)
        
        return jsonify({
            'test_request': {
                'phone_number': phone_number,
                'message': message
            },
            'success': success,
            'status': 'SMS sent successfully' if success else 'SMS sending failed'
        })
        
    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500

@admin_bp.route('/stats', methods=['GET'])
def get_stats():
    """Get system statistics (placeholder)"""
    try:
        # This would connect to analytics service in production
        return jsonify({
            'stats': {
                'total_sessions': 'N/A',
                'active_sessions': 'N/A',
                'messages_processed': 'N/A',
                'service_distribution': {
                    'agricultural': 'N/A',
                    'health': 'N/A',
                    'education': 'N/A'
                },
                'channel_distribution': {
                    'sms': 'N/A',
                    'ussd': 'N/A',
                    'whatsapp': 'N/A'
                }
            },
            'note': 'Statistics will be available when analytics service is implemented'
        })
        
    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500

@admin_bp.route('/health', methods=['GET'])
def admin_health():
    """Health check for admin service"""
    return jsonify({
        'service': 'admin',
        'status': 'healthy',
        'features': {
            'dashboard': True,
            'session_management': bool(current_app.redis),
            'configuration_view': True,
            'ai_testing': True,
            'sms_testing': True,
            'statistics': False  # Not implemented yet
        }
    })

# Simple authentication decorator (for production, use proper auth)
def require_admin_auth():
    """Simple auth check - replace with proper authentication in production"""
    # For development, allow all requests
    # In production, implement proper API key or OAuth authentication
    pass