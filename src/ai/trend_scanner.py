"""
Anlık Trend Momentum Tarayıcısı
Yükselme trendlerine giren varlıkları anında tespit eder
"""

import yfinance as yf
import pandas as pd
import numpy as np
import requests
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import concurrent.futures
import time
from dataclasses import dataclass

# Gemini AI API
import google.generativeai as genai

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class TrendAlert:
    """Trend uyarısı"""
    symbol: str
    type: str  # 'stock' veya 'crypto'
    current_price: float
    change_percent: float
    volume_spike: float
    momentum_score: float
    ai_confidence: float
    trend_type: str  # 'BREAKOUT', 'MOMENTUM', 'VOLUME_SPIKE'
    analysis: str
    timestamp: datetime
    urgency: str  # 'LOW', 'MEDIUM', 'HIGH', 'CRITICAL'

class TrendMomentumScanner:
    """Anlık trend momentum tarayıcısı"""
    
    def __init__(self):
        """Tarayıcı başlangıcı"""
        # Gemini AI
        try:
            genai.configure(api_key="YOUR_GEMINI_API_KEY")
            self.ai_model = genai.GenerativeModel('gemini-pro')
        except:
            self.ai_model = None
            logger.warning("⚠️ Gemini AI başlatılamadı")
        
        # Taranacak semboller (anlık takip için)
        self.watchlist_stocks = [
            # En aktif hisseler
            'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META', 'NVDA',
            'NFLX', 'AMD', 'INTC', 'JPM', 'BAC', 'V', 'MA', 'PYPL',
            'DIS', 'KO', 'PEP', 'WMT', 'HD', 'NKE', 'SBUX', 'MCD',
            'SPY', 'QQQ', 'IWM', 'GLD', 'SLV', 'XOM', 'CVX'
        ]
        
        self.watchlist_crypto = [
            'BTCUSDT', 'ETHUSDT', 'ADAUSDT', 'DOTUSDT', 'LINKUSDT',
            'LTCUSDT', 'BCHUSDT', 'BNBUSDT', 'XRPUSDT', 'SOLUSDT',
            'AVAXUSDT', 'MATICUSDT', 'ALGOUSDT', 'VETUSDT', 'FTMUSDT',
            'ATOMUSDT', 'NEARUSDT', 'SANDUSDT', 'MANAUSDT', 'CHZUSDT'
        ]
        
        # Trend tespit kriterleri
        self.momentum_threshold = 3.0  # %3 momentum
        self.volume_spike_threshold = 2.0  # 2x volume artışı
        self.breakout_threshold = 2.0  # %2 breakout
        
        # Binance API
        self.binance_base_url = "https://api.binance.com/api/v3"
        
        logger.info("📈 Trend Momentum Tarayıcısı başlatıldı")
    
    def scan_breaking_trends(self) -> Dict[str, Any]:
        """Anlık trend kırılımlarını tara"""
        logger.info("🔍 Anlık trend taraması başlatılıyor...")
        
        results = {
            'scan_time': datetime.now().isoformat(),
            'trending': [],
            'urgent_alerts': [],
            'volume_spikes': [],
            'breakouts': [],
            'momentum_plays': [],
            'stats': {}
        }
        
        all_alerts = []
        
        # Paralel tarama
        with concurrent.futures.ThreadPoolExecutor(max_workers=20) as executor:
            # Hisse taraması
            stock_futures = {
                executor.submit(self._scan_stock_momentum, symbol): symbol 
                for symbol in self.watchlist_stocks
            }
            
            # Kripto taraması
            crypto_futures = {
                executor.submit(self._scan_crypto_momentum, symbol): symbol 
                for symbol in self.watchlist_crypto
            }
            
            # Hisse sonuçları
            for future in concurrent.futures.as_completed(stock_futures):
                symbol = stock_futures[future]
                try:
                    alerts = future.result(timeout=15)
                    if alerts:
                        all_alerts.extend(alerts)
                except Exception as e:
                    logger.error(f"❌ {symbol} hisse tarama hatası: {e}")
            
            # Kripto sonuçları
            for future in concurrent.futures.as_completed(crypto_futures):
                symbol = crypto_futures[future]
                try:
                    alerts = future.result(timeout=15)
                    if alerts:
                        all_alerts.extend(alerts)
                except Exception as e:
                    logger.error(f"❌ {symbol} kripto tarama hatası: {e}")
        
        # Sonuçları kategorize et
        for alert in all_alerts:
            results['trending'].append(alert.__dict__)
            
            if alert.urgency in ['HIGH', 'CRITICAL']:
                results['urgent_alerts'].append(alert.__dict__)
            
            if alert.trend_type == 'VOLUME_SPIKE':
                results['volume_spikes'].append(alert.__dict__)
            elif alert.trend_type == 'BREAKOUT':
                results['breakouts'].append(alert.__dict__)
            elif alert.trend_type == 'MOMENTUM':
                results['momentum_plays'].append(alert.__dict__)
        
        # İstatistikler
        results['stats'] = {
            'total_scanned': len(self.watchlist_stocks) + len(self.watchlist_crypto),
            'trending_count': len(results['trending']),
            'urgent_count': len(results['urgent_alerts']),
            'high_momentum_count': len([a for a in all_alerts if a.momentum_score > 8]),
            'avg_momentum': np.mean([a.momentum_score for a in all_alerts]) if all_alerts else 0
        }
        
        # Sonuçları momentum skoruna göre sırala
        results['trending'] = sorted(results['trending'], 
                                   key=lambda x: x['momentum_score'], reverse=True)
        results['urgent_alerts'] = sorted(results['urgent_alerts'], 
                                        key=lambda x: x['ai_confidence'], reverse=True)
        
        logger.info(f"✅ Trend taraması tamamlandı: {len(results['trending'])} trend, "
                   f"{len(results['urgent_alerts'])} acil uyarı")
        
        return results
    
    def _scan_stock_momentum(self, symbol: str) -> List[TrendAlert]:
        """Hisse momentum taraması"""
        try:
            ticker = yf.Ticker(symbol)
            
            # Son 2 günlük 5 dakikalık veri
            hist = ticker.history(period="2d", interval="5m")
            
            if len(hist) < 20:
                return []
            
            alerts = []
            current_price = hist['Close'].iloc[-1]
            
            # Momentum analizi
            momentum_data = self._calculate_momentum_signals(hist)
            
            # Trend kırılım kontrolü
            if self._is_breaking_trend(momentum_data):
                alert = self._create_trend_alert(
                    symbol, 'stock', current_price, momentum_data
                )
                if alert:
                    alerts.append(alert)
            
            return alerts
            
        except Exception as e:
            logger.error(f"❌ {symbol} hisse momentum tarama hatası: {e}")
            return []
    
    def _scan_crypto_momentum(self, symbol: str) -> List[TrendAlert]:
        """Kripto momentum taraması"""
        try:
            # Binance 5 dakikalık veri
            url = f"{self.binance_base_url}/klines"
            params = {
                'symbol': symbol,
                'interval': '5m',
                'limit': 288  # 24 saat veri
            }
            
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            if not data or len(data) < 20:
                return []
            
            # DataFrame oluştur
            df = pd.DataFrame(data, columns=[
                'timestamp', 'open', 'high', 'low', 'close', 'volume',
                'close_time', 'quote_asset_volume', 'number_of_trades',
                'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'
            ])
            
            df['close'] = pd.to_numeric(df['close'])
            df['volume'] = pd.to_numeric(df['volume'])
            df['high'] = pd.to_numeric(df['high'])
            df['low'] = pd.to_numeric(df['low'])
            
            alerts = []
            current_price = df['close'].iloc[-1]
            
            # Momentum analizi
            momentum_data = self._calculate_crypto_momentum_signals(df)
            
            # Trend kırılım kontrolü
            if self._is_breaking_trend(momentum_data):
                alert = self._create_trend_alert(
                    symbol, 'crypto', current_price, momentum_data
                )
                if alert:
                    alerts.append(alert)
            
            return alerts
            
        except Exception as e:
            logger.error(f"❌ {symbol} kripto momentum tarama hatası: {e}")
            return []
    
    def _calculate_momentum_signals(self, hist: pd.DataFrame) -> Dict[str, Any]:
        """Momentum sinyalleri hesapla (hisseler)"""
        try:
            signals = {}
            
            # Fiyat değişimi
            current_price = hist['Close'].iloc[-1]
            price_1h_ago = hist['Close'].iloc[-12] if len(hist) >= 12 else hist['Close'].iloc[0]
            price_4h_ago = hist['Close'].iloc[-48] if len(hist) >= 48 else hist['Close'].iloc[0]
            
            change_1h = ((current_price / price_1h_ago) - 1) * 100
            change_4h = ((current_price / price_4h_ago) - 1) * 100
            
            signals['change_1h'] = change_1h
            signals['change_4h'] = change_4h
            signals['change_percent'] = change_1h
            
            # Volume spike
            current_volume = hist['Volume'].iloc[-1]
            avg_volume = hist['Volume'].iloc[-20:].mean()
            volume_ratio = current_volume / avg_volume if avg_volume > 0 else 1
            
            signals['volume_spike'] = volume_ratio
            signals['current_volume'] = current_volume
            
            # RSI momentum
            delta = hist['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))
            
            signals['rsi'] = rsi.iloc[-1]
            signals['rsi_momentum'] = rsi.iloc[-1] - rsi.iloc[-5] if len(rsi) >= 5 else 0
            
            # Breakout detection
            high_20 = hist['High'].rolling(20).max()
            signals['breakout'] = current_price > high_20.iloc[-2] * 1.01  # %1 breakout
            
            # Momentum score (0-10)
            momentum_score = 0
            
            # Fiyat momentum
            if change_1h > 3:
                momentum_score += 3
            elif change_1h > 1:
                momentum_score += 1.5
            
            # Volume momentum
            if volume_ratio > 3:
                momentum_score += 2.5
            elif volume_ratio > 2:
                momentum_score += 1.5
            
            # RSI momentum
            if 30 < signals['rsi'] < 70 and signals['rsi_momentum'] > 5:
                momentum_score += 2
            
            # Breakout bonus
            if signals['breakout']:
                momentum_score += 2
            
            signals['momentum_score'] = min(10, momentum_score)
            
            return signals
            
        except Exception as e:
            logger.error(f"❌ Momentum sinyal hesaplama hatası: {e}")
            return {}
    
    def _calculate_crypto_momentum_signals(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Momentum sinyalleri hesapla (kripto)"""
        try:
            signals = {}
            
            # Fiyat değişimi
            current_price = df['close'].iloc[-1]
            price_1h_ago = df['close'].iloc[-12] if len(df) >= 12 else df['close'].iloc[0]
            price_4h_ago = df['close'].iloc[-48] if len(df) >= 48 else df['close'].iloc[0]
            
            change_1h = ((current_price / price_1h_ago) - 1) * 100
            change_4h = ((current_price / price_4h_ago) - 1) * 100
            
            signals['change_1h'] = change_1h
            signals['change_4h'] = change_4h
            signals['change_percent'] = change_1h
            
            # Volume spike
            current_volume = df['volume'].iloc[-1]
            avg_volume = df['volume'].iloc[-20:].mean()
            volume_ratio = current_volume / avg_volume if avg_volume > 0 else 1
            
            signals['volume_spike'] = volume_ratio
            signals['current_volume'] = current_volume
            
            # RSI momentum
            delta = df['close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))
            
            signals['rsi'] = rsi.iloc[-1]
            signals['rsi_momentum'] = rsi.iloc[-1] - rsi.iloc[-5] if len(rsi) >= 5 else 0
            
            # Breakout detection
            high_20 = df['high'].rolling(20).max()
            signals['breakout'] = current_price > high_20.iloc[-2] * 1.02  # %2 breakout (kripto için)
            
            # Momentum score (0-10)
            momentum_score = 0
            
            # Fiyat momentum (kripto için daha yüksek thresholds)
            if change_1h > 5:
                momentum_score += 3
            elif change_1h > 2:
                momentum_score += 1.5
            
            # Volume momentum
            if volume_ratio > 4:
                momentum_score += 2.5
            elif volume_ratio > 2.5:
                momentum_score += 1.5
            
            # RSI momentum
            if 20 < signals['rsi'] < 80 and signals['rsi_momentum'] > 8:
                momentum_score += 2
            
            # Breakout bonus
            if signals['breakout']:
                momentum_score += 2.5
            
            signals['momentum_score'] = min(10, momentum_score)
            
            return signals
            
        except Exception as e:
            logger.error(f"❌ Kripto momentum sinyal hatası: {e}")
            return {}
    
    def _is_breaking_trend(self, momentum_data: Dict) -> bool:
        """Trend kırılımı kontrolü"""
        if not momentum_data:
            return False
        
        momentum_score = momentum_data.get('momentum_score', 0)
        change_percent = momentum_data.get('change_percent', 0)
        volume_spike = momentum_data.get('volume_spike', 1)
        
        # Trend kırılım kriterleri
        criteria_met = 0
        
        # Momentum kriterleri
        if momentum_score >= 6:
            criteria_met += 1
        
        # Fiyat hareketi
        if abs(change_percent) >= self.momentum_threshold:
            criteria_met += 1
        
        # Volume spike
        if volume_spike >= self.volume_spike_threshold:
            criteria_met += 1
        
        # Breakout
        if momentum_data.get('breakout', False):
            criteria_met += 1
        
        # En az 2 kriter karşılanmalı
        return criteria_met >= 2
    
    def _create_trend_alert(self, symbol: str, asset_type: str, 
                           current_price: float, momentum_data: Dict) -> Optional[TrendAlert]:
        """Trend uyarısı oluştur"""
        try:
            # Trend tipi belirle
            trend_type = "MOMENTUM"
            if momentum_data.get('breakout', False):
                trend_type = "BREAKOUT"
            elif momentum_data.get('volume_spike', 1) > 3:
                trend_type = "VOLUME_SPIKE"
            
            # Aciliyet seviyesi
            momentum_score = momentum_data.get('momentum_score', 0)
            change_percent = momentum_data.get('change_percent', 0)
            
            if momentum_score >= 8 and abs(change_percent) >= 5:
                urgency = "CRITICAL"
            elif momentum_score >= 6 and abs(change_percent) >= 3:
                urgency = "HIGH"
            elif momentum_score >= 4:
                urgency = "MEDIUM"
            else:
                urgency = "LOW"
            
            # AI analizi
            ai_confidence, analysis = self._ai_analyze_trend(
                symbol, asset_type, current_price, momentum_data
            )
            
            alert = TrendAlert(
                symbol=symbol,
                type=asset_type,
                current_price=current_price,
                change_percent=momentum_data.get('change_percent', 0),
                volume_spike=momentum_data.get('volume_spike', 1),
                momentum_score=momentum_score,
                ai_confidence=ai_confidence,
                trend_type=trend_type,
                analysis=analysis,
                timestamp=datetime.now(),
                urgency=urgency
            )
            
            return alert
            
        except Exception as e:
            logger.error(f"❌ Trend uyarısı oluşturma hatası: {e}")
            return None
    
    def _ai_analyze_trend(self, symbol: str, asset_type: str, 
                         price: float, momentum_data: Dict) -> tuple:
        """AI ile trend analizi"""
        try:
            if not self.ai_model:
                # Basit analiz
                momentum_score = momentum_data.get('momentum_score', 0)
                confidence = momentum_score * 10
                
                if momentum_score >= 7:
                    analysis = "Güçlü yükseliş momentumu"
                elif momentum_score >= 5:
                    analysis = "Orta seviye momentum"
                else:
                    analysis = "Zayıf momentum"
                
                return confidence, analysis
            
            # Gemini AI analizi
            prompt = f"""
            {symbol} ({asset_type}) için acil trend analizi:
            
            Fiyat: ${price:.4f}
            1s Değişim: {momentum_data.get('change_percent', 0):.2f}%
            4s Değişim: {momentum_data.get('change_4h', 0):.2f}%
            Volume Artışı: {momentum_data.get('volume_spike', 1):.1f}x
            RSI: {momentum_data.get('rsi', 50):.1f}
            Breakout: {'Evet' if momentum_data.get('breakout') else 'Hayır'}
            Momentum Skoru: {momentum_data.get('momentum_score', 0):.1f}/10
            
            Bu trend anında işlem açılabilir mi? 0-100 güven skoru ve kısa analiz ver.
            Format: GÜVEN_SKORU|ANALİZ
            """
            
            response = self.ai_model.generate_content(prompt)
            parts = response.text.strip().split('|')
            
            if len(parts) >= 2:
                confidence = float(parts[0])
                analysis = parts[1]
            else:
                confidence = 50
                analysis = "Analiz tamamlanamadı"
            
            return confidence, analysis
            
        except Exception as e:
            logger.error(f"❌ AI trend analizi hatası: {e}")
            return 50, "Analiz hatası"
    
    def get_live_watchlist(self) -> Dict[str, Any]:
        """Canlı izleme listesi"""
        try:
            watchlist = {
                'timestamp': datetime.now().isoformat(),
                'stocks': [],
                'crypto': []
            }
            
            # En aktif hisseler (basit)
            for symbol in self.watchlist_stocks[:10]:
                try:
                    ticker = yf.Ticker(symbol)
                    info = ticker.info
                    hist = ticker.history(period="1d", interval="5m")
                    
                    if not hist.empty:
                        current_price = hist['Close'].iloc[-1]
                        change = ((current_price / hist['Close'].iloc[0]) - 1) * 100
                        
                        watchlist['stocks'].append({
                            'symbol': symbol,
                            'price': current_price,
                            'change': change,
                            'volume': hist['Volume'].iloc[-1] if len(hist) > 0 else 0
                        })
                except:
                    continue
            
            # En aktif kriptolar
            for symbol in self.watchlist_crypto[:10]:
                try:
                    url = f"{self.binance_base_url}/ticker/24hr"
                    params = {'symbol': symbol}
                    response = requests.get(url, params=params, timeout=5)
                    data = response.json()
                    
                    watchlist['crypto'].append({
                        'symbol': symbol,
                        'price': float(data['lastPrice']),
                        'change': float(data['priceChangePercent']),
                        'volume': float(data['volume'])
                    })
                except:
                    continue
            
            return watchlist
            
        except Exception as e:
            logger.error(f"❌ Canlı izleme listesi hatası: {e}")
            return {'timestamp': datetime.now().isoformat(), 'stocks': [], 'crypto': []}

def test_trend_scanner():
    """Trend tarayıcı test"""
    print("🧪 Trend Momentum Tarayıcısı Test Ediliyor...")
    
    scanner = TrendMomentumScanner()
    
    # Test için küçük liste
    scanner.watchlist_stocks = ['AAPL', 'TSLA', 'NVDA']
    scanner.watchlist_crypto = ['BTCUSDT', 'ETHUSDT']
    
    results = scanner.scan_breaking_trends()
    
    print(f"✅ Tarama tamamlandı:")
    print(f"📈 Trend sayısı: {len(results['trending'])}")
    print(f"🚨 Acil uyarı: {len(results['urgent_alerts'])}")
    print(f"📊 Ortalama momentum: {results['stats']['avg_momentum']:.1f}")
    
    if results['urgent_alerts']:
        print("\n🚨 ACIL UYARILAR:")
        for alert in results['urgent_alerts'][:3]:
            print(f"• {alert['symbol']}: {alert['change_percent']:.2f}% (Momentum: {alert['momentum_score']:.1f})")

if __name__ == "__main__":
    test_trend_scanner()
