# Bu Dockerfile ISTEĞE BAĞLI kullanım içindir
# Normal geliştirme için Python virtual environment kullanın:
#
# python -m venv venv
# venv\Scripts\activate   (Windows)
# pip install -r requirements-light.txt
# python create_demo_models.py
# python src/main.py
#
# Docker kullanımı sadece production deployment için önerilir

# Python 3.11 base image (daha güncel ve güvenli)
FROM python:3.11-slim-bookworm

# Etiketler ekleyerek imaj hakkında bilgi sağlayın
LABEL maintainer="Your Name <your.email@example.com>"
LABEL version="1.0"
LABEL description="A secure and optimized Docker image for your application."

# Çalışma dizinini ayarla
WORKDIR /app

# Sistem bağımlılıklarını yükle ve güvenlik güncellemelerini uygula
# Paket önbelleğini temizleme ve gereksiz dosyaları kaldırma işlemleri tek bir RUN katmanında birleştirildi
RUN apt-get update && \
    apt-get upgrade -y && \
    apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    libffi-dev \
    libssl-dev \
    wget \
    build-essential && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*

# Python bağımlılıklarını kopyala ve yükle (hafif versiyon)
# requirements.txt dosyasını ayrı kopyalayarak Docker katmanlamasından faydalanıyoruz
COPY requirements-light.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir --timeout=300 --retries=3 -r requirements-light.txt

# TA-Lib kurulumu (teknik göstergeler için) - Daha güvenli HTTPS kullan
# TA-Lib indirme ve kurulum adımları tek bir RUN komutunda birleştirildi
RUN wget https://sourceforge.net/projects/ta-lib/files/ta-lib/0.4.0/ta-lib-0.4.0-src.tar.gz -O ta-lib-0.4.0-src.tar.gz && \
    tar -xvzf ta-lib-0.4.0-src.tar.gz && \
    cd ta-lib && \
    ./configure --prefix=/usr && \
    make && \
    make install && \
    cd .. && \
    rm -rf ta-lib-0.4.0-src.tar.gz ta-lib/

# Uygulama kodunu kopyala
# .dockerignore dosyası kullanarak gereksiz dosyaların kopyalanmasını engelledik
COPY . .

# Gerekli dizinleri oluştur
# mkdir -p ile dizin oluşturma garantisi
RUN mkdir -p data/models data/raw data/processed models

# Demo modelleri oluştur (eğer mevcut değilse)
# create_demo_models.py zaten uygulama kodu ile kopyalandığı için ayrı bir COPY'ye gerek yok.
# Sadece çalıştırma komutu kaldı.
RUN python create_demo_models.py

# Güvenlik için non-root kullanıcı oluştur ve yetkilendirme yap
# Kullanıcı oluşturma ve dosya sahipliğini tek adımda
RUN adduser --system --uid 1000 --group appuser && \
    chown -R appuser:appuser /app
USER appuser

# Port ayarları
EXPOSE 8000 8501

# Varsayılan komut
# Güvenlik için komutu daha açık hale getirdik ve potansiyel PATH sorunlarını engelledik
CMD ["python", "src/main.py"]