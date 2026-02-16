"""Contact model for storing contact information."""
from datetime import datetime
from app.extensions import db


class Contact(db.Model):
    """Contact model - stores contact information and tracking metadata."""
    
    __tablename__ = 'contacts'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    phone_number = db.Column(db.String(20), unique=True, nullable=False, index=True)
    name = db.Column(db.String(100))
    first_contact_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    last_contact_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    total_messages = db.Column(db.Integer, default=0, nullable=False)
    is_lead_notified = db.Column(db.Boolean, default=False, nullable=False)
    tags = db.Column(db.String(255))  # Comma-separated: 'vip,urgent,support'
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationship
    conversations = db.relationship('Conversation', backref='contact', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Contact {self.phone_number}>'
    
    def to_dict(self):
        """Convert contact to dictionary."""
        return {
            'id': self.id,
            'phone_number': self.phone_number,
            'name': self.name,
            'first_contact_at': self.first_contact_at.isoformat() if self.first_contact_at else None,
            'last_contact_at': self.last_contact_at.isoformat() if self.last_contact_at else None,
            'total_messages': self.total_messages,
            'is_lead_notified': self.is_lead_notified,
            'tags': self.tags.split(',') if self.tags else [],
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
