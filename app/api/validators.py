"""Request validation for webhook endpoints."""
import logging
from flask import request

logger = logging.getLogger(__name__)


def validate_whatsapp_webhook(request_data: dict) -> tuple[bool, str]:
    """
    Validate WhatsApp webhook request.
    
    Args:
        request_data: Request form data
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    # Check required fields
    required_fields = ['From', 'Body']
    
    for field in required_fields:
        if field not in request_data:
            logger.warning(f"Missing required field: {field}")
            return False, f"Missing required field: {field}"
    
    # Validate phone number format
    from_number = request_data.get('From', '')
    if not from_number or len(from_number) < 10:
        logger.warning(f"Invalid phone number: {from_number}")
        return False, "Invalid phone number"
    
    # Validate message body
    message_body = request_data.get('Body', '').strip()
    if not message_body:
        logger.warning("Empty message body")
        return False, "Empty message body"
    
    return True, ""


def validate_request_origin(request_obj) -> bool:
    """
    Validate request origin (can be enhanced with Twilio signature validation).
    
    Args:
        request_obj: Flask request object
        
    Returns:
        True if valid origin
    """
    # For now, basic validation
    # TODO: Implement Twilio signature validation for production
    
    user_agent = request_obj.headers.get('User-Agent', '')
    
    # Twilio requests usually have 'TwilioProxy' in user agent
    if 'TwilioProxy' in user_agent or 'Twilio' in user_agent:
        return True
    
    # For development, accept all requests
    # In production, you should implement proper signature validation
    logger.info(f"Request from user agent: {user_agent}")
    return True
