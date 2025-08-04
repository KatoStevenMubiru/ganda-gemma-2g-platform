from flask import Blueprint, request, jsonify, current_app

callbacks_bp = Blueprint('callbacks', __name__)

@callbacks_bp.route('/delivery', methods=['POST'])
def handle_delivery_report():
    """
    Handle SMS/Voice delivery reports from Africa's Talking
    
    Expected POST data:
    - id: Message ID
    - phoneNumber: Recipient phone number  
    - status: Delivery status (Success, Failed, etc.)
    - networkCode: Mobile network code
    - failureReason: Reason for failure (if applicable)
    """
    try:
        # Extract delivery report data
        message_id = request.form.get('id')
        phone_number = request.form.get('phoneNumber')
        status = request.form.get('status')
        network_code = request.form.get('networkCode')
        failure_reason = request.form.get('failureReason')
        
        # Log delivery report
        current_app.logger.info(
            f"Delivery Report - ID: {message_id}, Phone: {phone_number}, "
            f"Status: {status}, Network: {network_code}, Reason: {failure_reason}"
        )
        
        # TODO: Store delivery report in database for analytics
        # TODO: Update message status in tracking system
        # TODO: Retry failed messages if needed
        
        return jsonify({'status': 'received'}), 200
        
    except Exception as e:
        current_app.logger.error(f"Delivery report error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@callbacks_bp.route('/voice', methods=['POST'])
def handle_voice_callback():
    """
    Handle voice call events from Africa's Talking
    
    This would be used if we implement voice-based interactions
    """
    try:
        session_id = request.form.get('sessionId')
        phone_number = request.form.get('phoneNumber')
        dtmf_digits = request.form.get('dtmfDigits')
        call_duration = request.form.get('durationInSeconds')
        
        current_app.logger.info(
            f"Voice Callback - Session: {session_id}, Phone: {phone_number}, "
            f"DTMF: {dtmf_digits}, Duration: {call_duration}s"
        )
        
        # TODO: Implement voice interaction logic
        # For now, just acknowledge receipt
        
        return jsonify({'status': 'received'}), 200
        
    except Exception as e:
        current_app.logger.error(f"Voice callback error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@callbacks_bp.route('/payment', methods=['POST'])
def handle_payment_callback():
    """
    Handle payment notifications from Africa's Talking Payments API
    
    This would be used for premium services or payment-based features
    """
    try:
        transaction_id = request.form.get('transactionId')
        phone_number = request.form.get('phoneNumber')
        amount = request.form.get('amount')
        currency_code = request.form.get('currencyCode')
        status = request.form.get('status')
        
        current_app.logger.info(
            f"Payment Callback - Transaction: {transaction_id}, Phone: {phone_number}, "
            f"Amount: {amount} {currency_code}, Status: {status}"
        )
        
        # TODO: Process payment confirmation
        # TODO: Activate premium features
        # TODO: Send payment receipt
        
        return jsonify({'status': 'received'}), 200
        
    except Exception as e:
        current_app.logger.error(f"Payment callback error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@callbacks_bp.route('/airtime', methods=['POST'])
def handle_airtime_callback():
    """
    Handle airtime purchase callbacks
    
    Could be used for loyalty programs or user rewards
    """
    try:
        transaction_id = request.form.get('requestId')
        phone_number = request.form.get('phoneNumber')
        amount = request.form.get('amount')
        status = request.form.get('status')
        discount = request.form.get('discount')
        
        current_app.logger.info(
            f"Airtime Callback - Transaction: {transaction_id}, Phone: {phone_number}, "
            f"Amount: {amount}, Status: {status}, Discount: {discount}"
        )
        
        # TODO: Process airtime transaction
        # TODO: Update user rewards/loyalty points
        
        return jsonify({'status': 'received'}), 200
        
    except Exception as e:
        current_app.logger.error(f"Airtime callback error: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@callbacks_bp.route('/test', methods=['GET', 'POST'])
def test_callbacks():
    """Test endpoint for callback functionality"""
    if request.method == 'GET':
        return jsonify({
            'message': 'Callbacks Test Endpoint',
            'available_callbacks': [
                '/delivery - SMS/Voice delivery reports',
                '/voice - Voice call events', 
                '/payment - Payment notifications',
                '/airtime - Airtime purchase callbacks'
            ],
            'note': 'These callbacks receive data from Africa\'s Talking services'
        })
    
    # Handle POST for testing
    try:
        data = request.get_json() if request.is_json else request.form.to_dict()
        
        current_app.logger.info(f"Test callback received: {data}")
        
        return jsonify({
            'status': 'test_callback_received',
            'data': data,
            'timestamp': current_app.logger.name
        })
        
    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500

@callbacks_bp.route('/health', methods=['GET'])
def callbacks_health():
    """Health check for callbacks service"""
    return jsonify({
        'service': 'callbacks',
        'status': 'healthy',
        'endpoints': {
            'delivery': 'active',
            'voice': 'active', 
            'payment': 'active',
            'airtime': 'active'
        },
        'note': 'All callback endpoints are ready to receive webhooks'
    })