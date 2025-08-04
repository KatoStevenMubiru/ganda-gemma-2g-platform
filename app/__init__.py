import os
import logging
import redis
from flask import Flask
from flask_cors import CORS
from app.config import config

def create_app(config_name=None):
    """Application factory pattern for Flask app creation"""
    
    if config_name is None:
        config_name = os.getenv('ENVIRONMENT', 'default')
    
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Enable CORS for API endpoints
    CORS(app)
    
    # Configure logging
    logging.basicConfig(
        level=getattr(logging, app.config['LOG_LEVEL']),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Initialize Redis connection
    try:
        app.redis = redis.from_url(app.config['REDIS_URL'])
        app.redis.ping()  # Test connection
        app.logger.info("Redis connection established")
    except Exception as e:
        app.logger.error(f"Redis connection failed: {str(e)}")
        # Graceful degradation - continue without Redis
        app.redis = None
    
    # Register blueprints
    from app.routes.channels.sms_routes import sms_bp
    from app.routes.channels.ussd_routes import ussd_bp
    from app.routes.channels.whatsapp_routes import whatsapp_bp
    from app.routes.callbacks import callbacks_bp
    from app.routes.admin import admin_bp
    
    app.register_blueprint(sms_bp, url_prefix='/api/sms')
    app.register_blueprint(ussd_bp, url_prefix='/api/ussd')
    app.register_blueprint(whatsapp_bp, url_prefix='/api/whatsapp')
    app.register_blueprint(callbacks_bp, url_prefix='/api/callbacks')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    
    # Health check endpoint
    @app.route('/health')
    def health_check():
        """Health check endpoint for monitoring"""
        redis_status = "connected" if app.redis and app.redis.ping() else "disconnected"
        return {
            'status': 'healthy',
            'environment': config_name,
            'redis': redis_status,
            'services': {
                'sms': 'enabled',
                'ussd': 'enabled',
                'whatsapp': 'enabled' if app.config['ENABLE_WHATSAPP'] else 'disabled'
            }
        }
    
    return app