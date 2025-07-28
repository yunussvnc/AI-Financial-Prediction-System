"""
🚀 Gelişmiş WebSocket Veri Toplama Modülü
Real-time finansal veri akışı için WebSocket bağlantıları
"""

import asyncio
import websocket
import json
import pandas as pd
from datetime import datetime
import threading
import time
from typing import Dict, List, Callable
import logging

class AdvancedDataCollector:
    """Gelişmiş veri toplama sistemi"""
    
    def __init__(self):
        self.connections = {}
        self.data_callbacks = {}
        self.running = False
        self.logger = self._setup_logger()
        
    def _setup_logger(self):
        """Logger kurulumu"""
        logger = logging.getLogger('DataCollector')
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            
        return logger
    
    def add_binance_websocket(self, symbols: List[str], callback: Callable):
        """Binance WebSocket bağlantısı ekle"""
        try:
            # Binance WebSocket stream URL'i
            streams = []
            for symbol in symbols:
                streams.append(f"{symbol.lower()}@ticker")
                streams.append(f"{symbol.lower()}@kline_1m")
            
            stream_names = "/".join(streams)
            ws_url = f"wss://stream.binance.com:9443/ws/{stream_names}"
            
            def on_message(ws, message):
                try:
                    data = json.loads(message)
                    if callback:
                        callback(data)
                except Exception as e:
                    self.logger.error(f"WebSocket mesaj hatası: {e}")
            
            def on_error(ws, error):
                self.logger.error(f"WebSocket hatası: {error}")
            
            def on_close(ws, close_status_code, close_msg):
                self.logger.info("WebSocket bağlantısı kapandı")
            
            def on_open(ws):
                self.logger.info(f"Binance WebSocket bağlantısı açıldı: {len(symbols)} sembol")
            
            # WebSocket bağlantısını başlat
            def run_websocket():
                ws = websocket.WebSocketApp(
                    ws_url,
                    on_message=on_message,
                    on_error=on_error,
                    on_close=on_close,
                    on_open=on_open
                )
                ws.run_forever()
            
            # Thread'de çalıştır
            thread = threading.Thread(target=run_websocket, daemon=True)
            thread.start()
            
            self.connections['binance'] = thread
            self.logger.info(f"Binance WebSocket başlatıldı: {symbols}")
            
        except Exception as e:
            self.logger.error(f"Binance WebSocket kurulum hatası: {e}")
    
    def add_custom_api_collector(self, name: str, url: str, interval: int, callback: Callable):
        """Özel API veri toplama ekle"""
        try:
            import requests
            
            def collect_data():
                while self.running:
                    try:
                        response = requests.get(url, timeout=10)
                        if response.status_code == 200:
                            data = response.json()
                            if callback:
                                callback(name, data)
                        time.sleep(interval)
                    except Exception as e:
                        self.logger.error(f"{name} API hatası: {e}")
                        time.sleep(interval)
            
            thread = threading.Thread(target=collect_data, daemon=True)
            thread.start()
            
            self.connections[name] = thread
            self.logger.info(f"Özel API toplama başlatıldı: {name}")
            
        except Exception as e:
            self.logger.error(f"Özel API kurulum hatası: {e}")
    
    def start_real_time_collection(self):
        """Real-time veri toplama başlat"""
        self.running = True
        self.logger.info("🚀 Real-time veri toplama başlatıldı")
    
    def stop_real_time_collection(self):
        """Real-time veri toplama durdur"""
        self.running = False
        self.logger.info("⏸️ Real-time veri toplama durduruldu")

class TechnicalAnalysisEngine:
    """Gelişmiş teknik analiz motoru"""
    
    @staticmethod
    def advanced_rsi(data: pd.Series, period: int = 14, smoothing: int = 3):
        """Gelişmiş RSI hesaplama (smoothed)"""
        delta = data.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        # Smoothing uygula
        rsi_smoothed = rsi.rolling(window=smoothing).mean()
        
        return rsi_smoothed
    
    @staticmethod
    def ichimoku_cloud(high: pd.Series, low: pd.Series, close: pd.Series):
        """Ichimoku Cloud hesaplama"""
        # Conversion Line (Tenkan-sen): (9-period high + 9-period low)/2
        conversion_line = (high.rolling(9).max() + low.rolling(9).min()) / 2
        
        # Base Line (Kijun-sen): (26-period high + 26-period low)/2
        base_line = (high.rolling(26).max() + low.rolling(26).min()) / 2
        
        # Leading Span A (Senkou Span A): (Conversion Line + Base Line)/2
        leading_span_a = ((conversion_line + base_line) / 2).shift(26)
        
        # Leading Span B (Senkou Span B): (52-period high + 52-period low)/2
        leading_span_b = ((high.rolling(52).max() + low.rolling(52).min()) / 2).shift(26)
        
        # Lagging Span (Chikou Span): Close shifted back 26 periods
        lagging_span = close.shift(-26)
        
        return {
            'conversion_line': conversion_line,
            'base_line': base_line,
            'leading_span_a': leading_span_a,
            'leading_span_b': leading_span_b,
            'lagging_span': lagging_span
        }
    
    @staticmethod
    def fibonacci_retracement(high: float, low: float):
        """Fibonacci retracement seviyeleri"""
        diff = high - low
        
        levels = {
            '0%': high,
            '23.6%': high - 0.236 * diff,
            '38.2%': high - 0.382 * diff,
            '50%': high - 0.5 * diff,
            '61.8%': high - 0.618 * diff,
            '100%': low
        }
        
        return levels
    
    @staticmethod
    def volume_profile(price: pd.Series, volume: pd.Series, bins: int = 20):
        """Volume Profile analizi"""
        price_min, price_max = price.min(), price.max()
        price_bins = pd.cut(price, bins=bins, labels=False)
        
        volume_profile = {}
        for i in range(bins):
            mask = price_bins == i
            if mask.any():
                bin_volume = volume[mask].sum()
                bin_price_range = (
                    price_min + i * (price_max - price_min) / bins,
                    price_min + (i + 1) * (price_max - price_min) / bins
                )
                volume_profile[bin_price_range] = bin_volume
        
        return volume_profile

