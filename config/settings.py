"""
Proje konfigürasyon ayarları
"""
import os
from typing import List
from dataclasses import dataclass, field
from dotenv import load_dotenv

load_dotenv()

@dataclass
class DatabaseConfig:
    """Veritabanı konfigürasyonu"""
    host: str = os.getenv("DB_HOST", "localhost")
    port: int = int(os.getenv("DB_PORT", "5432"))
    database: str = os.getenv("DB_NAME", "market_prediction")
    username: str = os.getenv("DB_USER", "postgres")
    password: str = os.getenv("DB_PASSWORD", "password")
    
    # Redis konfigürasyonu
    redis_host: str = os.getenv("REDIS_HOST", "localhost")
    redis_port: int = int(os.getenv("REDIS_PORT", "6379"))
    redis_password: str = os.getenv("REDIS_PASSWORD", "")
    redis_db: int = int(os.getenv("REDIS_DB", "0"))

@dataclass
class APIConfig:
    """API konfigürasyonu"""
    # Alpha Vantage API
    alpha_vantage_key: str = os.getenv("ALPHA_VANTAGE_KEY", "")
    alpha_vantage_base_url: str = "https://www.alphavantage.co/query"
    alpha_vantage_rate_limit: int = 5  # API calls per minute
    
    # Yahoo Finance
    yahoo_finance_enabled: bool = True
    yahoo_finance_rate_limit: int = 10  # API calls per minute
    
    # Finnhub API
    finnhub_key: str = os.getenv("FINNHUB_KEY", "")
    finnhub_base_url: str = "https://finnhub.io/api/v1"
    finnhub_rate_limit: int = 60  # API calls per minute
    
    # Polygon.io API (Premium)
    polygon_key: str = os.getenv("POLYGON_KEY", "")
    polygon_base_url: str = "https://api.polygon.io"
    
    # IEX Cloud API
    iex_key: str = os.getenv("IEX_KEY", "")
    iex_base_url: str = "https://cloud.iexapis.com/stable"
    
    # Quandl API
    quandl_key: str = os.getenv("QUANDL_KEY", "")
    quandl_base_url: str = "https://www.quandl.com/api/v3"
    
    # OpenAI API
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4")
    openai_max_tokens: int = int(os.getenv("OPENAI_MAX_TOKENS", "1500"))
    openai_temperature: float = float(os.getenv("OPENAI_TEMPERATURE", "0.7"))
    
    # Binance API (Kripto)
    binance_key: str = os.getenv("BINANCE_KEY", "")
    binance_secret: str = os.getenv("BINANCE_SECRET", "")
    binance_base_url: str = "https://api.binance.com"
    
    # CoinGecko API (Kripto)
    coingecko_enabled: bool = True
    coingecko_base_url: str = "https://api.coingecko.com/api/v3"

@dataclass
class DataSourceConfig:
    """Veri kaynağı konfigürasyonu"""
    # Aktif veri kaynakları
    active_sources: List[str] = None
    
    # Veri kalitesi ayarları
    min_data_points: int = 100
    max_missing_data_percent: float = 0.1
    data_validation_enabled: bool = True
    
    # Cache ayarları
    cache_enabled: bool = True
    cache_ttl: int = 300  # 5 dakika
    cache_max_size: int = 1000
    
    # Rate limiting
    rate_limit_enabled: bool = True
    default_rate_limit: int = 10  # API calls per minute
    
    # Veri formatı
    default_interval: str = "1m"
    default_period: str = "1d"
    timezone: str = "Europe/Istanbul"
    
    # Dosya yolları
    data_directory: str = os.getenv("DATA_DIR", "data")
    historical_data_dir: str = os.getenv("HISTORICAL_DATA_DIR", "data/historical")
    cache_directory: str = os.getenv("CACHE_DIR", "data/cache")
    
    def __post_init__(self):
        if self.active_sources is None:
            self.active_sources = [
                "yahoo_finance",  # Ücretsiz, güvenilir
                "local_csv",      # Yerel dosyalar
                "sqlite_db",      # Yerel veritabanı
                "redis_cache"     # Önbellek
            ]

