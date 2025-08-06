# GitHub'a Yükleme Rehberi

## 📁 Proje Hazırlığı

### 1. Git Başlangıcı

```bash
# Proje dizininde git başlat
cd "d:\Yeni klasör (2)"
git init

# Uzak repository bağla
git remote add origin https://github.com/yunussvnc/Geli-misBorsaAIbotu.git
```

### 2. Güvenli Dosya Kontrolü

Aşağıdaki dosyaların `.gitignore` dosyasında olduğundan emin olun:

- `.env` (API anahtarları)
- `binance_config.py` (Binance credentials)
- `openai_config.py` (OpenAI credentials)
- `telegram_config.py` (Telegram bot token)
- `logs/*.log` (log dosyaları)
- `venv/` (virtual environment)

### 3. Dosyaları Ekleme ve Commit

```bash
# Tüm dosyaları staging area'ya ekle
git add .

# İlk commit
git commit -m "🚀 Initial commit: AI-Powered Financial Market Prediction System

✨ Features:
- BIST hisse senedi analizi (52+ sembol)
- Kripto para trading bot (20+ coin)
- OpenAI GPT-4 AI analiz entegrasyonu
- Streamlit dashboard
- FastAPI REST API
- Teknik analiz göstergeleri
- Gerçek zamanlı veri
- Docker support

🛠️ Tech Stack:
- Python 3.9+
- FastAPI + Streamlit
- OpenAI GPT-4
- TensorFlow + XGBoost
- Yahoo Finance + Binance APIs
- PostgreSQL + Redis
- Docker"
```

### 4. GitHub'a Push

```bash
# Ana branch'ı main olarak ayarla
git branch -M main

# GitHub'a yükle
git push -u origin main
```

## 🔒 Güvenlik Kontrol Listesi

### ✅ Kontrol Edin:

- [ ] `.env` dosyası `.gitignore`'da var mı?
- [ ] `*_config.py` dosyaları `.gitignore`'da var mı?
- [ ] API anahtarları koda hard-code edilmemiş mi?
- [ ] `venv/` klasörü `.gitignore`'da var mı?
- [ ] Log dosyaları `.gitignore`'da var mı?
- [ ] Büyük data dosyaları `.gitignore`'da var mı?

### 🚫 Asla GitHub'a Yüklenmemesi Gerekenler:

```
.env
.env.*
binance_config.py
openai_config.py
telegram_config.py
api_keys.py
credentials.py
secrets.py
*.log
venv/
data/raw/
data/processed/
*.db
*.sqlite
```

## 📝 Sonraki Adımlar

### 1. Repository Ayarları

- Repository'yi public/private olarak ayarlayın
- README.md'yi güncelleyin
- Topics/tags ekleyin
- License ekleyin (önerilen: MIT)

### 2. Branch Koruması

- `main` branch'ı koruma altına alın
- Pull request zorunlu hale getirin
- Code review gereksinimi ekleyin

### 3. GitHub Actions (İsteğe Bağlı)

- CI/CD pipeline kurulumu
- Otomatik test çalıştırma
- Docker image build

### 4. Dokümantasyon

- API dokümantasyonu
- Kurulum rehberi
- Kullanım örnekleri
- Troubleshooting

## 🆘 Sorun Giderme

### Git Push Sorunları

```bash
# Force push (dikkatli kullanın)
git push --force-with-lease origin main

# Merge conflict çözümü
git pull origin main
# Conflictleri çözün
git add .
git commit -m "Resolve merge conflicts"
git push origin main
```

### Dosya Silme (Eğer Yanlışlıkla Yüklendiyse)

```bash
# Dosyayı repository'den sil
git rm --cached .env
git commit -m "Remove .env file from tracking"
git push origin main

# Geçmişten tamamen sil (büyük dosyalar için)
git filter-branch --force --index-filter \
  'git rm --cached --ignore-unmatch .env' \
  --prune-empty --tag-name-filter cat -- --all
```

## 📞 Yardım

Herhangi bir sorun yaşarsanız:

1. GitHub Issues açın
2. Stack Overflow'da arayın
3. Git dokümantasyonunu okuyun

## 🎉 Tebrikler!

Projeniz artık GitHub'da! 🚀
Repository linki: https://github.com/yunussvnc/Geli-misBorsaAIbotu
