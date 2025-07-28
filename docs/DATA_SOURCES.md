# 📊 Veri Kaynakları Dokümantasyonu

## 🎯 Genel Bakış

Projemiz **çoklu veri kaynağı** yaklaşımı kullanarak finansal veri toplar. Bu yaklaşım:
- **Güvenilirlik** sağlar (bir kaynak çalışmazsa diğerleri devreye girer)
- **Veri kalitesi** artırır (farklı kaynaklardan doğrulama)
- **Maliyet** optimize eder (ücretsiz ve ücretli kaynakları birleştirir)
- **Performans** iyileştirir (önbellekleme ve rate limiting)

## 🔧 Mevcut Veri Kaynakları

### 1. **Yahoo Finance** (Ana Kaynak) ✅
```python
# Ücretsiz, güvenilir, BIST desteği
- Canlı veri akışı
- BIST hisseleri (.IS uzantısı)
- 1m, 5m, 15m, 30m, 1h, 1d aralıkları
- OHLCV verisi
- Geçmiş veri (7d, 30d, 1y, max)
```

**Avantajlar:**
- ✅ Ücretsiz
- ✅ BIST hisseleri desteği
- ✅ Güvenilir API
- ✅ Kapsamlı veri

**Dezavantajlar:**
- ⚠️ Rate limiting (dakikada 10 istek)
- ⚠️ Bazen gecikmeli veri

### 2. **Alpha Vantage** (Premium) 🔑
```python
# API anahtarı gerekli
- Gerçek zamanlı veri
- Gelişmiş teknik göstergeler
- Yüksek kaliteli veri
- 500+ API isteği/gün (ücretsiz)
```

**Kurulum:**
```bash
# API anahtarı al: https://www.alphavantage.co/support/#api-key
export ALPHA_VANTAGE_KEY="your_api_key_here"
```

### 3. **Finnhub** (Premium) 🔑
```python
# API anahtarı gerekli
- Gerçek zamanlı veri
- 60 API isteği/dakika
- Kapsamlı finansal veri
```

**Kurulum:**
```bash
# API anahtarı al: https://finnhub.io/
export FINNHUB_KEY="your_api_key_here"
```

### 4. **Yerel CSV Dosyaları** 📁
```python
# data/historical/ klasöründe
- Geçmiş veri arşivi
- Hızlı erişim
- İnternet bağımsız
```

**Kullanım:**
```python
# Veri kaydet
collector.sources['local_csv'].save_data("AKBNK", data)

# Veri oku
data = await collector.sources['local_csv'].get_stock_data("AKBNK")
```

### 5. **SQLite Veritabanı** 💾
```python
# data/market_data.db
- Yerel veritabanı
- Hızlı sorgular
- Veri bütünlüğü
```

**Kullanım:**
```python
# Veri kaydet
collector.sources['sqlite_db'].save_data("AKBNK", data)

# Veri oku
data = await collector.sources['sqlite_db'].get_stock_data("AKBNK")
```

### 6. **Redis Önbellek** ⚡
```python
# Hızlı önbellekleme
- 1 saat TTL
- Otomatik temizleme
- Yüksek performans
```

**Kurulum:**
```bash
# Redis başlat
docker run -d -p 6379:6379 redis:7-alpine

# Veya Docker Compose ile
docker-compose up redis
```

## 🚀 Kurulum ve Yapılandırma

### 1. **Environment Variables**
```bash
# .env dosyası oluştur
cp .env.example .env

# API anahtarlarını ekle
ALPHA_VANTAGE_KEY=your_key_here
FINNHUB_KEY=your_key_here
POLYGON_KEY=your_key_here
IEX_KEY=your_key_here
QUANDL_KEY=your_key_here
BINANCE_KEY=your_key_here
BINANCE_SECRET=your_secret_here
```

### 2. **Veri Dizinleri**
```bash
# Dizinleri oluştur
mkdir -p data/historical
mkdir -p data/cache
mkdir -p data/models
mkdir -p logs
```

### 3. **Docker ile Kurulum**
```bash
# Redis ve PostgreSQL başlat
docker-compose up -d postgres redis

# Veri kaynaklarını test et
python src/data/collectors/data_source_test.py
```

## 📊 Veri Formatı

### **Standart OHLCV Formatı**
```python
DataFrame:
- timestamp: DatetimeIndex
- open: float (Açılış fiyatı)
- high: float (En yüksek fiyat)
- low: float (En düşük fiyat)
- close: float (Kapanış fiyatı)
- volume: int (İşlem hacmi)
```

### **Örnek Veri**
```python
                    open    high     low   close  volume
timestamp
2024-01-15 09:30:00  100.50  101.20   99.80  100.90    1500
2024-01-15 09:31:00  100.90  102.10  100.70  101.80    2200
2024-01-15 09:32:00  101.80  102.50  101.60  102.30    1800
```

## 🔄 Veri Akışı

### **Gerçek Zamanlı Veri Akışı**
```python
# 1. API'den veri al
data = await collector.get_stock_data("AKBNK", period="1d", interval="1m")

# 2. Veri kalitesini kontrol et
quality = DataQualityChecker.check_data_quality(data)

# 3. Önbelleğe kaydet
collector.sources['redis_cache'].save_data("AKBNK", data)

# 4. Yerel dosyaya kaydet
collector.sources['local_csv'].save_data("AKBNK", data)
```