@dataclass
class ModelConfig:
    """Model konfigürasyonu"""
    prediction_intervals: List[str] = field(default=None)
    symbols: List[str] = field(default=None)
    feature_columns: List[str] = field(default=None)
    target_column: str = "target"
    
    # Model ayarları
    model_types: List[str] = field(default=None)
    ensemble_enabled: bool = True
    deep_learning_enabled: bool = True
    
    # Eğitim ayarları
    training_data_days: int = 30
    validation_split: float = 0.2
    test_split: float = 0.1
    
    # Hyperparameter tuning
    hyperparameter_tuning_enabled: bool = True
    max_trials: int = 100
    optimization_direction: str = "maximize"
    
    def __post_init__(self):
        if self.prediction_intervals is None:
            self.prediction_intervals = ["5min", "15min", "30min"]
        
        if self.symbols is None:
            # Genişletilmiş hisse listesi (yüksek potansiyelli hisseler dahil)
            self.symbols = [
                # Orijinal 14 hisse
                "AKBNK", "GARAN", "ISCTR", "THYAO", "ASELS",
                "KCHOL", "SAHOL", "EREGL", "TUPRS", "SISE",
                "BIMAS", "HEKTS", "KRDMD", "SASA",
                
                # Yüksek potansiyelli hisseler (sistem tarafından otomatik analiz edilir)
                "YKBNK", "QNBFB", "ROKET", "STM", "AKSEN", "AKENR", "ENKAI",
                "CCOLA", "ULKER", "KONTR", "PGSUS", "SOKM", "TCELL", "GESAN", "ENJSA",
                
                # Sektör liderleri
                "TOASO", "VESTL", "KERVN", "PGSUS", "SOKM",
                
                # Teknoloji ve savunma
                "ASELS", "TCELL", "GESAN", "KERVN", "ROKET", "STM",
                
                # Enerji ve inşaat
                "ENJSA", "AKSEN", "AKENR", "TOASO", "VESTL", "ENKAI",
                
                # Gıda ve tüketim
                "ULKER", "CCOLA", "SASA",
                
                # Otomotiv
                "TOASO", "VESTL", "KONTR"
            ]
        
        if self.feature_columns is None:
            self.feature_columns = [
                'rsi_14', 'macd_12_26', 'bb_position_20', 'atr_14', 'volume_sma_20',
                'adx_14', 'supertrend', 'fib_position', 'momentum_strength',
                'price_change_1d', 'price_change_7d', 'price_change_30d',
                'volume_change_1d', 'volatility_20d', 'trend_strength'
            ]
        
        if self.model_types is None:
            self.model_types = ["xgboost", "ensemble", "deep_learning"]

@dataclass
class AppConfig:
    """Uygulama konfigürasyonu"""
    debug: bool = os.getenv("DEBUG", "False").lower() == "true"
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    data_dir: str = os.getenv("DATA_DIR", "data")
    models_dir: str = os.getenv("MODELS_DIR", "data/models")
    
    # API ayarları
    api_host: str = os.getenv("API_HOST", "0.0.0.0")
    api_port: int = int(os.getenv("API_PORT", "8001"))
    
    # Dashboard ayarları
    dashboard_host: str = os.getenv("DASHBOARD_HOST", "0.0.0.0")
    dashboard_port: int = int(os.getenv("DASHBOARD_PORT", "8501"))
    
    # Monitoring ayarları
    monitoring_enabled: bool = True
    health_check_interval: int = 60  # saniye
    performance_metrics_interval: int = 300  # 5 dakika
    
    # Security ayarları
    cors_enabled: bool = True
    rate_limiting_enabled: bool = True
    api_key_required: bool = False

@dataclass
class LoggingConfig:
    """Logging konfigürasyonu"""
    level: str = os.getenv("LOG_LEVEL", "INFO")
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    file_enabled: bool = True
    console_enabled: bool = True
    log_file: str = "logs/app.log"
    max_file_size: int = 10 * 1024 * 1024  # 10MB
    backup_count: int = 5

# Ana konfigürasyon sınıfı
@dataclass
class Config:
    """Ana konfigürasyon sınıfı"""
    database: DatabaseConfig = field(default_factory=DatabaseConfig)
    api: APIConfig = field(default_factory=APIConfig)
    data_source: DataSourceConfig = field(default_factory=DataSourceConfig)
    model: ModelConfig = field(default_factory=ModelConfig)
    app: AppConfig = field(default_factory=AppConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)

# Global konfigürasyon instance'ı
config = Config()

# Environment variables için yardımcı fonksiyonlar
def get_api_key(provider: str) -> str:
    """API anahtarını alır"""
    api_keys = {
        "alpha_vantage": config.api.alpha_vantage_key,
        "finnhub": config.api.finnhub_key,
        "polygon": config.api.polygon_key,
        "iex": config.api.iex_key,
        "quandl": config.api.quandl_key,
        "binance": config.api.binance_key
    }
    return api_keys.get(provider, "")

def is_api_enabled(provider: str) -> bool:
    """API'nin etkin olup olmadığını kontrol eder"""
    if provider == "yahoo_finance":
        return config.api.yahoo_finance_enabled
    elif provider == "coingecko":
        return config.api.coingecko_enabled
    else:
        return bool(get_api_key(provider))

def get_data_sources() -> List[str]:
    """Aktif veri kaynaklarını döndürür"""
    return config.data_source.active_sources

def get_rate_limit(provider: str) -> int:
    """Rate limit değerini alır"""
    rate_limits = {
        "alpha_vantage": config.api.alpha_vantage_rate_limit,
        "yahoo_finance": config.api.yahoo_finance_rate_limit,
        "finnhub": config.api.finnhub_rate_limit
    }
    return rate_limits.get(provider, config.data_source.default_rate_limit) 