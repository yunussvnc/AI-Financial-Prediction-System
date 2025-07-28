"""
Çoklu Veri Kaynağı Toplayıcısı
"""
import pandas as pd
import numpy as np
import requests
import yfinance as yf
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Union
import time
import asyncio
import aiohttp
from loguru import logger
import sqlite3
import redis
from pathlib import Path

from config.settings import config


class MultiSourceDataCollector:
    """Çoklu veri kaynağı toplayıcısı"""
    
    def __init__(self):
        self.sources = {
            'yahoo_finance': YahooFinanceSource(),
            'alpha_vantage': AlphaVantageSource(),
            'finnhub': FinnhubSource(),
            'local_csv': LocalCSVSource(),
            'sqlite_db': SQLiteSource(),
            'redis_cache': RedisSource()
        }
        
        self.active_sources = ['yahoo_finance']  # Varsayılan
        self.data_cache = {}
        self.last_update = {}
        
    def add_source(self, source_name: str):
        """Veri kaynağı ekler"""
        if source_name in self.sources:
            self.active_sources.append(source_name)
            logger.info(f"Veri kaynağı eklendi: {source_name}")
    
    def remove_source(self, source_name: str):
        """Veri kaynağı kaldırır"""
        if source_name in self.active_sources:
            self.active_sources.remove(source_name)
            logger.info(f"Veri kaynağı kaldırıldı: {source_name}")
    
    async def get_stock_data(self, symbol: str, period: str = "1d", interval: str = "1m") -> Optional[pd.DataFrame]:
        """Birden fazla kaynaktan veri toplar"""
        results = []
        
        for source_name in self.active_sources:
            try:
                source = self.sources[source_name]
                data = await source.get_stock_data(symbol, period, interval)
                if data is not None and not data.empty:
                    results.append(data)
                    logger.info(f"{source_name}: {symbol} verisi alındı")
            except Exception as e:
                logger.error(f"{source_name} hatası: {e}")
        
        if results:
            # Verileri birleştir ve en güncel olanı seç
            return self._merge_data_sources(results)
        
        return None
    
    def _merge_data_sources(self, data_list: List[pd.DataFrame]) -> pd.DataFrame:
        """Farklı kaynaklardan gelen verileri birleştirir"""
        if not data_list:
            return pd.DataFrame()
        
        # En güncel veriyi seç (son timestamp'e göre)
        latest_data = max(data_list, key=lambda x: x.index.max() if not x.empty else pd.Timestamp.min)
        
        return latest_data
    
    async def get_realtime_data(self, symbols: List[str]) -> Dict[str, pd.DataFrame]:
        """Gerçek zamanlı veri toplar"""
        results = {}
        
        for symbol in symbols:
            data = await self.get_stock_data(symbol, period="1d", interval="1m")
            if data is not None:
                results[symbol] = data
        
        return results
    
    async def get_historical_data(self, symbol: str, start_date: str, end_date: str, interval: str = "1d") -> Optional[pd.DataFrame]:
        """Geçmiş veri toplar"""
        return await self.get_stock_data(symbol, period=f"{start_date} to {end_date}", interval=interval)


class YahooFinanceSource:
    """Yahoo Finance veri kaynağı"""
    
    async def get_stock_data(self, symbol: str, period: str = "1d", interval: str = "1m") -> Optional[pd.DataFrame]:
        """Yahoo Finance'den veri alır"""
        try:
            # BIST hisseleri için .IS uzantısı
            if not symbol.endswith('.IS'):
                symbol = f"{symbol}.IS"
            
            ticker = yf.Ticker(symbol)
            data = ticker.history(period=period, interval=interval)
            
            if data.empty:
                return None
            
            # Sütun isimlerini standardize et
            data.columns = [col.lower() for col in data.columns]
            data.index.name = 'timestamp'
            data = data.reset_index()
            
            return data
            
        except Exception as e:
            logger.error(f"Yahoo Finance hatası: {e}")
            return None


