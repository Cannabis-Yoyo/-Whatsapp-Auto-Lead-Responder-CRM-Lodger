"""Conversation model for logging all messages."""
from datetime import datetime
from app.extensions import db


class Conversation(db.Model):
    """Conversation model - logs all messages with metadata."""
    
    __tablename__ = 'conversations'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    contact_id = db.Column(db.Integer, db.ForeignKey('contacts.id', ondelete='CASCADE'), nullable=False, index=True)
    message_text = db.Column(db.Text, nullable=False)
    direction = db.Column(db.String(10), nullable=False)  # 'inbound' or 'outbound'
    response_type = db.Column(db.String(20))  # 'keyword' | 'ai' | 'ai_cached'
    ai_model = db.Column(db.String(100))  # Track AI model version
    status = db.Column(db.String(20), default='sent', nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    def __repr__(self):
        return f'<Conversation {self.id} - {self.direction}>'
    
    def to_dict(self):
        """Convert conversation to dictionary."""
        return {
            'id': self.id,
            'contact_id': self.contact_id,
            'message_text': self.message_text,
            'direction': self.direction,
            'response_type': self.response_type,
            'ai_model': self.ai_model,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
