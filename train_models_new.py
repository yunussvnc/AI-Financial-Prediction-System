import os
import sys
import joblib
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from loguru import logger
from pathlib import Path

# Konfigürasyon modülü
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from config import settings as config

# Data collectors
from src.data.collectors.yahoo_finance_collector import YahooFinanceCollector

# Model
from src.models.classical.xgboost_model import AdvancedMLModels


def prepare_simple_features(df):
    """Basit teknik özellikler hazırla (teknik göstergeler olmadan)"""
    try:
        if df is None or len(df) < 10:
            return None
            
        # Kopya oluştur
        features = df.copy()
        
        # Temel fiyat hareketleri
        features['price_change'] = features['close'].pct_change()
        features['high_low_ratio'] = features['high'] / features['low']
        features['volume_change'] = features['volume'].pct_change()
        
        # Basit moving averages
        for window in [5, 10, 20]:
            features[f'ma_{window}'] = features['close'].rolling(window=window).mean()
            features[f'price_to_ma_{window}'] = features['close'] / features[f'ma_{window}']
        
        # Volatilite
        features['volatility'] = features['price_change'].rolling(window=10).std()
        
        # RSI benzeri momentum
        delta = features['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        features['momentum'] = 100 - (100 / (1 + rs))
        
        # Bollinger Bands benzeri
        ma20 = features['close'].rolling(window=20).mean()
        std20 = features['close'].rolling(window=20).std()
        features['upper_band'] = ma20 + (std20 * 2)
        features['lower_band'] = ma20 - (std20 * 2)
        features['bb_position'] = (features['close'] - features['lower_band']) / (features['upper_band'] - features['lower_band'])
        
        # Target: Gelecekteki fiyat hareketi
        features['target'] = (features['close'].shift(-1) > features['close']).astype(int)
        
        # NaN değerleri temizle
        features = features.dropna()
        
        # Sadece sayısal sütunları seç
        numeric_features = features.select_dtypes(include=[np.number])
        
        return numeric_features
        
    except Exception as e:
        logger.error(f"Feature hazırlama hatası: {str(e)}")
        return None


def train_specific_model(stock, interval, model_type, features, original_df):
    """Belirli bir model tipini eğit"""
    try:
        if features is None or len(features) < 5:
            return False
            
        # Target ve feature ayrımı
        if 'target' not in features.columns:
            return False
            
        X = features.drop(['target'], axis=1)
        y = features['target']
        
        if len(X) < 5 or len(y) < 5:
            return False
        
        # Model instance
        model = AdvancedMLModels()
        
        # Model tipine göre eğitim
        if model_type == 'xgboost':
            trained_model = model.train_xgboost_model(X, y)
        elif model_type == 'ensemble':
            trained_model = model.train_ensemble_model(X, y)
        elif model_type == 'deep_learning':
            trained_model = model.train_deep_learning_model(X, y)
        else:
            return False
            
        if trained_model is None:
            return False
        
        # Model kaydet
        model_dir = os.path.join(os.getcwd(), "models", stock, interval)
        os.makedirs(model_dir, exist_ok=True)
        
        model_path = os.path.join(model_dir, f"{model_type}_model.pkl")
        joblib.dump(trained_model, model_path)
        
        # Feature bilgilerini kaydet
        feature_info = {
            'feature_names': list(X.columns),
            'n_features': len(X.columns),
            'trained_at': datetime.now().isoformat()
        }
        
        feature_path = os.path.join(model_dir, f"{model_type}_features.pkl")
        joblib.dump(feature_info, feature_path)
        
        return True
        
    except Exception as e:
        logger.error(f"Model eğitim hatası ({stock}-{interval}-{model_type}): {str(e)}")
        return False


def create_model_directories(base_dir, stocks, intervals):
    """Model dizinlerini oluştur"""
    for stock in stocks:
        for interval in intervals:
            model_dir = os.path.join(base_dir, stock, interval)
            os.makedirs(model_dir, exist_ok=True)


def train_all_models():
    """10 hisse için tüm model tiplerini eğit"""
    stocks = ['AKBNK', 'GARAN', 'ISCTR', 'KCHOL', 'VAKBN', 'SAHOL', 'EREGL', 'TUPRS', 'SISE', 'BIMAS']
    intervals = ['5min', '15min', '30min']
    model_types = ['xgboost', 'ensemble', 'deep_learning']
    
    # Model dosyaları için dizin yapısı oluştur
    base_dir = os.path.join(os.getcwd(), "models")
    create_model_directories(base_dir, stocks, intervals)
    
    logger.info(f"🚀 {len(stocks)} hisse için {len(intervals)} interval ile model eğitimi başlıyor...")
    
    trained_count = 0
    
    for stock in stocks:
        for interval in intervals:
            logger.info(f"📊 {stock} - {interval} eğitimi başlıyor...")
            
            try:
                # Daha uzun veri toplama (3 ay)
                end_date = datetime.now()
                start_date = end_date - timedelta(days=90)
                logger.info(f"Veri toplama: {start_date.strftime('%Y-%m-%d')} - {end_date.strftime('%Y-%m-%d')}")
                
                collector = YahooFinanceCollector()
                df = collector.get_historical_data(stock, start_date, end_date, "1d")  # Günlük veri
                
                if df is None or len(df) < 20:
                    logger.warning(f"❌ {stock} - {interval}: Yeterli veri yok (minimum 20 satır)")
                    continue
                    
                logger.info(f"✅ {stock} verisi toplandı: {len(df)} satır")
                
                # Basit feature engineering (teknik göstergeler olmadan)
                features = prepare_simple_features(df)
                if features is None or len(features) < 10:
                    logger.warning(f"❌ {stock} - {interval}: Feature hazırlama hatası")
                    continue
                
                logger.info(f"✅ {stock} - {interval}: Features hazırlandı: {len(features)} satır, {features.shape[1]} feature")
                
                # Tüm model tiplerini eğit
                for model_type in model_types:
                    success = train_specific_model(stock, interval, model_type, features, df)
                    if success:
                        trained_count += 1
                        logger.info(f"🎯 {stock} - {interval} - {model_type}: Model eğitimi başarılı")
                    else:
                        logger.warning(f"❌ {stock} - {interval} - {model_type}: Model eğitimi başarısız")
                        
            except Exception as e:
                logger.error(f"❌ {stock} - {interval} eğitim hatası: {str(e)}")
                continue
    
    logger.info(f"🎉 Eğitim tamamlandı: {trained_count}/{len(stocks) * len(intervals) * len(model_types)} başarılı")


if __name__ == "__main__":
    train_all_models()
