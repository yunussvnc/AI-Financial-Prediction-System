"""
Veri Kaynakları Test Modülü
"""
import asyncio
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import time
from loguru import logger

from src.data.collectors.multi_source_collector import MultiSourceDataCollector, DataQualityChecker
from config.settings import config


class DataSourceTester:
    """Veri kaynakları test sınıfı"""
    
    def __init__(self):
        self.collector = MultiSourceDataCollector()
        self.test_symbols = ["AKBNK", "GARAN", "ASELS", "THYAO", "KCHOL"]
        self.test_results = {}
    
    async def test_all_sources(self):
        """Tüm veri kaynaklarını test eder"""
        logger.info("🧪 Veri kaynakları test ediliyor...")
        
        for source_name in self.collector.sources:
            logger.info(f"📊 {source_name} test ediliyor...")
            
            source_results = {
                "symbols_tested": 0,
                "symbols_successful": 0,
                "total_data_points": 0,
                "average_quality": 0,
                "errors": []
            }
            
            for symbol in self.test_symbols:
                try:
                    # Veri topla
                    data = await self.collector.sources[source_name].get_stock_data(symbol)
                    
                    if data is not None and not data.empty:
                        # Veri kalitesini kontrol et
                        quality = DataQualityChecker.check_data_quality(data)
                        
                        source_results["symbols_successful"] += 1
                        source_results["total_data_points"] += len(data)
                        source_results["average_quality"] += 1 if quality["quality"] == "excellent" else 0.5 if quality["quality"] == "good" else 0
                        
                        logger.info(f"✅ {source_name} - {symbol}: {len(data)} satır, kalite: {quality['quality']}")
                    else:
                        source_results["errors"].append(f"{symbol}: Veri bulunamadı")
                        logger.warning(f"❌ {source_name} - {symbol}: Veri yok")
                    
                    source_results["symbols_tested"] += 1
                    
                    # Rate limiting
                    await asyncio.sleep(0.1)
                    
                except Exception as e:
                    source_results["errors"].append(f"{symbol}: {str(e)}")
                    logger.error(f"❌ {source_name} - {symbol}: {e}")
            
            # Ortalama kalite hesapla
            if source_results["symbols_successful"] > 0:
                source_results["average_quality"] /= source_results["symbols_successful"]
            
            self.test_results[source_name] = source_results
        
        self.display_test_summary()
    
    def display_test_summary(self):
        """Test sonuçlarını gösterir"""
        logger.info("\n" + "="*60)
        logger.info("📊 VERİ KAYNAKLARI TEST SONUÇLARI")
        logger.info("="*60)
        
        for source_name, results in self.test_results.items():
            success_rate = (results["symbols_successful"] / results["symbols_tested"]) * 100 if results["symbols_tested"] > 0 else 0
            
            logger.info(f"\n🔍 {source_name.upper()}")
            logger.info(f"   Test edilen sembol: {results['symbols_tested']}")
            logger.info(f"   Başarılı sembol: {results['symbols_successful']}")
            logger.info(f"   Başarı oranı: {success_rate:.1f}%")
            logger.info(f"   Toplam veri noktası: {results['total_data_points']}")
            logger.info(f"   Ortalama kalite: {results['average_quality']:.2f}")
            
            if results["errors"]:
                logger.warning(f"   Hatalar: {len(results['errors'])}")
                for error in results["errors"][:3]:  # İlk 3 hatayı göster
                    logger.warning(f"     - {error}")
    
    async def test_data_quality(self):
        """Veri kalitesi testleri"""
        logger.info("\n🔍 Veri kalitesi testleri...")
        
        # Test verisi oluştur
        test_data = pd.DataFrame({
            'timestamp': pd.date_range('2024-01-01', periods=100, freq='1min'),
            'open': np.random.randn(100).cumsum() + 100,
            'high': np.random.randn(100).cumsum() + 102,
            'low': np.random.randn(100).cumsum() + 98,
            'close': np.random.randn(100).cumsum() + 100,
            'volume': np.random.randint(1000, 10000, 100)
        })
        test_data.set_index('timestamp', inplace=True)
        
        # Kalite kontrolü
        quality = DataQualityChecker.check_data_quality(test_data)
        logger.info(f"Test verisi kalitesi: {quality}")
        
        # Eksik veri testi
        test_data_with_missing = test_data.copy()
        test_data_with_missing.iloc[10:15, 0] = np.nan  # Eksik veri ekle
        
        quality_missing = DataQualityChecker.check_data_quality(test_data_with_missing)
        logger.info(f"Eksik veri ile kalite: {quality_missing}")
    
    async def test_performance(self):
        """Performans testleri"""
        logger.info("\n⚡ Performans testleri...")
        
        # Tek kaynak testi
        start_time = time.time()
        data = await self.collector.sources['yahoo_finance'].get_stock_data("AKBNK")
        single_source_time = time.time() - start_time
        logger.info(f"Tek kaynak süresi: {single_source_time:.2f}s")
        
        # Çoklu kaynak testi
        self.collector.active_sources = ['yahoo_finance', 'local_csv', 'sqlite_db']
        
        start_time = time.time()
        data = await self.collector.get_stock_data("AKBNK")
        multi_source_time = time.time() - start_time
        logger.info(f"Çoklu kaynak süresi: {multi_source_time:.2f}s")
        
        # Veri boyutu testi
        if data is not None:
            memory_usage = data.memory_usage(deep=True).sum() / 1024  # KB
            logger.info(f"Veri boyutu: {memory_usage:.2f} KB")
    
    async def test_rate_limiting(self):
        """Rate limiting testleri"""
        logger.info("\n🔄 Rate limiting testleri...")
        
        # Hızlı istek testi
        start_time = time.time()
        requests = []
        
        for i in range(10):
            try:
                data = await self.collector.sources['yahoo_finance'].get_stock_data("AKBNK")
                requests.append(data is not None)
                await asyncio.sleep(0.1)  # Rate limiting
            except Exception as e:
                requests.append(False)
                logger.warning(f"Rate limiting hatası: {e}")
        
        end_time = time.time()
        success_rate = sum(requests) / len(requests) * 100
        
        logger.info(f"10 istek süresi: {end_time - start_time:.2f}s")
        logger.info(f"Başarı oranı: {success_rate:.1f}%")
    
    def generate_test_report(self):
        """Test raporu oluşturur"""
        report = {
            "test_date": datetime.now().isoformat(),
            "test_symbols": self.test_symbols,
            "results": self.test_results,
            "summary": {
                "total_sources": len(self.test_results),
                "working_sources": sum(1 for r in self.test_results.values() if r["symbols_successful"] > 0),
                "total_data_points": sum(r["total_data_points"] for r in self.test_results.values()),
                "average_quality": np.mean([r["average_quality"] for r in self.test_results.values() if r["symbols_successful"] > 0])
            }
        }
        
        # Raporu kaydet
        import json
        with open("data_source_test_report.json", "w") as f:
            json.dump(report, f, indent=2, default=str)
        
        logger.info("📄 Test raporu kaydedildi: data_source_test_report.json")
        return report


