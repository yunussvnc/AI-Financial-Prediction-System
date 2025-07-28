"""
Binance API Konfigürasyon Dosyası
API anahtarlarınızı buraya girin
"""

# Binance API Anahtarları
# NOT: Bu dosyayı GitHub'a yüklemeyin! .gitignore'a ekleyin
# API anahtarlarınızı aldıktan sonra aşağıdaki satırları güncelleyin:

BINANCE_API_KEY = "your_api_key_here"      # Buraya API Key'inizi yazın
BINANCE_API_SECRET = "your_api_secret_here"  # Buraya API Secret'ınızı yazın

# ÖRNEK:
# BINANCE_API_KEY = "AbCdEfGhIjKlMnOpQrStUvWxYz1234567890"
# BINANCE_API_SECRET = "ZyXwVuTsRqPoNmLkJiHgFeDcBa0987654321"

# Güvenlik Ayarları
USE_TESTNET = False  # Test ağı kullanmak için True yapın
MAX_DAILY_TRADES = 10  # Günlük maksimum işlem sayısı
STOP_LOSS_PERCENTAGE = 2.0  # Varsayılan stop-loss yüzdesi

# Trading Ayarları
DEFAULT_TRADE_AMOUNT = 10  # USDT cinsinden varsayılan işlem miktarı
MIN_CONFIDENCE_THRESHOLD = 0.7  # Minimum güven seviyesi

print("📋 Binance API konfigürasyonu yüklendi")
print("⚠️  API anahtarlarınızı güvenli tutun ve paylaşmayın!")
print("⚠️  Bu dosyayı güvenli tutun ve paylaşmayın!")
