from flask import Blueprint, request, jsonify, current_app
from app.handlers.sms_handler import SMSHandler

sms_bp = Blueprint('sms', __name__)

def get_sms_handler():
    """Get SMS handler with current app context"""
    if not hasattr(current_app, '_sms_handler'):
        current_app._sms_handler = SMSHandler()
    return current_app._sms_handler

@sms_bp.route('/', methods=['POST'])
def handle_sms():
    """
    Handle SMS webhook from Africa's Talking
    
    Expected POST data:
    - from: Sender's phone number
    - text: SMS message content
    - to: Recipient shortcode
    - id: Message ID
    - date: Message timestamp
    """
    try:
        # Extract data from Africa's Talking webhook
        phone_number = request.form.get('from')
        message = request.form.get('text')
        recipient = request.form.get('to')
        message_id = request.form.get('id')
        message_date = request.form.get('date')
        
        # Validate required fields
        if not phone_number or not message:
            current_app.logger.error(f"Missing required SMS fields: from={phone_number}, text={message}")
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Log incoming SMS
        current_app.logger.info(f"SMS Received - From: {phone_number}, Message: '{message[:50]}...', ID: {message_id}")
        
        # Process SMS
        result = get_sms_handler().handle_incoming_sms(phone_number, message, message_id)
        
        # Log processing result
        if result['success']:
            current_app.logger.info(f"SMS Processed - Phone: {phone_number}, Service: {result.get('service_type')}, Sent: {result.get('response_sent')}")
        else:
            current_app.logger.error(f"SMS Processing Failed - Phone: {phone_number}, Error: {result.get('error')}")
        
        # Return success response to Africa's Talking
        return jsonify({
            'status': 'received',
            'processed': result['success']
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"SMS Route Error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@sms_bp.route('/test', methods=['GET', 'POST'])
def test_sms():
    """
    Test endpoint for SMS functionality during development
    
    Usage:
    POST /api/sms/test
    {
        "from": "+256701234567",
        "text": "What crops should I plant this season?",
        "to": "40404",
        "id": "test_msg_123"
    }
    """
    try:
        if request.method == 'GET':
            return jsonify({
                'message': 'SMS Test Endpoint',
                'usage': 'POST with from, text, to, id',
                'example': {
                    'from': '+256701234567',
                    'text': 'What crops should I plant this season?',
                    'to': '40404',
                    'id': 'test_msg_123'
                }
            })
        
        # Handle POST request
        data = request.get_json() if request.is_json else request.form
        
        phone_number = data.get('from', '+256701234567')
        message = data.get('text', 'Test message')
        recipient = data.get('to', '40404')
        message_id = data.get('id', 'test_msg')
        
        # Process SMS
        result = get_sms_handler().handle_incoming_sms(phone_number, message, message_id)
        
        return jsonify({
            'success': True,
            'request': {
                'from': phone_number,
                'text': message,
                'to': recipient,
                'id': message_id
            },
            'processing_result': result
        })
        
    except Exception as e:
        current_app.logger.error(f"SMS Test Error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@sms_bp.route('/send', methods=['POST'])
def send_sms():
    """
    Manual SMS sending endpoint for testing and admin use
    
    Usage:
    POST /api/sms/send
    {
        "to": "+256701234567",
        "message": "Test message from Ganda-Gemma"
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'to' not in data or 'message' not in data:
            return jsonify({'error': 'Missing required fields: to, message'}), 400
        
        phone_number = data['to']
        message = data['message']
        
        # Send SMS using handler
        success = get_sms_handler()._send_sms_response(phone_number, message)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'SMS sent successfully',
                'to': phone_number
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to send SMS'
            }), 500
            
    except Exception as e:
        current_app.logger.error(f"SMS Send Error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@sms_bp.route('/health', methods=['GET'])
def sms_health():
    """Health check for SMS service"""
    try:
        # Check SMS service availability
        sms_available = get_sms_handler().sms is not None
        redis_status = "connected" if current_app.redis and current_app.redis.ping() else "disconnected"
        
        return jsonify({
            'service': 'sms',
            'status': 'healthy' if sms_available else 'degraded',
            'sms_service': 'available' if sms_available else 'unavailable',
            'redis': redis_status,
            'features': {
                'incoming_sms': sms_available,
                'outgoing_sms': sms_available,
                'session_management': redis_status == "connected",
                'service_detection': True,
                'ai_integration': bool(current_app.config.get('GANDA_GEMMA_URL'))
            }
        })
        
    except Exception as e:
        return jsonify({
            'service': 'sms',
            'status': 'unhealthy',
            'error': str(e)
        }), 500

@sms_bp.route('/stats', methods=['GET'])
def sms_stats():
    """Get SMS service statistics (placeholder for future analytics)"""
    try:
        # This would connect to analytics service in production
        return jsonify({
            'service': 'sms',
            'stats': {
                'messages_processed': 'N/A',
                'active_sessions': 'N/A',
                'service_type_distribution': {
                    'agricultural': 'N/A',
                    'health': 'N/A',
                    'education': 'N/A'
                },
                'response_time_avg': 'N/A'
            },
            'note': 'Statistics will be available when analytics service is implemented'
        })
        
    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500