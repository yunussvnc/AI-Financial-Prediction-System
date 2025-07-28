"""
Binance API Konfigürasyon Dosyası
API anahtarlarınızı buraya girin
"""

# Binance API Anahtarları
# NOT: Bu dosyayı GitHub'a yüklemeyin! .gitignore'a ekleyin
# API anahtarlarınızı aldıktan sonra aşağıdaki satırları güncelleyin:

BINANCE_API_KEY = "vMGE681EJmdH1vsjKYfnr78LJDtpEBMoHW8SdGR5hSuFjkbTklxYb30ZNJl3XAA"
BINANCE_API_SECRET = "c3JP9A9piRDDSmTDI4nMaUn4oQI7btXXP4CdCaUcmQPKZ394gKwbJIvu1G0XSXdA"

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
