"""WhatsApp webhook endpoint."""
import logging
from flask import Blueprint, request, jsonify
from app.api.validators import validate_whatsapp_webhook, validate_request_origin
from app.services import MessageProcessor, WhatsAppService
from app.extensions import limiter

logger = logging.getLogger(__name__)

# Create blueprint
webhook_bp = Blueprint('webhook', __name__, url_prefix='/webhook')


@webhook_bp.route('/whatsapp', methods=['POST'])
@limiter.limit("10 per minute")
def whatsapp_webhook():
    """
    Webhook endpoint for incoming WhatsApp messages from Twilio.
    
    Method: POST
    Content-Type: application/x-www-form-urlencoded
    
    Request Params:
        From: Sender phone number (with whatsapp: prefix)
        Body: Message text
        MessageSid: Twilio message ID
        To: Recipient number (bot number)
        ProfileName: Sender's WhatsApp profile name
    
    Returns:
        200 OK with empty body (Twilio requirement)
    """
    try:
        # Log incoming request
        logger.info("Received WhatsApp webhook request")
        
        # Validate request origin
        if not validate_request_origin(request):
            logger.warning("Invalid request origin")
            return jsonify({'error': 'Unauthorized'}), 401
        
        # Get form data
        request_data = request.form.to_dict()
        logger.info(f"Webhook data: {request_data}")
        
        # Validate webhook data
        is_valid, error_msg = validate_whatsapp_webhook(request_data)
        if not is_valid:
            logger.warning(f"Invalid webhook data: {error_msg}")
            return jsonify({'error': error_msg}), 400
        
        # Extract message data using WhatsApp service
        whatsapp_service = WhatsAppService()
        message_data = whatsapp_service.extract_message_data(request_data)
        
        # Process message asynchronously (for now, synchronously)
        message_processor = MessageProcessor()
        result = message_processor.process_incoming_message(message_data)
        
        if result.get('success'):
            logger.info(f"Message processed successfully: {result}")
        else:
            logger.error(f"Message processing failed: {result}")
        
        # Twilio requires 200 OK response
        # Return empty response or TwiML (we'll use empty)
        return '', 200
        
    except Exception as e:
        logger.error(f"Webhook error: {str(e)}", exc_info=True)
        # Still return 200 to Twilio to avoid retries
        return '', 200


@webhook_bp.route('/health', methods=['GET'])
def health_check():
    """
    Health check endpoint for monitoring.
    
    Returns:
        JSON with system health status
    """
    try:
        from datetime import datetime
        from app.extensions import db
        from app.services import MessageProcessor
        
        # Check database connection
        db.session.execute(db.text('SELECT 1'))
        db_status = 'connected'
        
        # Get system stats
        processor = MessageProcessor()
        stats = processor.get_processing_stats()
        
        # Get last message time
        from app.models import Conversation
        last_message = Conversation.query.order_by(Conversation.created_at.desc()).first()
        last_message_time = last_message.created_at.isoformat() if last_message else None
        
        return jsonify({
            'status': 'healthy',
            'database': db_status,
            'timestamp': datetime.utcnow().isoformat(),
            'last_message_at': last_message_time,
            'stats': stats
        }), 200
        
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500
