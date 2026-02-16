"""AI cache model for caching AI-generated responses."""
from datetime import datetime
from app.extensions import db


class AICache(db.Model):
    """AI cache model - caches AI-generated responses."""
    
    __tablename__ = 'ai_cache'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    message_hash = db.Column(db.String(32), unique=True, nullable=False, index=True)  # MD5 of normalized message
    response_text = db.Column(db.Text, nullable=False)
    model_used = db.Column(db.String(100))
    hit_count = db.Column(db.Integer, default=1, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f'<AICache {self.message_hash}>'
    
    def to_dict(self):
        """Convert cache entry to dictionary."""
        return {
            'id': self.id,
            'message_hash': self.message_hash,
            'response_text': self.response_text,
            'model_used': self.model_used,
            'hit_count': self.hit_count,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
