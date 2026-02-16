"""Conversation repository for message logging."""
from typing import List, Optional
from datetime import datetime, timedelta
from app.models import Conversation
from app.repositories.base import BaseRepository


class ConversationRepository(BaseRepository):
    """Repository for Conversation model."""
    
    def __init__(self):
        super().__init__(Conversation)
    
    def log_message(
        self, 
        contact_id: int, 
        message_text: str, 
        direction: str,
        response_type: str = None,
        ai_model: str = None,
        status: str = 'sent'
    ) -> Conversation:
        """
        Log a message to database.
        
        Args:
            contact_id: Contact ID
            message_text: Message content
            direction: 'inbound' or 'outbound'
            response_type: 'keyword' | 'ai' | 'ai_cached'
            ai_model: AI model used (if applicable)
            status: Message status
            
        Returns:
            Created conversation record
        """
        return self.create(
            contact_id=contact_id,
            message_text=message_text,
            direction=direction,
            response_type=response_type,
            ai_model=ai_model,
            status=status
        )
    
    def get_by_contact(self, contact_id: int, limit: int = 50) -> List[Conversation]:
        """
        Get conversations for a contact.
        
        Args:
            contact_id: Contact ID
            limit: Maximum number of messages
            
        Returns:
            List of conversations
        """
        return Conversation.query.filter_by(
            contact_id=contact_id
        ).order_by(
            Conversation.created_at.desc()
        ).limit(limit).all()
    
    def get_recent(self, hours: int = 24, limit: int = 100) -> List[Conversation]:
        """
        Get recent conversations.
        
        Args:
            hours: Number of hours to look back
            limit: Maximum number of conversations
            
        Returns:
            List of conversations
        """
        cutoff_time = datetime.utcnow() - timedelta(hours=hours)
        
        return Conversation.query.filter(
            Conversation.created_at >= cutoff_time
        ).order_by(
            Conversation.created_at.desc()
        ).limit(limit).all()
    
    def get_conversation_history(
        self, 
        contact_id: int, 
        limit: int = 10
    ) -> List[Conversation]:
        """
        Get conversation history for context (most recent first).
        
        Args:
            contact_id: Contact ID
            limit: Number of messages to retrieve
            
        Returns:
            List of recent conversations
        """
        return Conversation.query.filter_by(
            contact_id=contact_id
        ).order_by(
            Conversation.created_at.desc()
        ).limit(limit).all()
    
    def count_by_response_type(self, response_type: str, days: int = 7) -> int:
        """
        Count messages by response type in last N days.
        
        Args:
            response_type: Response type to count
            days: Number of days to look back
            
        Returns:
            Count of messages
        """
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        return Conversation.query.filter(
            Conversation.response_type == response_type,
            Conversation.created_at >= cutoff_date
        ).count()
