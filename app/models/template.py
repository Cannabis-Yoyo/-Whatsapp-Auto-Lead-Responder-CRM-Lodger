"""Response template model for keyword-based responses."""
from datetime import datetime
import json
from app.extensions import db


class ResponseTemplate(db.Model):
    """Response template model - keyword-based response templates."""
    
    __tablename__ = 'response_templates'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    keywords = db.Column(db.Text, nullable=False)  # JSON: ["reset password", "forgot password"]
    response_text = db.Column(db.Text, nullable=False)
    priority = db.Column(db.Integer, default=0, nullable=False, index=True)  # Higher priority checked first
    is_active = db.Column(db.Boolean, default=True, nullable=False, index=True)
    use_count = db.Column(db.Integer, default=0, nullable=False)  # Analytics tracking
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f'<ResponseTemplate {self.name}>'
    
    def get_keywords(self):
        """Get keywords as list."""
        try:
            return json.loads(self.keywords)
        except:
            return []
    
    def set_keywords(self, keywords_list):
        """Set keywords from list."""
        self.keywords = json.dumps(keywords_list)
    
    def to_dict(self):
        """Convert template to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'keywords': self.get_keywords(),
            'response_text': self.response_text,
            'priority': self.priority,
            'is_active': self.is_active,
            'use_count': self.use_count,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
