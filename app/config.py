import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Base configuration with common settings"""
    
    # Africa's Talking Configuration
    AT_USERNAME = os.getenv('AT_USERNAME', 'sandbox')
    AT_API_KEY = os.getenv('AT_API_KEY')
    AT_SHORTCODE = os.getenv('AT_SHORTCODE', '*123*456#')
    
    # Ganda-Gemma AI Configuration
    GANDA_GEMMA_URL = os.getenv('GANDA_GEMMA_URL', 'https://your-ganda-gemma.host/generate')
    GANDA_GEMMA_API_KEY = os.getenv('GANDA_GEMMA_API_KEY')
    
    # Database Configuration
    REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379')
    MONGODB_URL = os.getenv('MONGODB_URL', 'mongodb://localhost:27017/ganda_2g')
    POSTGRES_URL = os.getenv('POSTGRES_URL', 'postgresql://localhost/ganda_content')
    
    # Application Security
    SECRET_KEY = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'your-jwt-secret-key')
    ENVIRONMENT = os.getenv('ENVIRONMENT', 'development')
    
    # Service Configuration - Optimized for 2G constraints
    SESSION_TIMEOUT = int(os.getenv('SESSION_TIMEOUT', '180'))  # 3 minutes for USSD
    MAX_RESPONSE_LENGTH = int(os.getenv('MAX_RESPONSE_LENGTH', '160'))  # SMS limit
    SUPPORTED_LANGUAGES = os.getenv('SUPPORTED_LANGUAGES', 'luganda,english').split(',')
    
    # Feature Flags
    ENABLE_WHATSAPP = os.getenv('ENABLE_WHATSAPP', 'false').lower() == 'true'
    ENABLE_ANALYTICS = os.getenv('ENABLE_ANALYTICS', 'true').lower() == 'true'
    ENABLE_CACHING = os.getenv('ENABLE_CACHING', 'true').lower() == 'true'
    
    # WhatsApp Configuration
    WHATSAPP_API_URL = os.getenv('WHATSAPP_API_URL', 'https://graph.facebook.com/v17.0')
    WHATSAPP_ACCESS_TOKEN = os.getenv('WHATSAPP_ACCESS_TOKEN')
    WHATSAPP_PHONE_NUMBER_ID = os.getenv('WHATSAPP_PHONE_NUMBER_ID')
    WHATSAPP_VERIFY_TOKEN = os.getenv('WHATSAPP_VERIFY_TOKEN')
    
    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

class DevelopmentConfig(Config):
    """Development-specific settings"""
    DEBUG = True
    AT_USERNAME = 'sandbox'
    SESSION_TIMEOUT = 300  # Longer timeout for debugging

class ProductionConfig(Config):
    """Production-specific settings"""
    DEBUG = False
    SESSION_TIMEOUT = 180  # Strict timeout for cost control

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}