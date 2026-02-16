"""Contact repository for contact data access."""
from typing import Optional
from datetime import datetime
from app.models import Contact
from app.repositories.base import BaseRepository


class ContactRepository(BaseRepository):
    """Repository for Contact model."""
    
    def __init__(self):
        super().__init__(Contact)
    
    def get_by_phone(self, phone_number: str) -> Optional[Contact]:
        """
        Get contact by phone number.
        
        Args:
            phone_number: Phone number to search
            
        Returns:
            Contact if found, None otherwise
        """
        return Contact.query.filter_by(phone_number=phone_number).first()
    
    def get_or_create(self, phone_number: str, name: str = None) -> tuple[Contact, bool]:
        """
        Get existing contact or create new one.
        
        Args:
            phone_number: Phone number
            name: Optional contact name
            
        Returns:
            Tuple of (contact, created) where created is True if new contact
        """
        contact = self.get_by_phone(phone_number)
        
        if contact:
            return contact, False
        
        # Create new contact
        contact = self.create(
            phone_number=phone_number,
            name=name,
            total_messages=0,
            is_lead_notified=False
        )
        return contact, True
    
    def increment_message_count(self, contact: Contact) -> Contact:
        """
        Increment total message count and update last contact time.
        
        Args:
            contact: Contact to update
            
        Returns:
            Updated contact
        """
        contact.total_messages += 1
        contact.last_contact_at = datetime.utcnow()
        self.commit()
        return contact
    
    def mark_lead_notified(self, contact: Contact) -> Contact:
        """
        Mark contact as lead notified.
        
        Args:
            contact: Contact to update
            
        Returns:
            Updated contact
        """
        contact.is_lead_notified = True
        self.commit()
        return contact
    
    def get_new_leads(self, limit: int = 100) -> list[Contact]:
        """
        Get contacts that haven't been notified as leads.
        
        Args:
            limit: Maximum number of contacts to return
            
        Returns:
            List of contacts
        """
        return Contact.query.filter_by(is_lead_notified=False).limit(limit).all()
    
    def get_recent_contacts(self, days: int = 7, limit: int = 50) -> list[Contact]:
        """
        Get contacts from the last N days.
        
        Args:
            days: Number of days to look back
            limit: Maximum number of contacts
            
        Returns:
            List of contacts
        """
        from datetime import timedelta
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        return Contact.query.filter(
            Contact.last_contact_at >= cutoff_date
        ).order_by(
            Contact.last_contact_at.desc()
        ).limit(limit).all()
