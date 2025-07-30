#!/usr/bin/env python3
"""
Tüm modelleri eğitme scripti
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime, timedelta
from loguru import logger

from config.settings import config
from src.data.collectors.yahoo_finance_collector import YahooFinanceCollector
from src.features.technical_indicators.indicators import AdvancedTechnicalIndicators
from src.models.classical.xgboost_model import AdvancedMLModels


def train_all_models():
    """Tüm hisse senetleri için tüm modelleri eğitir"""
    
    # Initialize components
    data_collector = YahooFinanceCollector()
    technical_indicators = AdvancedTechnicalIndicators()
    ml_models = AdvancedMLModels()
    
    # Hisse sembolleri ve intervallar
    symbols = config.model.symbols[:10]  # İlk 10 hisse
    intervals = config.model.prediction_intervals
    
    logger.info(f"🚀 {len(symbols)} hisse için {len(intervals)} interval ile model eğitimi başlıyor...")
    
    success_count = 0
    total_count = len(symbols) * len(intervals)
    
    for symbol in symbols:
        for interval in intervals:
            try:
                logger.info(f"📊 {symbol} - {interval} eğitimi başlıyor...")
                
                # Veri topla (son 30 gün)
                end_date = datetime.now().strftime('%Y-%m-%d')
                start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
                
                logger.info(f"Veri toplama: {start_date} - {end_date}")
                data = data_collector.get_historical_data(
                    symbol=symbol, 
                    start_date=start_date, 
                    end_date=end_date, 
                    interval="1d"  # Günlük veri
                )
                
                if data is None or data.empty or len(data) < 20:
                    logger.warning(f"❌ {symbol} - {interval}: Yetersiz veri ({len(data) if data is not None else 0} satır)")
                    continue
                
                logger.info(f"✅ {symbol} verisi toplandı: {len(data)} satır")
                
                # Teknik göstergeleri hesapla
                logger.info("Teknik göstergeler hesaplanıyor...")
                data_with_indicators = technical_indicators.calculate_all_indicators(data)
                
                if data_with_indicators is None or data_with_indicators.empty:
                    logger.warning(f"❌ {symbol} - {interval}: Teknik gösterge hesaplama hatası")
                    continue
                
                logger.info(f"✅ Teknik göstergeler hesaplandı: {len(data_with_indicators.columns)} özellik")
                
                # Özellikleri hazırla
                logger.info("Özellikler hazırlanıyor...")
                X, y = ml_models.prepare_features(data_with_indicators)
                
                if X.empty or y.empty or len(X) < 10:
                    logger.warning(f"❌ {symbol} - {interval}: Özellik hazırlama hatası (X: {len(X)}, y: {len(y)})")
                    continue
                
                logger.info(f"✅ Özellikler hazırlandı: X({X.shape}), y({len(y)})")
                
                # 1. XGBoost modelini eğit
                logger.info("🤖 XGBoost modeli eğitiliyor...")
                success_xgb = ml_models.train_xgboost_model(X, y, symbol, interval)
                
                # 2. Ensemble modelini eğit
                logger.info("🤖 Ensemble modeli eğitiliyor...")
                success_ensemble = ml_models.train_ensemble_model(X, y, symbol, interval)
                
                # 3. Deep Learning modelini eğit
                logger.info("🤖 Deep Learning modeli eğitiliyor...")
                success_deep = ml_models.train_deep_learning_model(X, y, symbol, interval)
                
                # Sonuçları raporla
                results = []
                if success_xgb:
                    results.append("XGBoost ✅")
                else:
                    results.append("XGBoost ❌")
                    
                if success_ensemble:
                    results.append("Ensemble ✅")
                else:
                    results.append("Ensemble ❌")
                    
                if success_deep:
                    results.append("Deep ✅")
                else:
                    results.append("Deep ❌")
                
                # Modelleri kaydet
                if any([success_xgb, success_ensemble, success_deep]):
                    logger.info("💾 Modeller kaydediliyor...")
                    ml_models.save_models(symbol, interval)
                    success_count += 1
                    logger.info(f"✅ {symbol} - {interval} tamamlandı: {', '.join(results)}")
                else:
                    logger.error(f"❌ {symbol} - {interval}: Tüm modeller başarısız")
                
            except Exception as e:
                logger.error(f"❌ {symbol} - {interval} eğitim hatası: {e}")
                continue
    
    logger.info(f"🎉 Eğitim tamamlandı: {success_count}/{total_count} başarılı")


def train_specific_models(symbol: str, interval: str):
    """Belirli bir hisse için modelleri eğitir"""
    
    logger.info(f"🚀 {symbol} - {interval} için özel eğitim başlıyor...")
    
    # Initialize components
    data_collector = YahooFinanceCollector()
    technical_indicators = AdvancedTechnicalIndicators()
    ml_models = AdvancedMLModels()
    
    try:
        # Veri topla (son 60 gün - daha fazla veri)
        end_date = datetime.now().strftime('%Y-%m-%d')
        start_date = (datetime.now() - timedelta(days=60)).strftime('%Y-%m-%d')
        
        logger.info(f"Veri toplama: {start_date} - {end_date}")
        data = data_collector.get_historical_data(
            symbol=symbol, 
            start_date=start_date, 
            end_date=end_date, 
            interval="1d"
        )
        
        if data is None or data.empty:
            logger.error(f"❌ {symbol} verisi bulunamadı")
            return
        
        logger.info(f"✅ {symbol} verisi toplandı: {len(data)} satır")
        
        # Teknik göstergeleri hesapla
        data_with_indicators = technical_indicators.calculate_all_indicators(data)
        
        # Özellikleri hazırla
        X, y = ml_models.prepare_features(data_with_indicators)
        
        logger.info(f"✅ Özellikler hazırlandı: X({X.shape}), y({len(y)})")
        
        # Tüm modelleri eğit
        success_xgb = ml_models.train_xgboost_model(X, y, symbol, interval)
        success_ensemble = ml_models.train_ensemble_model(X, y, symbol, interval)
        success_deep = ml_models.train_deep_learning_model(X, y, symbol, interval)
        
        # Kaydet
        if any([success_xgb, success_ensemble, success_deep]):
            ml_models.save_models(symbol, interval)
            logger.info(f"✅ {symbol} - {interval} modelleri kaydedildi")
        
        return success_xgb, success_ensemble, success_deep
        
    except Exception as e:
        logger.error(f"❌ {symbol} - {interval} eğitim hatası: {e}")
        return False, False, False


if __name__ == "__main__":
    # Komut satırı argümanları
    if len(sys.argv) == 3:
        # Belirli hisse ve interval
        symbol = sys.argv[1].upper()
        interval = sys.argv[2]
        train_specific_models(symbol, interval)
    else:
        # Tüm modeller
        train_all_models()
