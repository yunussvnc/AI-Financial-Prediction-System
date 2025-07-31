"""
Feature Flags Configuration
Centralized feature management system
"""
import os
from typing import Dict, Any

# Güvenli import - circular import'u önlemek için
try:
    from .env_config import env_config
except ImportError:
    # Fallback - direct environment read
    class FallbackConfig:
        OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
    env_config = FallbackConfig()


class FeatureFlags:
    """Centralized feature flag management"""
    
    def __init__(self):
        self._features = {}
        self._load_features()
    
    def _load_features(self):
        """Load feature flags from environment and dependencies"""
        # Core features
        self._features['OPENAI_ENABLED'] = self._check_openai()
        self._features['CRYPTO_BOT_ENABLED'] = self._check_crypto_bot()
        self._features['FINNHUB_ENABLED'] = self._check_finnhub()
        self._features['ADVANCED_FEATURES_ENABLED'] = self._check_advanced_features()
        self._features['NEW_FEATURES_ENABLED'] = self._check_new_features()
        self._features['TELEGRAM_BOT_ENABLED'] = self._check_telegram_bot()
        
        # Optional ML features
        self._features['TENSORFLOW_ENABLED'] = self._check_tensorflow()
        self._features['PROPHET_ENABLED'] = self._check_prophet()
        
        # Legacy features
        self._features['GEMINI_ENABLED'] = False  # Deprecated
        self._features['CRYPTO_ENABLED'] = self._features['CRYPTO_BOT_ENABLED']
        
    def _check_openai(self) -> bool:
        """Check OpenAI availability"""
        try:
            import openai
            # API key kontrolü
            api_key = env_config.OPENAI_API_KEY
            if api_key and api_key.strip():
                return True
            return False
        except ImportError:
            return False
        except Exception:
            return False
    
    def _check_crypto_bot(self) -> bool:
        """Check Crypto Bot availability"""
        try:
            from crypto_trading_bot import CryptoTradingBot
            return True
        except ImportError:
            return False
    
    def _check_finnhub(self) -> bool:
        """Check Finnhub API availability"""
        try:
            from src.data.collectors.finnhub_collector import FinnhubAPI
            return True
        except ImportError:
            return False
    
    def _check_advanced_features(self) -> bool:
        """Check advanced features availability"""
        try:
            from src.advanced_features.websocket_data_collector import AdvancedDataCollector
            return True
        except ImportError:
            return False
    
    def _check_new_features(self) -> bool:
        """Check new features availability"""
        try:
            from src.data.collectors.rss_news_collector import RSSNewsCollector
            from src.features.technical_indicators.advanced_ta import AdvancedTechnicalAnalyzer
            return True
        except ImportError:
            return False
    
    def _check_telegram_bot(self) -> bool:
        """Check Telegram Bot availability"""
        try:
            import telegram
            return True
        except ImportError:
            return False
    
    def _check_tensorflow(self) -> bool:
        """Check TensorFlow availability"""
        try:
            import tensorflow
            return True
        except ImportError:
            return False
    
    def _check_prophet(self) -> bool:
        """Check Prophet availability"""
        try:
            from prophet import Prophet
            return True
        except ImportError:
            return False
    
    def is_enabled(self, feature_name: str) -> bool:
        """Check if a feature is enabled"""
        return self._features.get(feature_name, False)
    
    def get_enabled_features(self) -> Dict[str, bool]:
        """Get all enabled features"""
        return {k: v for k, v in self._features.items() if v}
    
    def get_all_features(self) -> Dict[str, bool]:
        """Get all features with their status"""
        return self._features.copy()
    
    def reload_features(self):
        """Reload feature flags"""
        self._load_features()


# Global feature flags instance
feature_flags = FeatureFlags()

# Convenience functions
def is_feature_enabled(feature_name: str) -> bool:
    """Check if a feature is enabled"""
    return feature_flags.is_enabled(feature_name)

def get_enabled_features() -> Dict[str, bool]:
    """Get enabled features"""
    return feature_flags.get_enabled_features()

def print_feature_status():
    """Print feature status for debugging"""
    print("\n🚀 Feature Flags Status:")
    print("=" * 50)
    for feature, status in feature_flags.get_all_features().items():
        icon = "✅" if status else "❌"
        print(f"{icon} {feature}: {status}")
    print("=" * 50)
