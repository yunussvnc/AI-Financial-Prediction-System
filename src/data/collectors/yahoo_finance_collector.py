"""
Yahoo Finance API'sinden veri toplama modülü
"""
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
from typing import Optional, Dict, List
import time
from loguru import logger

from config.settings import config


class YahooFinanceCollector:
    """Yahoo Finance API'sinden veri toplama sınıfı"""
    
    def __init__(self):
        self.session = None
        self._setup_session()
    
    def _setup_session(self):
        """Yahoo Finance session'ını kurar"""
        try:
            # Yahoo Finance otomatik session yönetimi yapar
            logger.info("Yahoo Finance session kuruldu")
        except Exception as e:
            logger.error(f"Yahoo Finance session kurulum hatası: {e}")
    
    def get_stock_data(self, symbol: str, period: str = "1d", interval: str = "1m") -> Optional[pd.DataFrame]:
        """
        Belirtilen hisse senedi için veri toplar
        
        Args:
            symbol: Hisse senedi sembolü (örn: AKBNK.IS)
            period: Veri periyodu (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
            interval: Veri aralığı (1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo)
        
        Returns:
            DataFrame: OHLCV verisi
        """
        try:
            # BIST hisseleri için .IS uzantısı ekle
            if not symbol.endswith('.IS'):
                symbol = f"{symbol}.IS"
            
            logger.info(f"{symbol} için veri toplanıyor...")
            
            # Yahoo Finance'den veri al
            ticker = yf.Ticker(symbol)
            data = ticker.history(period=period, interval=interval)
            
            if data.empty:
                logger.warning(f"{symbol} için veri bulunamadı")
                return None
            
            # Sütun isimlerini standardize et
            data.columns = [col.lower() for col in data.columns]
            
            # Timestamp'i index olarak ayarla
            data.index.name = 'timestamp'
            data = data.reset_index()
            
            logger.info(f"{symbol} için {len(data)} satır veri toplandı")
            return data
            
        except Exception as e:
            logger.error(f"{symbol} veri toplama hatası: {e}")
            return None
    
    def get_realtime_data(self, symbols: List[str]) -> Dict[str, pd.DataFrame]:
        """
        Birden fazla hisse senedi için gerçek zamanlı veri toplar
        
        Args:
            symbols: Hisse senedi sembolleri listesi
        
        Returns:
            Dict: Sembol bazlı DataFrame'ler
        """
        results = {}
        
        for symbol in symbols:
            try:
                data = self.get_stock_data(symbol, period="1d", interval="1m")
                if data is not None:
                    results[symbol] = data
                
                # API limit aşımını önlemek için bekle
                time.sleep(0.1)
                
            except Exception as e:
                logger.error(f"{symbol} gerçek zamanlı veri toplama hatası: {e}")
        
        return results
    
    def get_historical_data(self, symbol: str, start_date: str, end_date: str, interval: str = "1d") -> Optional[pd.DataFrame]:
        """
        Geçmiş veri toplar
        
        Args:
            symbol: Hisse senedi sembolü
            start_date: Başlangıç tarihi (YYYY-MM-DD)
            end_date: Bitiş tarihi (YYYY-MM-DD)
            interval: Veri aralığı
        
        Returns:
            DataFrame: Geçmiş OHLCV verisi
        """
        try:
            if not symbol.endswith('.IS'):
                symbol = f"{symbol}.IS"
            
            logger.info(f"{symbol} geçmiş veri toplanıyor ({start_date} - {end_date})")
            
            ticker = yf.Ticker(symbol)
            data = ticker.history(start=start_date, end=end_date, interval=interval)
            
            if data.empty:
                logger.warning(f"{symbol} için geçmiş veri bulunamadı")
                return None
            
            # Sütun isimlerini standardize et
            data.columns = [col.lower() for col in data.columns]
            data.index.name = 'timestamp'
            data = data.reset_index()
            
            logger.info(f"{symbol} için {len(data)} satır geçmiş veri toplandı")
            return data
            
        except Exception as e:
            logger.error(f"{symbol} geçmiş veri toplama hatası: {e}")
            return None
    
    def get_market_info(self, symbol: str) -> Optional[Dict]:
        """
        Hisse senedi hakkında genel bilgi toplar
        
        Args:
            symbol: Hisse senedi sembolü
        
        Returns:
            Dict: Hisse senedi bilgileri
        """
        try:
            if not symbol.endswith('.IS'):
                symbol = f"{symbol}.IS"
            
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            return {
                'symbol': symbol,
                'name': info.get('longName', ''),
                'sector': info.get('sector', ''),
                'industry': info.get('industry', ''),
                'market_cap': info.get('marketCap', 0),
                'pe_ratio': info.get('trailingPE', 0),
                'dividend_yield': info.get('dividendYield', 0),
                'beta': info.get('beta', 0)
            }
            
        except Exception as e:
            logger.error(f"{symbol} market info toplama hatası: {e}")
            return None
    
    def get_all_symbols_data(self, symbols: List[str], interval: str = "1m") -> Dict[str, pd.DataFrame]:
        """
        Tüm semboller için veri toplar
        
        Args:
            symbols: Hisse senedi sembolleri listesi
            interval: Veri aralığı
        
        Returns:
            Dict: Tüm semboller için DataFrame'ler
        """
        results = {}
        
        for symbol in symbols:
            try:
                data = self.get_stock_data(symbol, period="1d", interval=interval)
                if data is not None:
                    results[symbol] = data
                
                # API limit aşımını önlemek için bekle
                time.sleep(0.2)
                
            except Exception as e:
                logger.error(f"{symbol} veri toplama hatası: {e}")
        
        logger.info(f"Toplam {len(results)} sembol için veri toplandı")
        return results


# Test fonksiyonu
if __name__ == "__main__":
    collector = YahooFinanceCollector()
    
    # Test veri toplama
    test_symbols = ["AKBNK", "GARAN", "ASELS"]
    
    for symbol in test_symbols:
        data = collector.get_stock_data(symbol)
        if data is not None:
            print(f"{symbol}: {len(data)} satır veri")
            print(data.head())
        else:
            print(f"{symbol}: Veri toplanamadı") 