class AutomationEngine:
    """Otomasyon motoru"""
    
    def __init__(self):
        self.scheduled_tasks = {}
        self.running = False
        self.logger = self._setup_logger()
        
    def _setup_logger(self):
        """Logger kurulumu"""
        logger = logging.getLogger('AutomationEngine')
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            
        return logger
    
    def schedule_daily_analysis(self, hour: int, minute: int, callback: Callable):
        """Günlük analiz zamanla"""
        import schedule
        
        schedule.every().day.at(f"{hour:02d}:{minute:02d}").do(callback)
        self.logger.info(f"Günlük analiz zamanlandı: {hour:02d}:{minute:02d}")
    
    def schedule_interval_analysis(self, minutes: int, callback: Callable):
        """Belirli aralıklarla analiz"""
        import schedule
        
        schedule.every(minutes).minutes.do(callback)
        self.logger.info(f"Aralıklı analiz zamanlandı: {minutes} dakika")
    
    def start_scheduler(self):
        """Zamanlanmış görevleri başlat"""
        import schedule
        
        self.running = True
        
        def run_scheduler():
            while self.running:
                schedule.run_pending()
                time.sleep(1)
        
        thread = threading.Thread(target=run_scheduler, daemon=True)
        thread.start()
        
        self.logger.info("⏰ Zamanlanmış görevler başlatıldı")
    
    def stop_scheduler(self):
        """Zamanlanmış görevleri durdur"""
        self.running = False
        self.logger.info("⏸️ Zamanlanmış görevler durduruldu")

class NotificationSystem:
    """Bildirim sistemi"""
    
    def __init__(self, telegram_bot_token: str = None, telegram_chat_id: str = None):
        self.telegram_bot_token = telegram_bot_token
        self.telegram_chat_id = telegram_chat_id
        self.logger = self._setup_logger()
        
    def _setup_logger(self):
        """Logger kurulumu"""
        logger = logging.getLogger('NotificationSystem')
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            
        return logger
    
    def send_telegram_message(self, message: str):
        """Telegram mesajı gönder"""
        if not self.telegram_bot_token or not self.telegram_chat_id:
            self.logger.warning("Telegram bot token veya chat ID tanımlanmamış")
            return False
        
        try:
            import requests
            
            url = f"https://api.telegram.org/bot{self.telegram_bot_token}/sendMessage"
            payload = {
                'chat_id': self.telegram_chat_id,
                'text': message,
                'parse_mode': 'HTML'
            }
            
            response = requests.post(url, json=payload, timeout=10)
            
            if response.status_code == 200:
                self.logger.info("✅ Telegram mesajı gönderildi")
                return True
            else:
                self.logger.error(f"❌ Telegram mesaj hatası: {response.status_code}")
                return False
                
        except Exception as e:
            self.logger.error(f"❌ Telegram gönderim hatası: {e}")
            return False
    
    def send_email_notification(self, to_email: str, subject: str, message: str,
                              smtp_server: str = "smtp.gmail.com", smtp_port: int = 587,
                              from_email: str = None, from_password: str = None):
        """E-mail bildirimi gönder"""
        if not from_email or not from_password:
            self.logger.warning("E-mail kimlik bilgileri tanımlanmamış")
            return False
        
        try:
            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart
            
            msg = MIMEMultipart()
            msg['From'] = from_email
            msg['To'] = to_email
            msg['Subject'] = subject
            
            msg.attach(MIMEText(message, 'plain', 'utf-8'))
            
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls()
            server.login(from_email, from_password)
            
            text = msg.as_string()
            server.sendmail(from_email, to_email, text)
            server.quit()
            
            self.logger.info("✅ E-mail bildirimi gönderildi")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ E-mail gönderim hatası: {e}")
            return False

# Test fonksiyonu
if __name__ == "__main__":
    print("🚀 Gelişmiş Teknolojiler Modülü Test Ediliyor...")
    
    # Veri toplayıcı test
    collector = AdvancedDataCollector()
    print("✅ Veri toplayıcı başlatıldı")
    
    # Teknik analiz test
    engine = TechnicalAnalysisEngine()
    print("✅ Teknik analiz motoru hazır")
    
    # Otomasyon test
    automation = AutomationEngine()
    print("✅ Otomasyon motoru hazır")
    
    # Bildirim sistemi test
    notification = NotificationSystem()
    print("✅ Bildirim sistemi hazır")
    
    print("\n🎉 Tüm gelişmiş teknolojiler başarıyla yüklendi!")
