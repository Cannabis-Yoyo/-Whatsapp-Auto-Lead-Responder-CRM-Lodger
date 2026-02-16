"""Configuration model for system settings."""
from datetime import datetime
from app.extensions import db


class ConfigModel(db.Model):
    """Config model - key-value store for system settings."""
    
    __tablename__ = 'config'
    
    key = db.Column(db.String(100), primary_key=True)
    value = db.Column(db.Text, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f'<Config {self.key}={self.value}>'
    
    def to_dict(self):
        """Convert config to dictionary."""
        return {
            'key': self.key,
            'value': self.value,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
