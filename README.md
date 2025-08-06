# 🚀 AI-Powered Financial Market Prediction System

**Türk hisse senetleri (BIST) ve kripto para piyasaları için gelişmiş AI destekli tahmin ve analiz sistemi**

## 📋 Proje Özellikleri

### 🎯 Ana Özellikler
- **🏦 BIST Hisse Senetleri Analizi**: 52+ Türk hisse senedi destekli gerçek zamanlı analiz
- **₿ Kripto Para Trading Bot**: Bitcoin, Ethereum ve 20+ altcoin için anlık sinyal üretimi
- **🤖 AI Analiz Motoru**: OpenAI GPT-4 destekli profesyonel yatırım önerileri
- **📈 Teknik Analiz**: 50+ teknik gösterge (RSI, MACD, Bollinger Bands, vb.)
- **⚡ Gerçek Zamanlı Veri**: Yahoo Finance ve Binance API entegrasyonu
- **📱 Modern Dashboard**: Streamlit tabanlı responsive web arayüzü
- **🔔 Telegram Bot**: Anlık sinyal bildirimleri ve otomasyon

## 🏗️ Proje Yapısı

```
├── src/                    # Kaynak kod
│   ├── api/               # FastAPI REST API
│   ├── dashboard/         # Streamlit web arayüzü
│   ├── data/             # Veri toplama ve işleme
│   ├── features/         # Teknik göstergeler
│   └── models/           # ML modelleri
├── data/                  # Veri depolama
│   ├── raw/              # Ham piyasa verisi
│   ├── processed/        # Temizlenmiş veri
│   └── models/           # Eğitilmiş modeller
├── notebooks/            # Jupyter notebooks
├── logs/                 # Uygulama logları
└── config/              # Konfigürasyon dosyaları
```

## 🚀 Hızlı Başlangıç

### 1. Kurulum

```bash
# Repository'yi klonlayın
git clone https://github.com/yunussvnc/AI-Financial-Prediction-System.git
cd AI-Financial-Prediction-System

# Virtual environment oluşturun
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Bağımlılıkları yükleyin
pip install -r requirements.txt

# Çevre değişkenlerini ayarlayın
copy .env.example .env
# .env dosyasını düzenleyip API anahtarlarınızı ekleyin
```

### 2. İlk Çalıştırma

```bash
# Demo modelleri oluşturun (sadece ilk sefer)
python create_demo_models.py

# API sunucusunu başlatın
python src/main.py

# Dashboard'u başlatın (yeni terminal)
streamlit run src/dashboard/app.py --server.port 8501
```

### 3. Erişim Adresleri

- **Dashboard**: http://localhost:8501
- **API Docs**: http://localhost:8001/docs
- **Health Check**: http://localhost:8001/health

### Option 2: Docker (Optional - Production Deployment)

```bash
# Build and start all services
docker-compose up --build

# API: http://localhost:8000
# Dashboard: http://localhost:8501
```

## 📦 Dependencies

- **Light build**: `requirements-light.txt` (faster, core features)
- **Full build**: `requirements.txt` (all ML features including TensorFlow)

## 🔧 Development

### Cleaning Up

```bash
# Clean Python cache and temporary files
python cleanup.py

# Clean Docker resources
python docker_cleanup.py
```

### Testing

```bash
# Run system tests
python test_system.py
```

## 📊 Features

- **Data Collection**: Yahoo Finance integration for BIST stocks
- **Technical Analysis**: 50+ technical indicators
- **Machine Learning**: XGBoost, Random Forest models
- **Web API**: FastAPI with automatic documentation
- **Dashboard**: Interactive Streamlit interface
- **Real-time Updates**: Live market data integration

## 🔧 Configuration

Edit `config/settings.py` to customize:

- Database connections
- API settings
- Model parameters
- Data sources

## 📈 Usage

1. **Data Collection**: System automatically fetches market data
2. **Feature Engineering**: Technical indicators calculated automatically
3. **Model Training**: Train models on historical data
4. **Predictions**: Get predictions via API or dashboard
5. **Monitoring**: View logs and metrics in dashboard

## 🐳 Docker Services

- `postgres`: Database for storing market data
- `redis`: Caching layer for performance
- `api`: FastAPI application server
- `dashboard`: Streamlit web interface

## 📝 Logging

Logs are stored in `logs/app.log` with rotation and configurable levels.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## ⚠️ Disclaimer

Bu sistem eğitim ve araştırma amaçlıdır. Yatırım tavsiyesi değildir. Kripto para ve hisse senedi yatırımları risklidir. Sadece kaybetmeyi göze alabileceğiniz para ile yatırım yapın.

## 📞 İletişim

- GitHub Issues: [Sorun bildir](https://github.com/yunussvnc/AI-Financial-Prediction-System/issues)
- Repository: [GitHub](https://github.com/yunussvnc/AI-Financial-Prediction-System)

---

⭐ Bu projeyi beğendiyseniz yıldız verin!
