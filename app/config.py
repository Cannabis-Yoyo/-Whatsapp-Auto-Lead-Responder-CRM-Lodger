"""
Application configuration
Optimized for PythonAnywhere 512MB limit
"""
import os
from pathlib import Path
from decouple import config

BASE_DIR = Path(__file__).resolve().parent.parent


class Config:
    """Base configuration"""
    
    SECRET_KEY = config('SECRET_KEY', default='dev-secret-key-change-in-production')
    FLASK_ENV = config('FLASK_ENV', default='development')
    DEBUG = config('DEBUG', default=False, cast=bool)
    
    _db_url_env = config('DATABASE_URL', default=None)
    
    if _db_url_env and not _db_url_env.startswith('sqlite:///'):
        DATABASE_URL = _db_url_env
    elif _db_url_env and _db_url_env == 'sqlite:///data/app.db':
        db_path = BASE_DIR / 'data' / 'app.db'
        DATABASE_URL = f'sqlite:///{str(db_path).replace(os.sep, "/")}'
    elif _db_url_env:
        DATABASE_URL = _db_url_env
    else:
        db_path = BASE_DIR / 'data' / 'app.db'
        DATABASE_URL = f'sqlite:///{str(db_path).replace(os.sep, "/")}'
    
    SQLALCHEMY_DATABASE_URI = DATABASE_URL
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = config('SQLALCHEMY_ECHO', default=False, cast=bool)
    
    TWILIO_ACCOUNT_SID = config('TWILIO_ACCOUNT_SID', default='')
    TWILIO_AUTH_TOKEN = config('TWILIO_AUTH_TOKEN', default='')
    TWILIO_WHATSAPP_NUMBER = config('TWILIO_WHATSAPP_NUMBER', default='whatsapp:+14155238886')
    
    GROQ_API_KEY = config('GROQ_API_KEY', default='')
    GROQ_MODEL = config('GROQ_MODEL', default='llama-3.3-70b-versatile')
    GROQ_MAX_TOKENS = config('GROQ_MAX_TOKENS', default=150, cast=int)
    GROQ_TEMPERATURE = config('GROQ_TEMPERATURE', default=0.7, cast=float)
    
    SMTP_HOST = config('SMTP_HOST', default='smtp.gmail.com')
    SMTP_PORT = config('SMTP_PORT', default=587, cast=int)
    SMTP_USER = config('SMTP_USER', default='')
    SMTP_PASSWORD = config('SMTP_PASSWORD', default='')
    NOTIFICATION_EMAIL = config('NOTIFICATION_EMAIL', default='')
    
    RATE_LIMIT_PER_MINUTE = config('RATE_LIMIT_PER_MINUTE', default=10, cast=int)
    RATE_LIMIT_PER_HOUR = config('RATE_LIMIT_PER_HOUR', default=100, cast=int)
    
    LOG_LEVEL = config('LOG_LEVEL', default='INFO')
    LOG_FILE = config('LOG_FILE', default='logs/app.log')
    
    BUSINESS_NAME = config('BUSINESS_NAME', default='Tech Support Services')
    BUSINESS_PHONE = config('BUSINESS_PHONE', default='1-800-XXX-XXXX')
    BUSINESS_EMAIL = config('BUSINESS_EMAIL', default='sales@company.com')


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    FLASK_ENV = 'development'
    SQLALCHEMY_ECHO = True


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    FLASK_ENV = 'production'


class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    DATABASE_URL = 'sqlite:///:memory:'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'


config_dict = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}