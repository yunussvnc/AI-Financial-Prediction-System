"""
Environment configuration loader
"""
import os
from typing import Optional
from pathlib import Path
from dotenv import load_dotenv

# .env dosyasını yükle
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)


class EnvironmentConfig:
    """Environment variables configuration"""
    
    # API Keys
    OPENAI_API_KEY: str = os.getenv('OPENAI_API_KEY', '')
    
    # Database
    DATABASE_URL: str = os.getenv('DATABASE_URL', 'sqlite:///./financial_data.db')
    
    # API Configuration
    API_HOST: str = os.getenv('API_HOST', '0.0.0.0')
    API_PORT: int = int(os.getenv('API_PORT', '8001'))
    DEBUG: bool = os.getenv('DEBUG', 'True').lower() == 'true'
    
    # External Services
    YAHOO_FINANCE_API_TIMEOUT: int = int(os.getenv('YAHOO_FINANCE_API_TIMEOUT', '30'))
    DATA_REFRESH_INTERVAL: int = int(os.getenv('DATA_REFRESH_INTERVAL', '300'))
    
    # Model Configuration
    MODEL_SAVE_PATH: str = os.getenv('MODEL_SAVE_PATH', './models')
    MAX_TRAINING_SAMPLES: int = int(os.getenv('MAX_TRAINING_SAMPLES', '10000'))
    MODEL_VALIDATION_SPLIT: float = float(os.getenv('MODEL_VALIDATION_SPLIT', '0.2'))
    
    # Logging
    LOG_LEVEL: str = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE: str = os.getenv('LOG_FILE', './logs/app.log')
    
    # Security
    SECRET_KEY: str = os.getenv('SECRET_KEY', 'your-secret-key-here')
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv('ACCESS_TOKEN_EXPIRE_MINUTES', '30'))
    
    # Cache
    REDIS_URL: str = os.getenv('REDIS_URL', 'redis://localhost:6379')
    CACHE_TTL: int = int(os.getenv('CACHE_TTL', '3600'))
    
    # AI Model Settings
    MODEL_TEMPERATURE: float = float(os.getenv('MODEL_TEMPERATURE', '0.7'))
    MAX_TOKENS: int = int(os.getenv('MAX_TOKENS', '1000'))
    MODEL_NAME: str = os.getenv('MODEL_NAME', 'gpt-4')
    
    @classmethod
    def validate_required_keys(cls) -> bool:
        """Gerekli environment değişkenlerini kontrol et"""
        required_keys = ['OPENAI_API_KEY']
        missing_keys = []
        
        for key in required_keys:
            value = getattr(cls, key, '')
            if not value or value.strip() == '':
                missing_keys.append(key)
        
        if missing_keys:
            raise ValueError(f"Eksik environment değişkenleri: {', '.join(missing_keys)}")
        
        return True
    
    @classmethod
    def get_openai_config(cls) -> dict:
        """OpenAI yapılandırmasını döndür"""
        return {
            'api_key': cls.OPENAI_API_KEY,
            'model': cls.MODEL_NAME,
            'temperature': cls.MODEL_TEMPERATURE,
            'max_tokens': cls.MAX_TOKENS
        }


# Global config instance
env_config = EnvironmentConfig()

# Gerekli anahtarları kontrol et
try:
    env_config.validate_required_keys()
except ValueError as e:
    print(f"⚠️ Environment yapılandırma hatası: {e}")