class DataSourceValidator:
    """Veri kaynağı doğrulayıcısı"""
    
    @staticmethod
    def validate_data_format(df: pd.DataFrame) -> Dict[str, any]:
        """Veri formatını doğrular"""
        validation = {
            "valid": True,
            "errors": [],
            "warnings": []
        }
        
        # Gerekli sütunları kontrol et
        required_columns = ['open', 'high', 'low', 'close', 'volume']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            validation["valid"] = False
            validation["errors"].append(f"Eksik sütunlar: {missing_columns}")
        
        # Veri tiplerini kontrol et
        if not df.empty:
            for col in ['open', 'high', 'low', 'close', 'volume']:
                if col in df.columns:
                    if not pd.api.types.is_numeric_dtype(df[col]):
                        validation["warnings"].append(f"{col} sayısal değil")
        
        # Tarih formatını kontrol et
        if not df.empty and df.index.name == 'timestamp':
            if not pd.api.types.is_datetime64_any_dtype(df.index):
                validation["warnings"].append("Timestamp formatı uygun değil")
        
        return validation
    
    @staticmethod
    def validate_data_consistency(df: pd.DataFrame) -> Dict[str, any]:
        """Veri tutarlılığını kontrol eder"""
        validation = {
            "valid": True,
            "errors": [],
            "warnings": []
        }
        
        if df.empty:
            validation["valid"] = False
            validation["errors"].append("Boş veri")
            return validation
        
        # Fiyat tutarlılığı
        if all(col in df.columns for col in ['high', 'low', 'open', 'close']):
            invalid_high_low = (df['high'] < df['low']).sum()
            if invalid_high_low > 0:
                validation["warnings"].append(f"{invalid_high_low} geçersiz high/low değeri")
            
            invalid_open_close = ((df['open'] < df['low']) | (df['open'] > df['high']) | 
                                (df['close'] < df['low']) | (df['close'] > df['high'])).sum()
            if invalid_open_close > 0:
                validation["warnings"].append(f"{invalid_open_close} geçersiz open/close değeri")
        
        # Sıfır değer kontrolü
        zero_values = (df == 0).sum().sum()
        if zero_values > len(df) * 0.1:  # %10'dan fazla sıfır
            validation["warnings"].append(f"Çok fazla sıfır değer: {zero_values}")
        
        # Eksik veri kontrolü
        missing_data = df.isnull().sum().sum()
        if missing_data > len(df) * 0.2:  # %20'den fazla eksik
            validation["errors"].append(f"Çok fazla eksik veri: {missing_data}")
            validation["valid"] = False
        
        return validation


async def run_data_source_tests():
    """Veri kaynağı testlerini çalıştırır"""
    tester = DataSourceTester()
    
    logger.info("🚀 Veri kaynağı testleri başlatılıyor...")
    
    # Tüm testleri çalıştır
    await tester.test_all_sources()
    await tester.test_data_quality()
    await tester.test_performance()
    await tester.test_rate_limiting()
    
    # Rapor oluştur
    report = tester.generate_test_report()
    
    logger.info("✅ Tüm testler tamamlandı!")
    return report


if __name__ == "__main__":
    # Test çalıştır
    asyncio.run(run_data_source_tests()) 