### **Geçmiş Veri Akışı**
```python
# 1. Yerel kaynaklardan kontrol et
data = await collector.sources['local_csv'].get_stock_data("AKBNK")

# 2. Yerel veri yoksa API'den al
if data is None:
    data = await collector.sources['yahoo_finance'].get_stock_data("AKBNK", period="30d")

# 3. Veritabanına kaydet
collector.sources['sqlite_db'].save_data("AKBNK", data)
```

## 🧪 Test ve Doğrulama

### **Veri Kaynağı Testleri**
```bash
# Tüm kaynakları test et
python src/data/collectors/data_source_test.py

# Belirli kaynağı test et
python -c "
import asyncio
from src.data.collectors.multi_source_collector import MultiSourceDataCollector

async def test_source():
    collector = MultiSourceDataCollector()
    data = await collector.sources['yahoo_finance'].get_stock_data('AKBNK')
    print(f'Veri noktası: {len(data) if data is not None else 0}')

asyncio.run(test_source())
"
```

### **Veri Kalitesi Kontrolü**
```python
from src.data.collectors.multi_source_collector import DataQualityChecker

# Veri kalitesini kontrol et
quality = DataQualityChecker.check_data_quality(data)

print(f"Kalite: {quality['quality']}")
print(f"Sorunlar: {quality['issues']}")
print(f"Veri noktası: {quality['data_points']}")
```

## ⚡ Performans Optimizasyonu

### **Rate Limiting**
```python
# Her kaynak için rate limit
Yahoo Finance: 10 istek/dakika
Alpha Vantage: 5 istek/dakika
Finnhub: 60 istek/dakika
```

### **Önbellekleme Stratejisi**
```python
# 1. Redis (1 saat TTL)
# 2. SQLite (kalıcı)
# 3. CSV (yedek)
# 4. API (son çare)
```

### **Paralel İşleme**
```python
# Birden fazla hisse için paralel veri toplama
symbols = ["AKBNK", "GARAN", "ASELS"]
data = await collector.get_realtime_data(symbols)
```

## 🔧 Sorun Giderme

### **Yaygın Sorunlar**

#### 1. **API Anahtarı Hatası**
```bash
# Hata: Alpha Vantage API anahtarı bulunamadı
# Çözüm: Environment variable'ı kontrol et
echo $ALPHA_VANTAGE_KEY
```

#### 2. **Rate Limiting Hatası**
```bash
# Hata: Too many requests
# Çözüm: Rate limiting ayarlarını kontrol et
# config/settings.py dosyasında rate_limit değerlerini artır
```

#### 3. **Veri Formatı Hatası**
```python
# Hata: Gerekli sütun bulunamadı
# Çözüm: Veri formatını kontrol et
print(data.columns)
print(data.head())
```

#### 4. **Bağlantı Hatası**
```bash
# Hata: Connection timeout
# Çözüm: İnternet bağlantısını kontrol et
# Proxy ayarlarını kontrol et
```

### **Debug Modu**
```python
# Debug modunu etkinleştir
import logging
logging.basicConfig(level=logging.DEBUG)

# Detaylı log
logger.debug(f"API isteği: {url}")
logger.debug(f"API yanıtı: {response.status_code}")
```

## 📈 Veri Kaynağı Karşılaştırması

| Kaynak | Ücret | Rate Limit | BIST Desteği | Veri Kalitesi | Gecikme |
|--------|--------|------------|---------------|---------------|---------|
| Yahoo Finance | Ücretsiz | 10/dk | ✅ | Yüksek | 1-2 dk |
| Alpha Vantage | Ücretsiz/Premium | 5/dk | ✅ | Çok Yüksek | <1 dk |
| Finnhub | Ücretsiz/Premium | 60/dk | ✅ | Yüksek | <1 dk |
| Local CSV | - | - | ✅ | Değişken | - |
| SQLite | - | - | ✅ | Yüksek | - |
| Redis | - | - | ✅ | Yüksek | - |

## 🎯 Öneriler

### **Ücretsiz Kullanım İçin**
1. **Yahoo Finance** (ana kaynak)
2. **Local CSV** (yedek)
3. **SQLite** (önbellek)

### **Profesyonel Kullanım İçin**
1. **Alpha Vantage** (premium)
2. **Finnhub** (premium)
3. **Redis** (önbellek)
4. **Yahoo Finance** (yedek)

### **Yüksek Performans İçin**
1. **Redis** (hızlı önbellek)
2. **SQLite** (yerel veritabanı)
3. **CSV** (arşiv)
4. **API** (güncelleme)

## 📚 Ek Kaynaklar

- [Yahoo Finance API](https://finance.yahoo.com/)
- [Alpha Vantage API](https://www.alphavantage.co/)
- [Finnhub API](https://finnhub.io/)
- [Redis Documentation](https://redis.io/documentation)
- [SQLite Documentation](https://www.sqlite.org/docs.html)

---

**💡 İpucu:** Veri kaynaklarını test etmek için `python src/data/collectors/data_source_test.py` komutunu çalıştırın! 