class AlphaVantageSource:
    """Alpha Vantage API veri kaynağı"""
    
    def __init__(self):
        self.api_key = config.api.alpha_vantage_key
        self.base_url = "https://www.alphavantage.co/query"
    
    async def get_stock_data(self, symbol: str, period: str = "1d", interval: str = "1m") -> Optional[pd.DataFrame]:
        """Alpha Vantage'den veri alır"""
        if not self.api_key:
            logger.warning("Alpha Vantage API anahtarı bulunamadı")
            return None
        
        try:
            # BIST hisseleri için .IS uzantısı
            if not symbol.endswith('.IS'):
                symbol = f"{symbol}.IS"
            
            params = {
                'function': 'TIME_SERIES_INTRADAY',
                'symbol': symbol,
                'interval': interval,
                'apikey': self.api_key,
                'outputsize': 'compact'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(self.base_url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        if 'Time Series (1min)' in data:
                            df = pd.DataFrame.from_dict(data['Time Series (1min)'], orient='index')
                            df.index = pd.to_datetime(df.index)
                            
                            # Sütun isimlerini standardize et
                            df.columns = ['open', 'high', 'low', 'close', 'volume']
                            df = df.astype(float)
                            
                            return df
            
            return None
            
        except Exception as e:
            logger.error(f"Alpha Vantage hatası: {e}")
            return None


class FinnhubSource:
    """Finnhub API veri kaynağı"""
    
    def __init__(self):
        self.api_key = config.api.finnhub_key
        self.base_url = "https://finnhub.io/api/v1"
    
    async def get_stock_data(self, symbol: str, period: str = "1d", interval: str = "1m") -> Optional[pd.DataFrame]:
        """Finnhub'den veri alır"""
        if not self.api_key:
            logger.warning("Finnhub API anahtarı bulunamadı")
            return None
        
        try:
            # BIST hisseleri için .IS uzantısı
            if not symbol.endswith('.IS'):
                symbol = f"{symbol}.IS"
            
            # Son 24 saatlik veri
            end_time = int(time.time())
            start_time = end_time - (24 * 60 * 60)  # 24 saat
            
            url = f"{self.base_url}/stock/candle"
            params = {
                'symbol': symbol,
                'resolution': interval,
                'from': start_time,
                'to': end_time,
                'token': self.api_key
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        if data['s'] == 'ok':
                            df = pd.DataFrame({
                                'timestamp': pd.to_datetime(data['t'], unit='s'),
                                'open': data['o'],
                                'high': data['h'],
                                'low': data['l'],
                                'close': data['c'],
                                'volume': data['v']
                            })
                            df.set_index('timestamp', inplace=True)
                            
                            return df
            
            return None
            
        except Exception as e:
            logger.error(f"Finnhub hatası: {e}")
            return None


class LocalCSVSource:
    """Yerel CSV dosyalarından veri kaynağı"""
    
    def __init__(self):
        self.data_dir = Path("data/historical")
        self.data_dir.mkdir(parents=True, exist_ok=True)
    
    async def get_stock_data(self, symbol: str, period: str = "1d", interval: str = "1m") -> Optional[pd.DataFrame]:
        """CSV dosyasından veri okur"""
        try:
            # CSV dosya yolu
            csv_file = self.data_dir / f"{symbol}.csv"
            
            if csv_file.exists():
                df = pd.read_csv(csv_file)
                df['timestamp'] = pd.to_datetime(df['timestamp'])
                df.set_index('timestamp', inplace=True)
                
                # Son 24 saatlik veriyi filtrele
                if period == "1d":
                    end_time = datetime.now()
                    start_time = end_time - timedelta(days=1)
                    df = df[(df.index >= start_time) & (df.index <= end_time)]
                
                return df
            
            return None
            
        except Exception as e:
            logger.error(f"CSV okuma hatası: {e}")
            return None
    
    def save_data(self, symbol: str, data: pd.DataFrame):
        """Veriyi CSV dosyasına kaydeder"""
        try:
            csv_file = self.data_dir / f"{symbol}.csv"
            data.to_csv(csv_file)
            logger.info(f"{symbol} verisi CSV'ye kaydedildi")
        except Exception as e:
            logger.error(f"CSV kaydetme hatası: {e}")


class SQLiteSource:
    """SQLite veritabanı veri kaynağı"""
    
    def __init__(self):
        self.db_path = "data/market_data.db"
        self._create_tables()
    
    def _create_tables(self):
        """Veritabanı tablolarını oluşturur"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS stock_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    symbol TEXT NOT NULL,
                    timestamp DATETIME NOT NULL,
                    open REAL,
                    high REAL,
                    low REAL,
                    close REAL,
                    volume INTEGER,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(symbol, timestamp)
                )
            ''')
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            logger.error(f"SQLite tablo oluşturma hatası: {e}")
    
    async def get_stock_data(self, symbol: str, period: str = "1d", interval: str = "1m") -> Optional[pd.DataFrame]:
        """SQLite'dan veri okur"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            # Son 24 saatlik veri
            if period == "1d":
                query = '''
                    SELECT timestamp, open, high, low, close, volume
                    FROM stock_data
                    WHERE symbol = ? AND timestamp >= datetime('now', '-1 day')
                    ORDER BY timestamp DESC
                '''
            else:
                query = '''
                    SELECT timestamp, open, high, low, close, volume
                    FROM stock_data
                    WHERE symbol = ?
                    ORDER BY timestamp DESC
                    LIMIT 1000
                '''
            
            df = pd.read_sql_query(query, conn, params=(symbol,))
            conn.close()
            
            if not df.empty:
                df['timestamp'] = pd.to_datetime(df['timestamp'])
                df.set_index('timestamp', inplace=True)
                return df
            
            return None
            
        except Exception as e:
            logger.error(f"SQLite okuma hatası: {e}")
            return None
    
    def save_data(self, symbol: str, data: pd.DataFrame):
        """Veriyi SQLite'a kaydeder"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            # Veriyi hazırla
            data_to_save = data.reset_index()
            data_to_save['symbol'] = symbol
            
            # Veritabanına kaydet
            data_to_save.to_sql('stock_data', conn, if_exists='append', index=False)
            conn.close()
            
            logger.info(f"{symbol} verisi SQLite'a kaydedildi")
            
        except Exception as e:
            logger.error(f"SQLite kaydetme hatası: {e}")


class RedisSource:
    """Redis önbellek veri kaynağı"""
    
    def __init__(self):
        self.redis_client = redis.Redis(
            host=config.database.redis_host,
            port=config.database.redis_port,
            db=0,
            decode_responses=True
        )
    
    async def get_stock_data(self, symbol: str, period: str = "1d", interval: str = "1m") -> Optional[pd.DataFrame]:
        """Redis'den veri okur"""
        try:
            # Redis key
            key = f"stock_data:{symbol}:{interval}"
            
            # Veriyi al
            data = self.redis_client.get(key)
            
            if data:
                # JSON'dan DataFrame'e çevir
                df = pd.read_json(data)
                df['timestamp'] = pd.to_datetime(df['timestamp'])
                df.set_index('timestamp', inplace=True)
                
                return df
            
            return None
            
        except Exception as e:
            logger.error(f"Redis okuma hatası: {e}")
            return None
    
    def save_data(self, symbol: str, data: pd.DataFrame, expire_seconds: int = 3600):
        """Veriyi Redis'e kaydeder"""
        try:
            # Redis key
            key = f"stock_data:{symbol}:1m"
            
            # DataFrame'i JSON'a çevir
            data_json = data.reset_index().to_json()
            
            # Redis'e kaydet
            self.redis_client.setex(key, expire_seconds, data_json)
            
            logger.info(f"{symbol} verisi Redis'e kaydedildi")
            
        except Exception as e:
            logger.error(f"Redis kaydetme hatası: {e}")


class DataQualityChecker:
    """Veri kalitesi kontrolcüsü"""
    
    @staticmethod
    def check_data_quality(df: pd.DataFrame) -> Dict[str, any]:
        """Veri kalitesini kontrol eder"""
        if df.empty:
            return {"quality": "poor", "issues": ["Boş veri"]}
        
        issues = []
        
        # Eksik veri kontrolü
        missing_data = df.isnull().sum().sum()
        if missing_data > 0:
            issues.append(f"{missing_data} eksik veri")
        
        # Sıfır değer kontrolü
        zero_values = (df == 0).sum().sum()
        if zero_values > len(df) * 0.1:  # %10'dan fazla sıfır
            issues.append(f"Çok fazla sıfır değer")
        
        # Tarih aralığı kontrolü
        if len(df) > 0:
            time_span = df.index.max() - df.index.min()
            if time_span < timedelta(hours=1):
                issues.append("Çok kısa zaman aralığı")
        
        # Fiyat tutarlılığı kontrolü
        if 'high' in df.columns and 'low' in df.columns:
            invalid_prices = (df['high'] < df['low']).sum()
            if invalid_prices > 0:
                issues.append(f"{invalid_prices} geçersiz fiyat")
        
        quality = "excellent" if not issues else "poor" if len(issues) > 2 else "good"
        
        return {
            "quality": quality,
            "issues": issues,
            "data_points": len(df),
            "time_span": str(df.index.max() - df.index.min()) if len(df) > 0 else "N/A"
        }


# Test fonksiyonu
if __name__ == "__main__":
    # Test
    collector = MultiSourceDataCollector()
    
    # Kaynakları test et
    test_symbols = ["AKBNK", "GARAN", "ASELS"]
    
    for symbol in test_symbols:
        print(f"\n{symbol} test ediliyor...")
        
        # Her kaynaktan veri al
        for source_name in collector.sources:
            try:
                source = collector.sources[source_name]
                data = asyncio.run(source.get_stock_data(symbol))
                
                if data is not None and not data.empty:
                    print(f"✅ {source_name}: {len(data)} satır veri")
                else:
                    print(f"❌ {source_name}: Veri yok")
                    
            except Exception as e:
                print(f"❌ {source_name}: Hata - {e}")
    
    print("\nTest tamamlandı!") 