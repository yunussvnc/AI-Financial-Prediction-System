# Bu Dockerfile ISTEĞE BAĞLI kullanım içindir
# Normal geliştirme için Python virtual environment kullanın:
# 
# python -m venv venv
# venv\Scripts\activate  (Windows)
# pip install -r requirements-light.txt
# python create_demo_models.py
# python src/main.py
#
# Docker kullanımı sadece production deployment için önerilir

# Python 3.11 base image (daha güncel ve güvenli)
FROM python:3.11-slim-bookworm
# Çalışma dizinini ayarla
WORKDIR /app

# Sistem bağımlılıklarını yükle ve güvenlik güncellemelerini uygula
RUN apt-get update && apt-get upgrade -y && apt-get install -y \
    gcc \
    g++ \
    libffi-dev \
    libssl-dev \
    wget \
    build-essential \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Python bağımlılıklarını kopyala ve yükle (hafif versiyon)
COPY requirements-light.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir --timeout=300 --retries=3 -r requirements-light.txt

# TA-Lib kurulumu (teknik göstergeler için) - Daha güvenli HTTPS kullan
RUN wget https://sourceforge.net/projects/ta-lib/files/ta-lib/0.4.0/ta-lib-0.4.0-src.tar.gz && \
    tar -xvzf ta-lib-0.4.0-src.tar.gz && \
    cd ta-lib/ && \
    ./configure --prefix=/usr && \
    make && \
    make install && \
    cd .. && \
    rm -rf ta-lib-0.4.0-src.tar.gz ta-lib/

# Uygulama kodunu kopyala
COPY . .

# Gerekli dizinleri oluştur
RUN mkdir -p data/models data/raw data/processed models

# Demo modelleri oluştur (eğer mevcut değilse)
COPY create_demo_models.py .
RUN python create_demo_models.py

# Güvenlik için non-root kullanıcı oluştur
RUN adduser --disabled-password --gecos "" appuser && \
    chown -R appuser:appuser /app
USER appuser

# Port ayarları
EXPOSE 8000 8501

# Varsayılan komut
CMD ["python", "src/main.py"] 