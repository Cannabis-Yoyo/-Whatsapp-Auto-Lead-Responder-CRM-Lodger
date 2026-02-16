"""Flask application factory."""
import os
from pathlib import Path
from flask import Flask
from app.config import config_dict
from app.extensions import db, limiter
from app.utils import setup_logger


def create_app(config_name=None):
    """
    Create and configure Flask application.
    
    Args:
        config_name: Configuration name ('development', 'production', 'testing')
        
    Returns:
        Configured Flask application
    """
    # CRITICAL: Create directories FIRST before anything else
    # Get the project root (parent of app directory)
    project_root = Path(__file__).parent.parent
    os.makedirs(project_root / 'data', exist_ok=True)
    os.makedirs(project_root / 'logs', exist_ok=True)
    
    # Create Flask app
    app = Flask(__name__)
    
    # Load configuration
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')
    
    app.config.from_object(config_dict.get(config_name, config_dict['default']))
    
    # Initialize extensions
    db.init_app(app)
    limiter.init_app(app)
    
    # Setup logging
    with app.app_context():
        setup_logger(app)
    
    # Register blueprints
    from app.api.webhook import webhook_bp
    app.register_blueprint(webhook_bp)
    
    # Create database tables
    with app.app_context():
        # Create all tables
        db.create_all()
        app.logger.info("Database tables created")
    
    # Add root route
    @app.route('/')
    def index():
        return {
            'name': 'WhatsApp Auto-Responder API',
            'version': '1.0.0',
            'status': 'running',
            'endpoints': {
                'webhook': '/webhook/whatsapp',
                'health': '/webhook/health'
            }
        }
    
    return app