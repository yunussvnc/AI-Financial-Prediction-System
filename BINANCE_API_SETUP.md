# 🤖 Kripto Para Trading Bot

## 📋 Özellikler

- ✅ Gerçek Binance verilerini kullanır
- 📊 25+ kripto para analizi
- 🧠 AI destekli yorum sistemi
- 📈 Teknik gösterge analizi (RSI, MACD, Bollinger Bands)
- ⚡ Anlık alım/satım sinyalleri
- 🔄 Sürekli izleme modu

## 🔐 Binance API Kurulumu

### 1. Adım: Binance Hesabı

1. [Binance.com](https://www.binance.com) adresine gidin
2. Hesap oluşturun ve kimlik doğrulama yapın
3. 2FA (İki faktörlü kimlik doğrulama) aktif edin

### 2. Adım: API Anahtarı Oluşturun

1. Binance hesabınıza giriş yapın
2. Sağ üst köşe → **Profil** → **API Management**
3. **"Create API"** butonuna tıklayın
4. API için bir isim verin (örn: "Trading Bot")
5. **"System generated"** seçeneğini işaretleyin
6. 2FA kodunu girin

### 3. Adım: API İzinlerini Ayarlayın

- ✅ **"Enable Reading"** - Aktif edin
- ✅ **"Enable Spot & Margin Trading"** - Aktif edin
- ❌ **"Enable Futures"** - Güvenlik için kapalı bırakın
- ❌ **"Enable Withdrawals"** - Güvenlik için kapalı bırakın

### 4. Adım: IP Kısıtlaması (Önerilen)

- **"Restrict access to trusted IPs only"** seçeneğini aktif edin
- Kendi IP adresinizi ekleyin

### 5. Adım: API Anahtarlarını Kaydedin

1. `binance_config.py` dosyasını açın
2. API Key ve API Secret değerlerini girin:

```python
BINANCE_API_KEY = "your_actual_api_key_here"
BINANCE_API_SECRET = "your_actual_api_secret_here"
```

## 🚀 Kullanım

### Temel Kullanım

```bash
python crypto_trading_bot.py
```

### Seçenekler

1. **Konfigürasyon dosyasından yükle** - Önerilen yöntem
2. **Manuel API anahtarı gir** - Tek seferlik kullanım
3. **API olmadan devam et** - Halka açık veriler (sınırlı)

## ⚠️ Güvenlik Uyarıları

### 🔒 API Güvenliği

- API anahtarlarınızı asla paylaşmayın
- `binance_config.py` dosyasını GitHub'a yüklemeyin
- Sadece güvenilir IP adreslerinden erişime izin verin
- Withdrawal (para çekme) izinlerini kapalı tutun

### 💰 Trading Uyarıları

- Bu bot sadece analiz yapar, otomatik işlem yapmaz
- Kripto paralar çok volatildir
- Sadece kaybetmeyi göze alabileceğiniz para ile yatırım yapın
- Her zaman stop-loss kullanın
- Kendi araştırmanızı da yapın (DYOR)

## 📊 Desteklenen Crypto Paralar

Bitcoin (BTC), Ethereum (ETH), Binance Coin (BNB), XRP, Cardano (ADA),
Solana (SOL), Polkadot (DOT), Dogecoin (DOGE), Avalanche (AVAX),
Shiba Inu (SHIB), Polygon (MATIC), Litecoin (LTC), Cosmos (ATOM),
Chainlink (LINK), Uniswap (UNI) ve daha fazlası...

## 🛠️ Gereksinimler

```bash
pip install requests pandas numpy
```

## 📞 Destek

Herhangi bir sorun yaşarsanız:

1. API anahtarlarınızın doğru olduğundan emin olun
2. İnternet bağlantınızı kontrol edin
3. Binance API limitlerini aşmadığınızdan emin olun

## 📈 Analiz Türleri

- **RSI (Relative Strength Index)** - Aşırı alım/satım seviyeleri
- **MACD (Moving Average Convergence Divergence)** - Trend değişimleri
- **Bollinger Bands** - Volatilite ve fiyat seviyeleri
- **Hacim Analizi** - İşlem hacmi değerlendirmesi
- **Momentum Göstergeleri** - Fiyat momentum analizi

---

_Bu bot sadece eğitim amaçlıdır. Finansal tavsiye değildir._
