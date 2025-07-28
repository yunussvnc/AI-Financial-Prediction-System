"""
AI Destekli Piyasa Zekası Sistemi
Tüm piyasaları analiz eder ve akıllı öneriler sunar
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
class AssetAnalysis:
    """Varlık analizi sonucu"""
    symbol: str
    name: str
    current_price: float
    change_24h: float
    change_percent: float
    volume: float
    market_cap: Optional[float]
    ai_score: float
    ai_recommendation: str
    ai_analysis: str
    technical_signals: Dict[str, Any]
    risk_level: str
    potential_return: float
    confidence: float
    timestamp: datetime

class AIMarketIntelligence:
    """AI destekli piyasa zekası"""
    
    def __init__(self):
        """AI sistemi başlangıcı"""
        # Gemini AI
        try:
            genai.configure(api_key="YOUR_GEMINI_API_KEY")  # API key'i ayarlayın
            self.ai_model = genai.GenerativeModel('gemini-pro')
        except:
            self.ai_model = None
            logger.warning("⚠️ Gemini AI başlatılamadı")
        
        # Analiz edilecek hisseler (en popüler 100)
        self.stock_symbols = [
            # Teknoloji
            'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META', 'NVDA', 'NFLX',
            'ADBE', 'CRM', 'ORCL', 'IBM', 'INTC', 'AMD', 'AVGO', 'QCOM',
            
            # Finans
            'JPM', 'BAC', 'WFC', 'GS', 'MS', 'C', 'AXP', 'V', 'MA', 'PYPL',
            
            # Sağlık
            'JNJ', 'PFE', 'UNH', 'MRK', 'ABBV', 'TMO', 'DHR', 'BMY', 'AMGN',
            
            # Tüketim
            'KO', 'PEP', 'WMT', 'TGT', 'HD', 'MCD', 'NKE', 'SBUX', 'DIS',
            
            # Enerji
            'XOM', 'CVX', 'COP', 'BP', 'SHEL', 'EOG', 'SLB', 'HAL',
            
            # Diğer
            'BRK-B', 'VANG', 'SPY', 'QQQ', 'IWM', 'GLD', 'SLV', 'VIX'
        ]
        
        # Kripto para birimleri
        self.crypto_symbols = [
            'BTCUSDT', 'ETHUSDT', 'ADAUSDT', 'DOTUSDT', 'LINKUSDT',
            'LTCUSDT', 'BCHUSDT', 'XLMUSDT', 'EOSUSDT', 'TRXUSDT',
            'BNBUSDT', 'XRPUSDT', 'SOLUSDT', 'AVAXUSDT', 'MATICUSDT',
            'ALGOUSDT', 'VETUSDT', 'FTMUSDT', 'ATOMUSDT', 'NEARUSDT',
            'SANDUSDT', 'MANAUSDT', 'CHZUSDT', 'ENJUSDT', 'GALAUSDT'
        ]
        
        # Binance API (opsiyonel)
        self.binance_base_url = "https://api.binance.com/api/v3"
        
        logger.info("🤖 AI Piyasa Zekası sistemi başlatıldı")
    
    def analyze_full_market(self) -> Dict[str, Any]:
        """Tüm piyasayı analiz et"""
        logger.info("🚀 Tam piyasa analizi başlatılıyor...")
        
        results = {
            'analysis_time': datetime.now().isoformat(),
            'stocks': {},
            'crypto': {},
            'market_summary': {},
            'top_opportunities': [],
            'risk_warnings': [],
            'ai_insights': ""
        }
        
        # Paralel analiz
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            # Hisse analizi
            stock_futures = {
                executor.submit(self._analyze_stock, symbol): symbol 
                for symbol in self.stock_symbols[:50]  # İlk 50 hisse
            }
            
            # Kripto analizi  
            crypto_futures = {
                executor.submit(self._analyze_crypto, symbol): symbol 
                for symbol in self.crypto_symbols
            }
            
            # Hisse sonuçları
            for future in concurrent.futures.as_completed(stock_futures):
                symbol = stock_futures[future]
                try:
                    analysis = future.result(timeout=30)
                    if analysis:
                        results['stocks'][symbol] = analysis.__dict__
                except Exception as e:
                    logger.error(f"❌ {symbol} hisse analizi hatası: {e}")
            
            # Kripto sonuçları
            for future in concurrent.futures.as_completed(crypto_futures):
                symbol = crypto_futures[future]
                try:
                    analysis = future.result(timeout=30)
                    if analysis:
                        results['crypto'][symbol] = analysis.__dict__
                except Exception as e:
                    logger.error(f"❌ {symbol} kripto analizi hatası: {e}")
        
        # Piyasa özeti oluştur
        results['market_summary'] = self._generate_market_summary(results)
        
        # En iyi fırsatları bul
        results['top_opportunities'] = self._find_top_opportunities(results)
        
        # Risk uyarıları
        results['risk_warnings'] = self._generate_risk_warnings(results)
        
        # AI genel değerlendirme
        if self.ai_model:
            results['ai_insights'] = self._generate_ai_insights(results)
        
        logger.info(f"✅ Piyasa analizi tamamlandı: {len(results['stocks'])} hisse, {len(results['crypto'])} kripto")
        return results
    
    def _analyze_stock(self, symbol: str) -> Optional[AssetAnalysis]:
        """Hisse analizi"""
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            hist = ticker.history(period="5d", interval="1h")
            
            if hist.empty:
                return None
            
            current_price = hist['Close'].iloc[-1]
            prev_price = hist['Close'].iloc[-24] if len(hist) >= 24 else hist['Close'].iloc[0]
            change = current_price - prev_price
            change_percent = (change / prev_price) * 100
            
            # Teknik analiz
            technical_signals = self._calculate_technical_signals(hist)
            
            # AI skorlama
            ai_score, ai_recommendation, ai_analysis = self._ai_analyze_asset(
                symbol, current_price, change_percent, technical_signals, info
            )
            
            return AssetAnalysis(
                symbol=symbol,
                name=info.get('longName', symbol),
                current_price=current_price,
                change_24h=change,
                change_percent=change_percent,
                volume=hist['Volume'].iloc[-1],
                market_cap=info.get('marketCap'),
                ai_score=ai_score,
                ai_recommendation=ai_recommendation,
                ai_analysis=ai_analysis,
                technical_signals=technical_signals,
                risk_level=self._calculate_risk_level(technical_signals, change_percent),
                potential_return=ai_score * 2,  # Basit hesaplama
                confidence=technical_signals.get('confidence', 50),
                timestamp=datetime.now()
            )
            
        except Exception as e:
            logger.error(f"❌ {symbol} hisse analizi hatası: {e}")
            return None
    
    def _analyze_crypto(self, symbol: str) -> Optional[AssetAnalysis]:
        """Kripto analizi"""
        try:
            # Binance API'den veri çek
            url = f"{self.binance_base_url}/klines"
            params = {
                'symbol': symbol,
                'interval': '1h',
                'limit': 120  # 5 gün veri
            }
            
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            if not data:
                return None
            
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
            
            current_price = df['close'].iloc[-1]
            prev_price = df['close'].iloc[-24] if len(df) >= 24 else df['close'].iloc[0]
            change = current_price - prev_price
            change_percent = (change / prev_price) * 100
            
            # Teknik analiz
            technical_signals = self._calculate_technical_signals_crypto(df)
            
            # AI skorlama
            ai_score, ai_recommendation, ai_analysis = self._ai_analyze_asset(
                symbol, current_price, change_percent, technical_signals, {}
            )
            
            return AssetAnalysis(
                symbol=symbol,
                name=symbol.replace('USDT', '/USDT'),
                current_price=current_price,
                change_24h=change,
                change_percent=change_percent,
                volume=df['volume'].iloc[-1],
                market_cap=None,
                ai_score=ai_score,
                ai_recommendation=ai_recommendation,
                ai_analysis=ai_analysis,
                technical_signals=technical_signals,
                risk_level=self._calculate_risk_level(technical_signals, change_percent),
                potential_return=ai_score * 1.5,
                confidence=technical_signals.get('confidence', 50),
                timestamp=datetime.now()
            )
            
        except Exception as e:
            logger.error(f"❌ {symbol} kripto analizi hatası: {e}")
            return None
    
    def _calculate_technical_signals(self, hist: pd.DataFrame) -> Dict[str, Any]:
        """Teknik sinyaller hesapla (hisseler)"""
        try:
            signals = {}
            
            # RSI
            delta = hist['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))
            signals['rsi'] = rsi.iloc[-1]
            signals['rsi_signal'] = 'SELL' if rsi.iloc[-1] > 70 else 'BUY' if rsi.iloc[-1] < 30 else 'HOLD'
            
            # Moving Averages
            ma_20 = hist['Close'].rolling(20).mean()
            ma_50 = hist['Close'].rolling(50).mean()
            signals['ma_20'] = ma_20.iloc[-1] if len(ma_20) > 0 else hist['Close'].iloc[-1]
            signals['ma_50'] = ma_50.iloc[-1] if len(ma_50) > 0 else hist['Close'].iloc[-1]
            signals['ma_trend'] = 'BULLISH' if signals['ma_20'] > signals['ma_50'] else 'BEARISH'
            
            # Volume trend
            vol_avg = hist['Volume'].rolling(20).mean()
            signals['volume_trend'] = 'HIGH' if hist['Volume'].iloc[-1] > vol_avg.iloc[-1] else 'NORMAL'
            
            # Momentum
            momentum = hist['Close'].iloc[-1] / hist['Close'].iloc[-10] - 1
            signals['momentum'] = momentum * 100
            signals['momentum_signal'] = 'STRONG_BUY' if momentum > 0.05 else 'BUY' if momentum > 0.02 else 'SELL' if momentum < -0.05 else 'HOLD'
            
            # Confidence hesaplama
            confidence_factors = []
            if signals['rsi_signal'] in ['BUY', 'SELL']:
                confidence_factors.append(0.3)
            if signals['volume_trend'] == 'HIGH':
                confidence_factors.append(0.2)
            if abs(momentum) > 0.03:
                confidence_factors.append(0.3)
                
            signals['confidence'] = sum(confidence_factors) * 100
            
            return signals
            
        except Exception as e:
            logger.error(f"❌ Teknik sinyal hesaplama hatası: {e}")
            return {'confidence': 0}
    
    def _calculate_technical_signals_crypto(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Teknik sinyaller hesapla (kripto)"""
        try:
            signals = {}
            
            # RSI
            delta = df['close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))
            signals['rsi'] = rsi.iloc[-1]
            signals['rsi_signal'] = 'SELL' if rsi.iloc[-1] > 70 else 'BUY' if rsi.iloc[-1] < 30 else 'HOLD'
            
            # Moving Averages
            ma_20 = df['close'].rolling(20).mean()
            ma_50 = df['close'].rolling(50).mean()
            signals['ma_20'] = ma_20.iloc[-1] if len(ma_20) > 0 else df['close'].iloc[-1]
            signals['ma_50'] = ma_50.iloc[-1] if len(ma_50) > 0 else df['close'].iloc[-1]
            signals['ma_trend'] = 'BULLISH' if signals['ma_20'] > signals['ma_50'] else 'BEARISH'
            
            # Volatility
            volatility = df['close'].rolling(24).std() / df['close'].rolling(24).mean()
            signals['volatility'] = volatility.iloc[-1] * 100
            
            # Momentum
            momentum = df['close'].iloc[-1] / df['close'].iloc[-24] - 1
            signals['momentum'] = momentum * 100
            signals['momentum_signal'] = 'STRONG_BUY' if momentum > 0.1 else 'BUY' if momentum > 0.05 else 'SELL' if momentum < -0.1 else 'HOLD'
            
            # Confidence
            confidence_factors = []
            if signals['rsi_signal'] in ['BUY', 'SELL']:
                confidence_factors.append(0.4)
            if abs(momentum) > 0.05:
                confidence_factors.append(0.4)
            if signals['volatility'] < 5:  # Düşük volatilite = yüksek güven
                confidence_factors.append(0.2)
                
            signals['confidence'] = sum(confidence_factors) * 100
            
            return signals
            
        except Exception as e:
            logger.error(f"❌ Kripto teknik sinyal hatası: {e}")
            return {'confidence': 0}
    
    def _ai_analyze_asset(self, symbol: str, price: float, change_percent: float, 
                         technical_signals: Dict, info: Dict) -> tuple:
        """AI ile varlık analizi"""
        try:
            if not self.ai_model:
                # Basit kural bazlı analiz
                score = 50
                if change_percent > 5:
                    score += 20
                if technical_signals.get('rsi_signal') == 'BUY':
                    score += 15
                if technical_signals.get('momentum_signal') in ['BUY', 'STRONG_BUY']:
                    score += 15
                    
                score = min(100, max(0, score))
                
                if score > 75:
                    recommendation = "STRONG_BUY"
                    analysis = "Güçlü yükseliş sinyalleri mevcut"
                elif score > 60:
                    recommendation = "BUY"
                    analysis = "Pozitif momentum görülüyor"
                elif score < 40:
                    recommendation = "SELL"
                    analysis = "Zayıf performans"
                else:
                    recommendation = "HOLD"
                    analysis = "Nötr durum"
                    
                return score, recommendation, analysis
            
            # Gemini AI analizi
            prompt = f"""
            {symbol} varlığı için detaylı finansal analiz yap:
            
            Mevcut Fiyat: ${price:.4f}
            24s Değişim: {change_percent:.2f}%
            RSI: {technical_signals.get('rsi', 'N/A')}
            Momentum: {technical_signals.get('momentum', 'N/A')}%
            MA Trend: {technical_signals.get('ma_trend', 'N/A')}
            
            Lütfen şunları değerlendir:
            1. 0-100 arası skor ver
            2. STRONG_BUY, BUY, HOLD, SELL önerisi
            3. Kısa analiz (max 100 karakter)
            
            Format: SKOR|ÖNERİ|ANALİZ
            """
            
            response = self.ai_model.generate_content(prompt)
            parts = response.text.strip().split('|')
            
            if len(parts) >= 3:
                score = float(parts[0])
                recommendation = parts[1]
                analysis = parts[2]
            else:
                score, recommendation, analysis = 50, "HOLD", "Analiz tamamlanamadı"
                
            return score, recommendation, analysis
            
        except Exception as e:
            logger.error(f"❌ AI analiz hatası: {e}")
            return 50, "HOLD", "Analiz hatası"
    
    def _calculate_risk_level(self, signals: Dict, change_percent: float) -> str:
        """Risk seviyesi hesapla"""
        risk_score = 0
        
        # Volatilite
        if abs(change_percent) > 10:
            risk_score += 30
        elif abs(change_percent) > 5:
            risk_score += 15
        
        # Teknik sinyaller
        if signals.get('rsi', 50) > 80 or signals.get('rsi', 50) < 20:
            risk_score += 20
        
        if signals.get('confidence', 0) < 30:
            risk_score += 25
        
        if risk_score > 50:
            return "HIGH"
        elif risk_score > 25:
            return "MEDIUM"
        else:
            return "LOW"
    
    def _generate_market_summary(self, results: Dict) -> Dict:
        """Piyasa özeti oluştur"""
        summary = {
            'total_analyzed': len(results['stocks']) + len(results['crypto']),
            'stocks_count': len(results['stocks']),
            'crypto_count': len(results['crypto']),
            'avg_stock_performance': 0,
            'avg_crypto_performance': 0,
            'market_sentiment': 'NEUTRAL'
        }
        
        # Hisse performansı
        if results['stocks']:
            stock_changes = [data['change_percent'] for data in results['stocks'].values()]
            summary['avg_stock_performance'] = np.mean(stock_changes)
        
        # Kripto performansı
        if results['crypto']:
            crypto_changes = [data['change_percent'] for data in results['crypto'].values()]
            summary['avg_crypto_performance'] = np.mean(crypto_changes)
        
        # Genel sentiment
        avg_performance = (summary['avg_stock_performance'] + summary['avg_crypto_performance']) / 2
        if avg_performance > 2:
            summary['market_sentiment'] = 'BULLISH'
        elif avg_performance < -2:
            summary['market_sentiment'] = 'BEARISH'
        
        return summary
    
    def _find_top_opportunities(self, results: Dict) -> List[Dict]:
        """En iyi fırsatları bul"""
        opportunities = []
        
        # Tüm varlıkları birleştir
        all_assets = []
        for symbol, data in results['stocks'].items():
            all_assets.append({**data, 'type': 'stock'})
        for symbol, data in results['crypto'].items():
            all_assets.append({**data, 'type': 'crypto'})
        
        # AI skoruna göre sırala
        sorted_assets = sorted(all_assets, key=lambda x: x['ai_score'], reverse=True)
        
        # En iyi 10'u al
        for asset in sorted_assets[:10]:
            if asset['ai_score'] > 70:
                opportunities.append({
                    'symbol': asset['symbol'],
                    'type': asset['type'],
                    'ai_score': asset['ai_score'],
                    'recommendation': asset['ai_recommendation'],
                    'potential_return': asset['potential_return'],
                    'risk_level': asset['risk_level']
                })
        
        return opportunities
    
    def _generate_risk_warnings(self, results: Dict) -> List[str]:
        """Risk uyarıları oluştur"""
        warnings = []
        
        # Yüksek risk varlıkları
        high_risk_count = 0
        for data in list(results['stocks'].values()) + list(results['crypto'].values()):
            if data['risk_level'] == 'HIGH':
                high_risk_count += 1
        
        if high_risk_count > 10:
            warnings.append("⚠️ Çok sayıda yüksek riskli varlık tespit edildi")
        
        # Piyasa volatilitesi
        if results['market_summary']['avg_stock_performance'] < -5:
            warnings.append("📉 Hisse piyasasında ciddi düşüş var")
        
        if results['market_summary']['avg_crypto_performance'] < -10:
            warnings.append("🪙 Kripto piyasasında büyük düşüş var")
        
        return warnings
    
    def _generate_ai_insights(self, results: Dict) -> str:
        """AI genel değerlendirme"""
        try:
            prompt = f"""
            Piyasa analizi sonuçları:
            
            Analiz Edilen Varlık: {results['market_summary']['total_analyzed']}
            Hisse Ortalama Performans: {results['market_summary']['avg_stock_performance']:.2f}%
            Kripto Ortalama Performans: {results['market_summary']['avg_crypto_performance']:.2f}%
            Piyasa Sentiment: {results['market_summary']['market_sentiment']}
            En İyi Fırsatlar: {len(results['top_opportunities'])} adet
            
            Bu verilere göre genel piyasa değerlendirmesi yap ve yatırımcılara tavsiye ver.
            Maksimum 200 kelime.
            """
            
            response = self.ai_model.generate_content(prompt)
            return response.text
            
        except Exception as e:
            logger.error(f"❌ AI genel değerlendirme hatası: {e}")
            return "AI genel değerlendirme şu anda kullanılamıyor."

def test_ai_market_intelligence():
    """AI piyasa zekası test"""
    print("🧪 AI Piyasa Zekası Test Ediliyor...")
    
    ai_analyst = AIMarketIntelligence()
    
    # Küçük test analizi
    ai_analyst.stock_symbols = ['AAPL', 'MSFT', 'TSLA']
    ai_analyst.crypto_symbols = ['BTCUSDT', 'ETHUSDT']
    
    results = ai_analyst.analyze_full_market()
    
    print(f"✅ Analiz tamamlandı:")
    print(f"📊 Hisseler: {len(results['stocks'])}")
    print(f"🪙 Kriptolar: {len(results['crypto'])}")
    print(f"🎯 Fırsatlar: {len(results['top_opportunities'])}")
    print(f"⚠️ Uyarılar: {len(results['risk_warnings'])}")

if __name__ == "__main__":
    test_ai_market_intelligence()
