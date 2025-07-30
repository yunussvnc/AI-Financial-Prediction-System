"""
Piyasa Tahmin Sistemi - Ana Uygulama
"""
import sys
import os
from loguru import logger

# Proje kök dizinini Python path'ine ekle
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import config
from src.utils.port_manager import port_manager

def setup_logging():
    """Logging konfigürasyonu"""
    logger.remove()  # Varsayılan handler'ı kaldır
    
    # Console handler
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level=config.app.log_level,
        colorize=True
    )
    
    # File handler
    logger.add(
        "logs/app.log",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level="DEBUG",
        rotation="1 day",
        retention="30 days"
    )

def create_directories():
    """Gerekli dizinleri oluşturur"""
    directories = [
        "data",
        "data/raw",
        "data/processed",
        "data/models",
        "logs"
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)

if __name__ == "__main__":
    import uvicorn
    try:
        setup_logging()
        create_directories()
        logger.info("Piyasa Tahmin Sistemi başlatılıyor...")
        logger.info(f"Desteklenen hisse senetleri: {len(config.model.symbols)}")
        logger.info(f"Tahmin aralıkları: {config.model.prediction_intervals}")
        
        # Dynamic port allocation
        api_port = port_manager.allocate_api_port()
        logger.info(f"API sunucusu başlatılıyor: http://{config.app.api_host}:{api_port}")
        
        uvicorn.run(
            "src.api.main:app",
            host=config.app.api_host,
            port=api_port,  # Dynamic port
            reload=config.app.debug,
            log_level=config.app.log_level.lower()
        )
    except KeyboardInterrupt:
        logger.info("⏹️ Uygulama kullanıcı tarafından durduruldu")
    except Exception as e:
        logger.error(f"❌ Uygulama hatası: {e}")
        sys.exit(1) 