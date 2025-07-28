"""
Gelişmiş Teknik Analiz Modülü
pandas-ta kullanarak kapsamlı teknik göstergeler
"""

import pandas as pd
import numpy as np
import pandas_ta as ta
from typing import Dict, List, Optional, Tuple
import yfinance as yf
from datetime import datetime, timedelta
import logging

# Logging yapılandırması
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AdvancedTechnicalAnalyzer:
    """Gelişmiş teknik analiz sınıfı"""
    
    def __init__(self):
        """Teknik analizör başlatıcı"""
        self.indicators = {}
        self.signal_strength = {}
    
    def get_comprehensive_analysis(self, symbol: str, period: str = "1y") -> Dict:
        """Kapsamlı teknik analiz yap"""
        try:
            # Veri çek
            logger.info(f"📊 {symbol} için teknik analiz başlatılıyor...")
            data = self._get_stock_data(symbol, period)
            
            if data is None or len(data) < 50:
                return {"error": "Yeterli veri bulunamadı"}
            
            # Tüm analizleri yap
            analysis = {
                "symbol": symbol,
                "last_update": datetime.now().isoformat(),
                "current_price": float(data['Close'].iloc[-1]),
                "price_change_24h": self._calculate_price_change(data),
                "trend_analysis": self._analyze_trend(data),
                "momentum_indicators": self._calculate_momentum_indicators(data),
                "volume_analysis": self._analyze_volume(data),
                "volatility_analysis": self._analyze_volatility(data),
                "support_resistance": self._find_support_resistance(data),
                "pattern_recognition": self._detect_patterns(data),
                "oscillators": self._calculate_oscillators(data),
                "moving_averages": self._calculate_moving_averages(data),
                "bollinger_bands": self._calculate_bollinger_bands(data),
                "ichimoku": self._calculate_ichimoku(data),
                "fibonacci": self._calculate_fibonacci_levels(data),
                "overall_signal": self._generate_overall_signal(data)
            }
            
            logger.info(f"✅ {symbol} teknik analizi tamamlandı")
            return analysis
            
        except Exception as e:
            logger.error(f"❌ Teknik analiz hatası: {e}")
            return {"error": str(e)}
    
    def _get_stock_data(self, symbol: str, period: str) -> Optional[pd.DataFrame]:
        """Hisse verisi çek"""
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period=period)
            
            if data.empty:
                return None
            
            # Temel göstergeleri ekle
            data.ta.strategy("all")  # Tüm göstergeleri ekle
            
            return data
        except Exception as e:
            logger.error(f"Veri çekme hatası: {e}")
            return None
    
    def _calculate_price_change(self, data: pd.DataFrame) -> Dict:
        """Fiyat değişimlerini hesapla"""
        try:
            current = data['Close'].iloc[-1]
            prev_day = data['Close'].iloc[-2] if len(data) > 1 else current
            
            return {
                "absolute": float(current - prev_day),
                "percentage": float((current - prev_day) / prev_day * 100),
                "direction": "UP" if current > prev_day else "DOWN"
            }
        except:
            return {"absolute": 0, "percentage": 0, "direction": "UNKNOWN"}
    
    def _analyze_trend(self, data: pd.DataFrame) -> Dict:
        """Trend analizi"""
        try:
            # SMA'ları hesapla
            sma_20 = data['Close'].rolling(20).mean()
            sma_50 = data['Close'].rolling(50).mean()
            sma_200 = data['Close'].rolling(200).mean()
            
            current_price = data['Close'].iloc[-1]
            
            # Trend yönü
            short_trend = "BULLISH" if current_price > sma_20.iloc[-1] else "BEARISH"
            medium_trend = "BULLISH" if current_price > sma_50.iloc[-1] else "BEARISH"
            long_trend = "BULLISH" if current_price > sma_200.iloc[-1] else "BEARISH"
            
            # Golden/Death Cross
            golden_cross = sma_50.iloc[-1] > sma_200.iloc[-1] and sma_50.iloc[-2] <= sma_200.iloc[-2]
            death_cross = sma_50.iloc[-1] < sma_200.iloc[-1] and sma_50.iloc[-2] >= sma_200.iloc[-2]
            
            return {
                "short_term": short_trend,
                "medium_term": medium_trend,
                "long_term": long_trend,
                "golden_cross": bool(golden_cross),
                "death_cross": bool(death_cross),
                "sma_20": float(sma_20.iloc[-1]),
                "sma_50": float(sma_50.iloc[-1]),
                "sma_200": float(sma_200.iloc[-1])
            }
        except Exception as e:
            logger.error(f"Trend analiz hatası: {e}")
            return {}
    
    def _calculate_momentum_indicators(self, data: pd.DataFrame) -> Dict:
        """Momentum göstergeleri"""
        try:
            # RSI
            rsi = ta.rsi(data['Close'], length=14)
            
            # MACD
            macd_line, macd_signal, macd_histogram = ta.macd(data['Close']).iloc[:, 0], ta.macd(data['Close']).iloc[:, 1], ta.macd(data['Close']).iloc[:, 2]
            
            # Stochastic
            stoch_k, stoch_d = ta.stoch(data['High'], data['Low'], data['Close']).iloc[:, 0], ta.stoch(data['High'], data['Low'], data['Close']).iloc[:, 1]
            
            # Williams %R
            williams_r = ta.willr(data['High'], data['Low'], data['Close'])
            
            # Rate of Change
            roc = ta.roc(data['Close'], length=10)
            
            return {
                "rsi": {
                    "value": float(rsi.iloc[-1]) if not pd.isna(rsi.iloc[-1]) else 50,
                    "signal": "OVERBOUGHT" if rsi.iloc[-1] > 70 else "OVERSOLD" if rsi.iloc[-1] < 30 else "NEUTRAL"
                },
                "macd": {
                    "macd": float(macd_line.iloc[-1]) if not pd.isna(macd_line.iloc[-1]) else 0,
                    "signal": float(macd_signal.iloc[-1]) if not pd.isna(macd_signal.iloc[-1]) else 0,
                    "histogram": float(macd_histogram.iloc[-1]) if not pd.isna(macd_histogram.iloc[-1]) else 0,
                    "crossover": "BULLISH" if macd_line.iloc[-1] > macd_signal.iloc[-1] else "BEARISH"
                },
                "stochastic": {
                    "k": float(stoch_k.iloc[-1]) if not pd.isna(stoch_k.iloc[-1]) else 50,
                    "d": float(stoch_d.iloc[-1]) if not pd.isna(stoch_d.iloc[-1]) else 50,
                    "signal": "OVERBOUGHT" if stoch_k.iloc[-1] > 80 else "OVERSOLD" if stoch_k.iloc[-1] < 20 else "NEUTRAL"
                },
                "williams_r": {
                    "value": float(williams_r.iloc[-1]) if not pd.isna(williams_r.iloc[-1]) else -50,
                    "signal": "OVERBOUGHT" if williams_r.iloc[-1] > -20 else "OVERSOLD" if williams_r.iloc[-1] < -80 else "NEUTRAL"
                },
                "roc": float(roc.iloc[-1]) if not pd.isna(roc.iloc[-1]) else 0
            }
        except Exception as e:
            logger.error(f"Momentum hesaplama hatası: {e}")
            return {}
    
    def _analyze_volume(self, data: pd.DataFrame) -> Dict:
        """Hacim analizi"""
        try:
            # Volume SMA
            volume_sma = data['Volume'].rolling(20).mean()
            
            # Volume Rate of Change
            volume_roc = ((data['Volume'] - data['Volume'].shift(1)) / data['Volume'].shift(1) * 100)
            
            # On Balance Volume
            obv = ta.obv(data['Close'], data['Volume'])
            
            # Accumulation/Distribution Line
            ad_line = ta.ad(data['High'], data['Low'], data['Close'], data['Volume'])
            
            current_volume = data['Volume'].iloc[-1]
            avg_volume = volume_sma.iloc[-1]
            
            return {
                "current_volume": int(current_volume),
                "average_volume": int(avg_volume),
                "volume_ratio": float(current_volume / avg_volume),
                "volume_trend": "HIGH" if current_volume > avg_volume * 1.5 else "LOW" if current_volume < avg_volume * 0.5 else "NORMAL",
                "obv": float(obv.iloc[-1]) if not pd.isna(obv.iloc[-1]) else 0,
                "ad_line": float(ad_line.iloc[-1]) if not pd.isna(ad_line.iloc[-1]) else 0,
                "volume_roc": float(volume_roc.iloc[-1]) if not pd.isna(volume_roc.iloc[-1]) else 0
            }
        except Exception as e:
            logger.error(f"Hacim analiz hatası: {e}")
            return {}
    
    def _analyze_volatility(self, data: pd.DataFrame) -> Dict:
        """Volatilite analizi"""
        try:
            # Average True Range
            atr = ta.atr(data['High'], data['Low'], data['Close'])
            
            # Volatilite (20 günlük)
            returns = data['Close'].pct_change()
            volatility = returns.rolling(20).std() * np.sqrt(252) * 100
            
            # Historical Volatility
            hist_vol = returns.std() * np.sqrt(252) * 100
            
            return {
                "atr": float(atr.iloc[-1]) if not pd.isna(atr.iloc[-1]) else 0,
                "volatility_20d": float(volatility.iloc[-1]) if not pd.isna(volatility.iloc[-1]) else 0,
                "historical_volatility": float(hist_vol),
                "volatility_level": "HIGH" if volatility.iloc[-1] > 30 else "LOW" if volatility.iloc[-1] < 15 else "MEDIUM"
            }
        except Exception as e:
            logger.error(f"Volatilite analiz hatası: {e}")
            return {}
    
    def _find_support_resistance(self, data: pd.DataFrame, window: int = 20) -> Dict:
        """Destek ve direnç seviyeleri"""
        try:
            # Son 50 günlük veriye bak
            recent_data = data.tail(50)
            
            # Pivot noktaları bul
            highs = recent_data['High'].rolling(window=5, center=True).max()
            lows = recent_data['Low'].rolling(window=5, center=True).min()
            
            # Destek ve direnç seviyeleri
            resistance_levels = []
            support_levels = []
            
            for i in range(len(recent_data)):
                if recent_data['High'].iloc[i] == highs.iloc[i]:
                    resistance_levels.append(recent_data['High'].iloc[i])
                if recent_data['Low'].iloc[i] == lows.iloc[i]:
                    support_levels.append(recent_data['Low'].iloc[i])
            
            # En yakın seviyeler
            current_price = data['Close'].iloc[-1]
            
            resistance_levels = sorted(set(resistance_levels), reverse=True)
            support_levels = sorted(set(support_levels), reverse=True)
            
            nearest_resistance = None
            nearest_support = None
            
            for level in resistance_levels:
                if level > current_price:
                    nearest_resistance = level
                    break
            
            for level in support_levels:
                if level < current_price:
                    nearest_support = level
                    break
            
            return {
                "nearest_support": float(nearest_support) if nearest_support else None,
                "nearest_resistance": float(nearest_resistance) if nearest_resistance else None,
                "support_levels": [float(x) for x in support_levels[:5]],
                "resistance_levels": [float(x) for x in resistance_levels[:5]]
            }
        except Exception as e:
            logger.error(f"Destek/direnç analiz hatası: {e}")
            return {}
    
    def _detect_patterns(self, data: pd.DataFrame) -> Dict:
        """Grafik pattern tespiti"""
        try:
            patterns = {}
            
            # Doji pattern
            body = abs(data['Close'] - data['Open'])
            shadow = data['High'] - data['Low']
            
            doji = (body / shadow < 0.1).iloc[-1] if len(shadow) > 0 else False
            
            # Hammer/Hanging Man
            lower_shadow = data[['Open', 'Close']].min(axis=1) - data['Low']
            upper_shadow = data['High'] - data[['Open', 'Close']].max(axis=1)
            
            hammer = (lower_shadow > 2 * body).iloc[-1] and (upper_shadow < body).iloc[-1]
            
            # Engulfing pattern
            bullish_engulfing = False
            bearish_engulfing = False
            
            if len(data) > 1:
                prev_open, prev_close = data['Open'].iloc[-2], data['Close'].iloc[-2]
                curr_open, curr_close = data['Open'].iloc[-1], data['Close'].iloc[-1]
                
                if prev_close < prev_open and curr_close > curr_open:  # Prev red, curr green
                    if curr_open < prev_close and curr_close > prev_open:
                        bullish_engulfing = True
                        
                if prev_close > prev_open and curr_close < curr_open:  # Prev green, curr red
                    if curr_open > prev_close and curr_close < prev_open:
                        bearish_engulfing = True
            
            return {
                "doji": bool(doji),
                "hammer": bool(hammer),
                "bullish_engulfing": bool(bullish_engulfing),
                "bearish_engulfing": bool(bearish_engulfing)
            }
        except Exception as e:
            logger.error(f"Pattern tespit hatası: {e}")
            return {}
    
    def _calculate_oscillators(self, data: pd.DataFrame) -> Dict:
        """Osilatör göstergeleri"""
        try:
            # Commodity Channel Index
            cci = ta.cci(data['High'], data['Low'], data['Close'])
            
            # Ultimate Oscillator
            uo = ta.uo(data['High'], data['Low'], data['Close'])
            
            # Awesome Oscillator
            ao = ta.ao(data['High'], data['Low'])
            
            return {
                "cci": {
                    "value": float(cci.iloc[-1]) if not pd.isna(cci.iloc[-1]) else 0,
                    "signal": "OVERBOUGHT" if cci.iloc[-1] > 100 else "OVERSOLD" if cci.iloc[-1] < -100 else "NEUTRAL"
                },
                "ultimate_oscillator": {
                    "value": float(uo.iloc[-1]) if not pd.isna(uo.iloc[-1]) else 50,
                    "signal": "OVERBOUGHT" if uo.iloc[-1] > 70 else "OVERSOLD" if uo.iloc[-1] < 30 else "NEUTRAL"
                },
                "awesome_oscillator": float(ao.iloc[-1]) if not pd.isna(ao.iloc[-1]) else 0
            }
        except Exception as e:
            logger.error(f"Osilatör hesaplama hatası: {e}")
            return {}
    
    def _calculate_moving_averages(self, data: pd.DataFrame) -> Dict:
        """Hareketli ortalamalar"""
        try:
            # Exponential Moving Averages
            ema_12 = ta.ema(data['Close'], length=12)
            ema_26 = ta.ema(data['Close'], length=26)
            ema_50 = ta.ema(data['Close'], length=50)
            
            # Weighted Moving Average
            wma_20 = ta.wma(data['Close'], length=20)
            
            current_price = data['Close'].iloc[-1]
            
            return {
                "ema_12": float(ema_12.iloc[-1]) if not pd.isna(ema_12.iloc[-1]) else current_price,
                "ema_26": float(ema_26.iloc[-1]) if not pd.isna(ema_26.iloc[-1]) else current_price,
                "ema_50": float(ema_50.iloc[-1]) if not pd.isna(ema_50.iloc[-1]) else current_price,
                "wma_20": float(wma_20.iloc[-1]) if not pd.isna(wma_20.iloc[-1]) else current_price,
                "price_vs_ema12": "ABOVE" if current_price > ema_12.iloc[-1] else "BELOW",
                "price_vs_ema26": "ABOVE" if current_price > ema_26.iloc[-1] else "BELOW",
                "price_vs_ema50": "ABOVE" if current_price > ema_50.iloc[-1] else "BELOW"
            }
        except Exception as e:
            logger.error(f"Hareketli ortalama hatası: {e}")
            return {}
    
    def _calculate_bollinger_bands(self, data: pd.DataFrame) -> Dict:
        """Bollinger Bantları"""
        try:
            bb = ta.bbands(data['Close'], length=20, std=2)
            
            if bb is None or bb.empty:
                return {}
            
            current_price = data['Close'].iloc[-1]
            upper_band = bb.iloc[-1, 0]  # BBU_20_2.0
            middle_band = bb.iloc[-1, 1]  # BBM_20_2.0
            lower_band = bb.iloc[-1, 2]  # BBL_20_2.0
            
            # Bollinger Band Width
            bb_width = ((upper_band - lower_band) / middle_band) * 100
            
            # Bollinger Band Position
            bb_position = ((current_price - lower_band) / (upper_band - lower_band)) * 100
            
            return {
                "upper_band": float(upper_band),
                "middle_band": float(middle_band),
                "lower_band": float(lower_band),
                "bb_width": float(bb_width),
                "bb_position": float(bb_position),
                "squeeze": bool(bb_width < 10),  # Dar bant = squeeze
                "breakout_signal": "UPPER" if current_price > upper_band else "LOWER" if current_price < lower_band else "NONE"
            }
        except Exception as e:
            logger.error(f"Bollinger Band hatası: {e}")
            return {}
    
    def _calculate_ichimoku(self, data: pd.DataFrame) -> Dict:
        """Ichimoku bulutu"""
        try:
            ichimoku = ta.ichimoku(data['High'], data['Low'], data['Close'])
            
            if ichimoku is None or len(ichimoku) == 0:
                return {}
            
            current_price = data['Close'].iloc[-1]
            
            return {
                "tenkan_sen": float(ichimoku[0].iloc[-1]) if not pd.isna(ichimoku[0].iloc[-1]) else current_price,
                "kijun_sen": float(ichimoku[1].iloc[-1]) if not pd.isna(ichimoku[1].iloc[-1]) else current_price,
                "senkou_span_a": float(ichimoku[2].iloc[-1]) if not pd.isna(ichimoku[2].iloc[-1]) else current_price,
                "senkou_span_b": float(ichimoku[3].iloc[-1]) if not pd.isna(ichimoku[3].iloc[-1]) else current_price,
                "chikou_span": float(ichimoku[4].iloc[-1]) if not pd.isna(ichimoku[4].iloc[-1]) else current_price
            }
        except Exception as e:
            logger.error(f"Ichimoku hesaplama hatası: {e}")
            return {}
    
    def _calculate_fibonacci_levels(self, data: pd.DataFrame) -> Dict:
        """Fibonacci seviyeleri"""
        try:
            # Son 50 günün en yüksek ve en düşük değerleri
            recent_data = data.tail(50)
            high = recent_data['High'].max()
            low = recent_data['Low'].min()
            
            diff = high - low
            
            # Fibonacci retracement seviyeleri
            levels = {
                "0%": float(high),
                "23.6%": float(high - diff * 0.236),
                "38.2%": float(high - diff * 0.382),
                "50%": float(high - diff * 0.5),
                "61.8%": float(high - diff * 0.618),
                "78.6%": float(high - diff * 0.786),
                "100%": float(low)
            }
            
            # Fibonacci extension seviyeleri
            extensions = {
                "127.2%": float(high + diff * 0.272),
                "161.8%": float(high + diff * 0.618),
                "261.8%": float(high + diff * 1.618)
            }
            
            return {
                "retracement_levels": levels,
                "extension_levels": extensions,
                "swing_high": float(high),
                "swing_low": float(low)
            }
        except Exception as e:
            logger.error(f"Fibonacci hesaplama hatası: {e}")
            return {}
    
    def _generate_overall_signal(self, data: pd.DataFrame) -> Dict:
        """Genel sinyal üret"""
        try:
            signals = []
            scores = []
            
            # Trend sinyali
            sma_20 = data['Close'].rolling(20).mean().iloc[-1]
            sma_50 = data['Close'].rolling(50).mean().iloc[-1]
            current_price = data['Close'].iloc[-1]
            
            if current_price > sma_20 > sma_50:
                signals.append("BUY")
                scores.append(2)
            elif current_price < sma_20 < sma_50:
                signals.append("SELL")
                scores.append(-2)
            else:
                signals.append("NEUTRAL")
                scores.append(0)
            
            # RSI sinyali
            rsi = ta.rsi(data['Close']).iloc[-1]
            if rsi < 30:
                signals.append("BUY")
                scores.append(2)
            elif rsi > 70:
                signals.append("SELL")
                scores.append(-2)
            else:
                signals.append("NEUTRAL")
                scores.append(0)
            
            # MACD sinyali
            macd = ta.macd(data['Close'])
            if len(macd.columns) >= 3:
                macd_line = macd.iloc[-1, 0]
                macd_signal = macd.iloc[-1, 1]
                
                if macd_line > macd_signal:
                    signals.append("BUY")
                    scores.append(1)
                else:
                    signals.append("SELL")
                    scores.append(-1)
            
            # Genel skor hesapla
            total_score = sum(scores)
            
            if total_score >= 3:
                overall_signal = "STRONG_BUY"
            elif total_score >= 1:
                overall_signal = "BUY"
            elif total_score <= -3:
                overall_signal = "STRONG_SELL"
            elif total_score <= -1:
                overall_signal = "SELL"
            else:
                overall_signal = "NEUTRAL"
            
            return {
                "signal": overall_signal,
                "score": total_score,
                "confidence": min(abs(total_score) * 20, 100),
                "components": signals
            }
        except Exception as e:
            logger.error(f"Sinyal üretme hatası: {e}")
            return {"signal": "NEUTRAL", "score": 0, "confidence": 0}

def test_technical_analyzer():
    """Teknik analizörü test et"""
    analyzer = AdvancedTechnicalAnalyzer()
    
    print("🧪 Gelişmiş Teknik Analizör Test Ediliyor...")
    
    # Test sembolleri
    symbols = ["AAPL", "BTCUSDT"]
    
    for symbol in symbols:
        print(f"\n📊 {symbol} Analizi:")
        analysis = analyzer.get_comprehensive_analysis(symbol, period="6mo")
        
        if "error" in analysis:
            print(f"❌ Hata: {analysis['error']}")
            continue
        
        print(f"💰 Mevcut Fiyat: ${analysis['current_price']:.2f}")
        print(f"📈 Genel Sinyal: {analysis['overall_signal']['signal']}")
        print(f"🎯 Güven: %{analysis['overall_signal']['confidence']}")
        
        if analysis['trend_analysis']:
            print(f"📊 Trend: {analysis['trend_analysis']['short_term']}")
        
        if analysis['momentum_indicators'] and 'rsi' in analysis['momentum_indicators']:
            rsi_val = analysis['momentum_indicators']['rsi']['value']
            print(f"⚡ RSI: {rsi_val:.1f}")

if __name__ == "__main__":
    test_technical_analyzer()
