from flask import Blueprint, request, jsonify, current_app

whatsapp_bp = Blueprint('whatsapp', __name__)

@whatsapp_bp.route('/', methods=['GET', 'POST'])
def handle_whatsapp():
    """
    Handle WhatsApp webhook from Meta/Facebook
    
    GET: Webhook verification
    POST: Message handling
    """
    if request.method == 'GET':
        return verify_webhook()
    else:
        return handle_whatsapp_message()

def verify_webhook():
    """Verify WhatsApp webhook during setup"""
    try:
        # Get verification parameters
        mode = request.args.get('hub.mode')
        token = request.args.get('hub.verify_token')
        challenge = request.args.get('hub.challenge')
        
        verify_token = current_app.config.get('WHATSAPP_VERIFY_TOKEN')
        
        # Verify the token
        if mode == 'subscribe' and token == verify_token:
            current_app.logger.info("WhatsApp webhook verified successfully")
            return challenge, 200
        else:
            current_app.logger.warning(f"WhatsApp webhook verification failed: mode={mode}, token_valid={token == verify_token}")
            return "Forbidden", 403
            
    except Exception as e:
        current_app.logger.error(f"WhatsApp verification error: {str(e)}")
        return "Internal Server Error", 500

def handle_whatsapp_message():
    """Handle incoming WhatsApp messages"""
    try:
        if not current_app.config.get('ENABLE_WHATSAPP'):
            return jsonify({'error': 'WhatsApp service disabled'}), 503
        
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data received'}), 400
        
        # Log incoming webhook data for debugging
        current_app.logger.info(f"WhatsApp webhook data: {data}")
        
        # Process WhatsApp messages (placeholder implementation)
        if 'entry' in data:
            for entry in data['entry']:
                if 'changes' in entry:
                    for change in entry['changes']:
                        if change.get('field') == 'messages':
                            process_whatsapp_change(change['value'])
        
        return jsonify({'status': 'received'}), 200
        
    except Exception as e:
        current_app.logger.error(f"WhatsApp message handling error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

def process_whatsapp_change(value):
    """Process WhatsApp message changes"""
    try:
        # Extract messages
        messages = value.get('messages', [])
        
        for message in messages:
            phone_number = message.get('from')
            message_type = message.get('type')
            
            current_app.logger.info(f"WhatsApp message from {phone_number}, type: {message_type}")
            
            # Handle different message types
            if message_type == 'text':
                text_content = message.get('text', {}).get('body', '')
                handle_whatsapp_text(phone_number, text_content)
            
            elif message_type == 'image':
                handle_whatsapp_image(phone_number, message.get('image', {}))
            
            # Add more message types as needed
        
        # Handle read receipts, delivery receipts, etc.
        statuses = value.get('statuses', [])
        for status in statuses:
            current_app.logger.info(f"WhatsApp status update: {status}")
            
    except Exception as e:
        current_app.logger.error(f"WhatsApp change processing error: {str(e)}")

def handle_whatsapp_text(phone_number: str, text: str):
    """Handle WhatsApp text messages"""
    try:
        current_app.logger.info(f"WhatsApp text from {phone_number}: {text}")
        
        # Placeholder: This would integrate with SMS handler or have its own logic
        # For now, just log the message
        
        # TODO: Integrate with AI services
        # TODO: Send response back via WhatsApp API
        
    except Exception as e:
        current_app.logger.error(f"WhatsApp text handling error: {str(e)}")

def handle_whatsapp_image(phone_number: str, image_data: dict):
    """Handle WhatsApp image messages (for crop disease diagnosis)"""
    try:
        image_id = image_data.get('id')
        mime_type = image_data.get('mime_type')
        
        current_app.logger.info(f"WhatsApp image from {phone_number}: ID={image_id}, Type={mime_type}")
        
        # TODO: Download image from WhatsApp API
        # TODO: Process with image recognition for crop diseases
        # TODO: Send diagnostic response
        
    except Exception as e:
        current_app.logger.error(f"WhatsApp image handling error: {str(e)}")

@whatsapp_bp.route('/test', methods=['GET', 'POST'])
def test_whatsapp():
    """Test endpoint for WhatsApp functionality"""
    if not current_app.config.get('ENABLE_WHATSAPP'):
        return jsonify({
            'message': 'WhatsApp service is disabled',
            'note': 'Set ENABLE_WHATSAPP=true to enable'
        })
    
    return jsonify({
        'message': 'WhatsApp Test Endpoint',
        'status': 'WhatsApp service enabled but not fully implemented',
        'features': {
            'webhook_verification': 'implemented',
            'message_receiving': 'basic implementation',
            'message_sending': 'not implemented',
            'image_processing': 'not implemented'
        },
        'next_steps': [
            'Implement message sending via WhatsApp API',
            'Add image processing for crop disease diagnosis',
            'Integrate with AI services',
            'Add interactive buttons and lists'
        ]
    })

@whatsapp_bp.route('/health', methods=['GET'])
def whatsapp_health():
    """Health check for WhatsApp service"""
    try:
        enabled = current_app.config.get('ENABLE_WHATSAPP', False)
        api_url = current_app.config.get('WHATSAPP_API_URL')
        access_token = current_app.config.get('WHATSAPP_ACCESS_TOKEN')
        
        return jsonify({
            'service': 'whatsapp',
            'status': 'enabled' if enabled else 'disabled',
            'configuration': {
                'api_url_configured': bool(api_url),
                'access_token_configured': bool(access_token),
                'verify_token_configured': bool(current_app.config.get('WHATSAPP_VERIFY_TOKEN'))
            },
            'features': {
                'webhook_verification': True,
                'message_receiving': True,
                'message_sending': False,  # Not implemented yet
                'image_processing': False  # Not implemented yet
            }
        })
        
    except Exception as e:
        return jsonify({
            'service': 'whatsapp',
            'status': 'error',
            'error': str(e)
        }), 500