"""Message processor - orchestrates the entire message handling workflow."""
import logging
from app.services.contact_manager import ContactManager
from app.services.response_engine import ResponseEngine
from app.services.whatsapp_service import WhatsAppService
from app.services.email_service import EmailService
from app.repositories import ConversationRepository

logger = logging.getLogger(__name__)


class MessageProcessor:
    """
    Main message processing orchestrator.
    
    Workflow:
    1. Validate incoming webhook payload
    2. Extract sender information and message content
    3. Identify new vs returning contacts
    4. Update contact metadata (last_contact_at, total_messages)
    5. Trigger email notification for new leads
    6. Log incoming message to database
    7. Pass message to Response Engine
    8. Send response via WhatsApp
    9. Log outgoing message to database
    """
    
    def __init__(self):
        self.contact_manager = ContactManager()
        self.response_engine = ResponseEngine()
        self.whatsapp_service = WhatsAppService()
        self.email_service = EmailService()
        self.conversation_repo = ConversationRepository()
    
    def process_incoming_message(self, webhook_data: dict) -> dict:
        """
        Process incoming WhatsApp message from webhook.
        
        Args:
            webhook_data: Webhook data from Twilio
            
        Returns:
            Dictionary with processing status and details
        """
        try:
            # Extract message data
            from_number = webhook_data.get('from_number', '')
            message_body = webhook_data.get('message_body', '')
            profile_name = webhook_data.get('profile_name', '')
            
            logger.info(f"Processing message from {from_number}: {message_body[:50]}...")
            
            # Step 1: Get or create contact
            contact, is_new_contact = self.contact_manager.get_or_create_contact(
                phone_number=from_number,
                name=profile_name
            )
            
            # Step 2: Update contact activity
            self.contact_manager.update_contact_activity(contact)
            
            # Step 3: Send email notification for new leads
            if self.contact_manager.should_send_lead_notification(contact):
                logger.info(f"New lead detected: {from_number}")
                email_sent = self.email_service.send_new_lead_notification(
                    phone_number=from_number,
                    message=message_body
                )
                
                if email_sent:
                    self.contact_manager.mark_as_lead_notified(contact)
                    logger.info("Lead notification email sent successfully")
                else:
                    logger.warning("Failed to send lead notification email")
            
            # Step 4: Log incoming message
            self.conversation_repo.log_message(
                contact_id=contact.id,
                message_text=message_body,
                direction='inbound',
                status='received'
            )
            
            # Step 5: Generate response
            response_text, response_type, model_used = self.response_engine.generate_response(message_body)
            
            logger.info(f"Response generated: type={response_type}, model={model_used}")
            
            # Step 6: Send response via WhatsApp
            send_success = self.whatsapp_service.send_message(
                to_number=from_number,
                message=response_text
            )
            
            # Step 7: Log outgoing message
            self.conversation_repo.log_message(
                contact_id=contact.id,
                message_text=response_text,
                direction='outbound',
                response_type=response_type,
                ai_model=model_used,
                status='sent' if send_success else 'failed'
            )
            
            return {
                'success': True,
                'contact_id': contact.id,
                'is_new_contact': is_new_contact,
                'response_type': response_type,
                'message_sent': send_success
            }
            
        except Exception as e:
            logger.error(f"Error processing message: {str(e)}", exc_info=True)
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_processing_stats(self) -> dict:
        """
        Get message processing statistics.
        
        Returns:
            Dictionary with processing stats
        """
        contact_stats = self.contact_manager.get_contact_stats()
        cache_stats = self.response_engine.get_cache_stats()
        
        # Get response type breakdown
        keyword_count = self.conversation_repo.count_by_response_type('keyword', days=7)
        ai_count = self.conversation_repo.count_by_response_type('ai', days=7)
        ai_cached_count = self.conversation_repo.count_by_response_type('ai_cached', days=7)
        
        return {
            'contacts': contact_stats,
            'ai_cache': cache_stats,
            'response_types_last_7_days': {
                'keyword': keyword_count,
                'ai_fresh': ai_count,
                'ai_cached': ai_cached_count,
                'total': keyword_count + ai_count + ai_cached_count
            }
        }
