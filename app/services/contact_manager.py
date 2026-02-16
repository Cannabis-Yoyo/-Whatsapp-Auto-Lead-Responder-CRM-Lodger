"""Contact manager service for tracking contacts."""
import logging
from app.repositories import ContactRepository
from app.utils import format_phone_number

logger = logging.getLogger(__name__)


class ContactManager:
    """Service for managing contacts and tracking."""
    
    def __init__(self):
        self.contact_repo = ContactRepository()
    
    def get_or_create_contact(self, phone_number: str, name: str = None) -> tuple:
        """
        Get existing contact or create new one.
        
        Args:
            phone_number: Phone number (will be formatted)
            name: Optional contact name
            
        Returns:
            Tuple of (contact, is_new)
        """
        # Format phone number
        formatted_phone = format_phone_number(phone_number)
        
        logger.info(f"Getting or creating contact: {formatted_phone}")
        
        # Get or create contact
        contact, is_new = self.contact_repo.get_or_create(
            phone_number=formatted_phone,
            name=name
        )
        
        if is_new:
            logger.info(f"New contact created: {formatted_phone}")
        else:
            logger.info(f"Existing contact found: {formatted_phone}")
        
        return contact, is_new
    
    def update_contact_activity(self, contact) -> None:
        """
        Update contact activity (message count and last contact time).
        
        Args:
            contact: Contact object
        """
        logger.info(f"Updating activity for contact: {contact.phone_number}")
        self.contact_repo.increment_message_count(contact)
    
    def mark_as_lead_notified(self, contact) -> None:
        """
        Mark contact as having lead notification sent.
        
        Args:
            contact: Contact object
        """
        logger.info(f"Marking contact as lead notified: {contact.phone_number}")
        self.contact_repo.mark_lead_notified(contact)
    
    def should_send_lead_notification(self, contact) -> bool:
        """
        Check if lead notification should be sent for this contact.
        
        Args:
            contact: Contact object
            
        Returns:
            True if notification should be sent
        """
        return not contact.is_lead_notified
    
    def get_contact_stats(self) -> dict:
        """
        Get contact statistics.
        
        Returns:
            Dictionary with contact stats
        """
        all_contacts = self.contact_repo.get_all()
        new_leads = self.contact_repo.get_new_leads()
        recent_contacts = self.contact_repo.get_recent_contacts(days=7)
        
        return {
            'total_contacts': len(all_contacts),
            'new_leads_pending': len(new_leads),
            'active_last_7_days': len(recent_contacts),
            'total_messages': sum(c.total_messages for c in all_contacts)
        }
