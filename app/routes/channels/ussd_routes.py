from flask import Blueprint, request, jsonify, current_app
from app.handlers.ussd_handler import USSDHandler

ussd_bp = Blueprint('ussd', __name__)

def get_ussd_handler():
    """Get USSD handler with current app context"""
    if not hasattr(current_app, '_ussd_handler'):
        current_app._ussd_handler = USSDHandler()
    return current_app._ussd_handler

@ussd_bp.route('/', methods=['POST'])
def handle_ussd():
    """
    Handle USSD webhook from Africa's Talking
    
    Expected POST data:
    - sessionId: Unique session identifier
    - phoneNumber: User's phone number
    - text: User's input text (empty for initial request)
    - serviceCode: USSD service code (e.g., *123#)
    """
    try:
        # Extract data from Africa's Talking webhook
        session_id = request.form.get('sessionId')
        phone_number = request.form.get('phoneNumber')
        text = request.form.get('text', '')
        service_code = request.form.get('serviceCode')
        
        # Validate required fields
        if not session_id or not phone_number:
            current_app.logger.error(f"Missing required USSD fields: sessionId={session_id}, phoneNumber={phone_number}")
            return "END Waliwo ensobi. Webale oggezeko.", 400
        
        # Log incoming USSD request
        current_app.logger.info(f"USSD Request - Session: {session_id}, Phone: {phone_number}, Text: '{text}', Service: {service_code}")
        
        # Process USSD request
        response = get_ussd_handler().handle_request(session_id, phone_number, text)
        
        # Log response
        current_app.logger.info(f"USSD Response - Session: {session_id}, Response: {response[:100]}...")
        
        # Return response to Africa's Talking
        return response, 200, {'Content-Type': 'text/plain'}
        
    except Exception as e:
        current_app.logger.error(f"USSD Route Error: {str(e)}")
        return "END Waliwo ensobi. Webale oggezeko.", 500

@ussd_bp.route('/test', methods=['GET', 'POST'])
def test_ussd():
    """
    Test endpoint for USSD functionality during development
    
    Usage:
    POST /api/ussd/test
    {
        "sessionId": "test_session_123",
        "phoneNumber": "+256701234567",
        "text": "1*2",
        "serviceCode": "*123#"
    }
    """
    try:
        if request.method == 'GET':
            return jsonify({
                'message': 'USSD Test Endpoint',
                'usage': 'POST with sessionId, phoneNumber, text, serviceCode',
                'example': {
                    'sessionId': 'test_session_123',
                    'phoneNumber': '+256701234567',
                    'text': '1*2',
                    'serviceCode': '*123#'
                }
            })
        
        # Handle POST request
        data = request.get_json() if request.is_json else request.form
        
        session_id = data.get('sessionId', 'test_session')
        phone_number = data.get('phoneNumber', '+256701234567')
        text = data.get('text', '')
        service_code = data.get('serviceCode', '*123#')
        
        # Process request
        response = get_ussd_handler().handle_request(session_id, phone_number, text)
        
        return jsonify({
            'success': True,
            'request': {
                'sessionId': session_id,
                'phoneNumber': phone_number,
                'text': text,
                'serviceCode': service_code
            },
            'response': response
        })
        
    except Exception as e:
        current_app.logger.error(f"USSD Test Error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@ussd_bp.route('/health', methods=['GET'])
def ussd_health():
    """Health check for USSD service"""
    try:
        # Basic health check
        redis_status = "connected" if current_app.redis and current_app.redis.ping() else "disconnected"
        
        return jsonify({
            'service': 'ussd',
            'status': 'healthy',
            'redis': redis_status,
            'features': {
                'session_management': redis_status == "connected",
                'agricultural_service': True,
                'ai_integration': bool(current_app.config.get('GANDA_GEMMA_URL'))
            }
        })
        
    except Exception as e:
        return jsonify({
            'service': 'ussd',
            'status': 'unhealthy',
            'error': str(e)
        }), 500