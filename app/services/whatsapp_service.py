"""WhatsApp service for sending messages via Twilio."""
import logging
from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException
from flask import current_app

logger = logging.getLogger(__name__)


class WhatsAppService:
    """Service for sending WhatsApp messages via Twilio."""
    
    def __init__(self):
        account_sid = current_app.config.get('TWILIO_ACCOUNT_SID')
        auth_token = current_app.config.get('TWILIO_AUTH_TOKEN')
        self.from_number = current_app.config.get('TWILIO_WHATSAPP_NUMBER')
        
        if account_sid and auth_token:
            self.client = Client(account_sid, auth_token)
            self.enabled = True
        else:
            logger.warning("Twilio credentials not configured")
            self.client = None
            self.enabled = False
    
    def send_message(self, to_number: str, message: str) -> bool:
        """
        Send WhatsApp message via Twilio.
        
        Args:
            to_number: Recipient phone number (with whatsapp: prefix)
            message: Message text to send
            
        Returns:
            True if sent successfully, False otherwise
        """
        if not self.enabled:
            logger.error("WhatsApp service not enabled (missing credentials)")
            return False
        
        try:
            # Ensure 'whatsapp:' prefix
            if not to_number.startswith('whatsapp:'):
                to_number = f'whatsapp:{to_number}'
            
            logger.info(f"Sending WhatsApp message to {to_number}")
            
            # Send message
            message_obj = self.client.messages.create(
                body=message,
                from_=self.from_number,
                to=to_number
            )
            
            logger.info(f"Message sent successfully. SID: {message_obj.sid}")
            return True
            
        except TwilioRestException as e:
            logger.error(f"Twilio API error: {e.msg} (Code: {e.code})")
            return False
            
        except Exception as e:
            logger.error(f"Unexpected error sending WhatsApp message: {str(e)}")
            return False
    
    def validate_webhook(self, request_data: dict) -> bool:
        """
        Validate incoming webhook from Twilio.
        
        Args:
            request_data: Request form data
            
        Returns:
            True if valid webhook
        """
        # Basic validation - check required fields
        required_fields = ['From', 'Body', 'MessageSid']
        
        for field in required_fields:
            if field not in request_data:
                logger.warning(f"Missing required field in webhook: {field}")
                return False
        
        return True
    
    def extract_message_data(self, request_data: dict) -> dict:
        """
        Extract relevant data from Twilio webhook.
        
        Args:
            request_data: Request form data
            
        Returns:
            Dictionary with extracted data
        """
        return {
            'from_number': request_data.get('From', ''),
            'to_number': request_data.get('To', ''),
            'message_body': request_data.get('Body', ''),
            'message_sid': request_data.get('MessageSid', ''),
            'profile_name': request_data.get('ProfileName', '')
        }
