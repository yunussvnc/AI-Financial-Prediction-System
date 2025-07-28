#!/usr/bin/env python3
"""
Sistem test dosyası
"""
import sys
import os

# Proje kök dizinini Python path'ine ekle
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Temel import'ları test eder"""
    print("🔍 Temel kütüphaneler test ediliyor...")
    
    try:
        import pandas as pd
        print("✅ pandas yüklendi")
    except ImportError as e:
        print(f"❌ pandas hatası: {e}")
        return False
    
    try:
        import yfinance as yf
        print("✅ yfinance yüklendi")
    except ImportError as e:
        print(f"❌ yfinance hatası: {e}")
        return False
    
    try:
        import numpy as np
        print("✅ numpy yüklendi")
    except ImportError as e:
        print(f"❌ numpy hatası: {e}")
        return False
    
    try:
        import pandas_ta as ta
        print("✅ pandas_ta yüklendi")
    except ImportError as e:
        print(f"❌ pandas_ta hatası: {e}")
        return False
    
    try:
        from loguru import logger
        print("✅ loguru yüklendi")
    except ImportError as e:
        print(f"❌ loguru hatası: {e}")
        return False
    
    return True

def test_data_collector():
    """Veri toplayıcıyı test eder"""
    print("\n🔍 Veri toplayıcı test ediliyor...")
    
    try:
        from src.data.collectors.yahoo_finance_collector import YahooFinanceCollector
        print("✅ YahooFinanceCollector import edildi")
        
        # Basit test
        collector = YahooFinanceCollector()
        print("✅ YahooFinanceCollector oluşturuldu")
        
        return True
    except Exception as e:
        print(f"❌ Veri toplayıcı hatası: {e}")
        return False

def test_config():
    """Konfigürasyonu test eder"""
    print("\n🔍 Konfigürasyon test ediliyor...")
    
    try:
        from config.settings import config
        print("✅ Konfigürasyon yüklendi")
        print(f"📊 Desteklenen hisse sayısı: {len(config.model.symbols)}")
        print(f"⏰ Tahmin aralıkları: {config.model.prediction_intervals}")
        
        return True
    except Exception as e:
        print(f"❌ Konfigürasyon hatası: {e}")
        return False

def test_yahoo_data():
    """Yahoo Finance'den veri çekmeyi test eder"""
    print("\n🔍 Yahoo Finance veri testi...")
    
    try:
        import yfinance as yf
        
        # ASELSAN hissesini test et
        symbol = "ASELS.IS"
        ticker = yf.Ticker(symbol)
        
        # Son 5 günlük veri
        data = ticker.history(period="5d")
        
        if not data.empty:
            print(f"✅ {symbol} verisi başarıyla çekildi")
            print(f"📊 Veri boyutu: {data.shape}")
            print(f"📅 Tarih aralığı: {data.index[0].date()} - {data.index[-1].date()}")
            return True
        else:
            print(f"❌ {symbol} için veri bulunamadı")
            return False
            
    except Exception as e:
        print(f"❌ Yahoo Finance test hatası: {e}")
        return False

def main():
    """Ana test fonksiyonu"""
    print("🚀 Piyasa Tahmin Sistemi - Sistem Testi")
    print("=" * 50)
    
    tests = [
        ("Temel Kütüphaneler", test_imports),
        ("Konfigürasyon", test_config),
        ("Veri Toplayıcı", test_data_collector),
        ("Yahoo Finance Veri", test_yahoo_data)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name} testi başarılı")
            else:
                print(f"❌ {test_name} testi başarısız")
        except Exception as e:
            print(f"❌ {test_name} testi hatası: {e}")
    
    print("\n" + "=" * 50)
    print(f"📊 Test Sonuçları: {passed}/{total} başarılı")
    
    if passed == total:
        print("🎉 Tüm testler başarılı! Sistem çalışmaya hazır.")
        return True
    else:
        print("⚠️ Bazı testler başarısız. Lütfen hataları kontrol edin.")
        return False

if __name__ == "__main__":
    main() 