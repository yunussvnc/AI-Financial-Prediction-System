"""
Kripto Para API Entegrasyonu - Ana Sistem
"""
import requests
import json
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import time

class CryptoAPIIntegration:
    """Kripto para API entegrasyonu"""
    
    def __init__(self):
        self.binance_url = "https://api.binance.com/api/v3"
        self.crypto_symbols = [
            "BTCUSDT", "ETHUSDT", "BNBUSDT", "XRPUSDT", "ADAUSDT",
            "SOLUSDT", "DOTUSDT", "DOGEUSDT", "AVAXUSDT", "SHIBUSDT",
            "MATICUSDT", "LTCUSDT", "ATOMUSDT", "LINKUSDT", "UNIUSDT"
        ]
    
    def get_crypto_prediction(self, symbol: str) -> Dict:
        """Kripto para tahmini oluşturur"""
        try:
            # Gerçek veri al
            df = self.get_live_crypto_data(symbol)
            
            if df is not None and len(df) > 20:
                # Basit teknik analiz
                current_price = df.iloc[-1]['close']
                sma_20 = df['close'].rolling(20).mean().iloc[-1]
                rsi = self.calculate_rsi(df['close'])
                volume_ratio = df.iloc[-1]['volume'] / df['volume'].rolling(20).mean().iloc[-1]
                
                # Momentum hesapla
                momentum = (current_price - df.iloc[-10]['close']) / df.iloc[-10]['close']
                
                # Tahmin algoritması
                prediction_score = 0
                confidence_factors = []
                
                # RSI analizi
                if rsi < 30:
                    prediction_score += 0.3
                    confidence_factors.append("RSI aşırı satım")
                elif rsi > 70:
                    prediction_score -= 0.3
                    confidence_factors.append("RSI aşırı alım")
                
                # SMA analizi
                if current_price > sma_20:
                    prediction_score += 0.2
                    confidence_factors.append("Fiyat SMA20 üstünde")
                else:
                    prediction_score -= 0.2
                    confidence_factors.append("Fiyat SMA20 altında")
                
                # Volume analizi
                if volume_ratio > 1.5:
                    prediction_score += 0.15
                    confidence_factors.append("Yüksek hacim")
                
                # Momentum analizi
                if momentum > 0.02:
                    prediction_score += 0.25
                    confidence_factors.append("Pozitif momentum")
                elif momentum < -0.02:
                    prediction_score -= 0.25
                    confidence_factors.append("Negatif momentum")
                
                # Rastgelelik ekle (demo için)
                random_factor = np.random.uniform(-0.1, 0.1)
                prediction_score += random_factor
                
                # Sonuç hesapla
                if prediction_score > 0:
                    prediction = "UP"
                    up_prob = min(0.5 + prediction_score, 0.95)
                    down_prob = 1 - up_prob
                else:
                    prediction = "DOWN"
                    down_prob = min(0.5 + abs(prediction_score), 0.95)
                    up_prob = 1 - down_prob
                
                confidence = abs(prediction_score) * 2
                confidence = min(max(confidence, 0.1), 0.9)
                
                return {
                    "symbol": symbol,
                    "prediction": prediction,
                    "confidence": confidence,
                    "up_probability": up_prob,
                    "down_probability": down_prob,
                    "current_price": current_price,
                    "target_price": current_price * (1.02 if prediction == "UP" else 0.98),
                    "stop_loss": current_price * (0.985 if prediction == "UP" else 1.015),
                    "rsi": rsi,
                    "volume_ratio": volume_ratio,
                    "momentum": momentum,
                    "technical_indicators": {
                        "rsi": rsi,
                        "sma_20": sma_20,
                        "volume": df.iloc[-1]['volume'],
                        "close": current_price
                    },
                    "reasons": confidence_factors,
                    "timestamp": datetime.now().strftime("%H:%M:%S"),
                    "interval": "1m",
                    "model_type": "crypto_ai"
                }
            else:
                return self.create_demo_crypto_prediction(symbol)
                
        except Exception as e:
            print(f"Crypto prediction error for {symbol}: {e}")
            return self.create_demo_crypto_prediction(symbol)
    
    def get_live_crypto_data(self, symbol: str, limit: int = 100) -> Optional[pd.DataFrame]:
        """Canlı kripto veri alır"""
        try:
            url = f"{self.binance_url}/klines"
            params = {
                'symbol': symbol,
                'interval': '1m',
                'limit': limit
            }
            
            response = requests.get(url, params=params, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                
                df = pd.DataFrame(data, columns=[
                    'timestamp', 'open', 'high', 'low', 'close', 'volume',
                    'close_time', 'quote_volume', 'trades', 'taker_buy_volume', 
                    'taker_buy_quote_volume', 'ignore'
                ])
                
                # Dönüştür
                for col in ['open', 'high', 'low', 'close', 'volume']:
                    df[col] = pd.to_numeric(df[col])
                
                return df[['open', 'high', 'low', 'close', 'volume']]
            else:
                return None
                
        except Exception as e:
            print(f"Data fetch error for {symbol}: {e}")
            return None
    
    def calculate_rsi(self, prices: pd.Series, period: int = 14) -> float:
        """RSI hesaplar"""
        try:
            delta = prices.diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))
            return rsi.iloc[-1] if not np.isnan(rsi.iloc[-1]) else 50.0
        except:
            return 50.0
    
    def create_demo_crypto_prediction(self, symbol: str) -> Dict:
        """Demo kripto tahmini oluşturur"""
        # Demo fiyatlar (gerçek olmayan)
        base_prices = {
            "BTCUSDT": 65000, "ETHUSDT": 3200, "BNBUSDT": 310,
            "XRPUSDT": 0.52, "ADAUSDT": 0.38, "SOLUSDT": 140,
            "DOTUSDT": 5.2, "DOGEUSDT": 0.068, "AVAXUSDT": 25,
            "SHIBUSDT": 0.000015, "MATICUSDT": 0.68, "LTCUSDT": 85,
            "ATOMUSDT": 7.8, "LINKUSDT": 11.5, "UNIUSDT": 6.2
        }
        
        base_price = base_prices.get(symbol, 100)
        current_price = base_price * np.random.uniform(0.98, 1.02)
        
        # Rastgele tahmin parametreleri
        prediction = np.random.choice(["UP", "DOWN"], p=[0.6, 0.4])
        confidence = np.random.uniform(0.6, 0.9)
        
        if prediction == "UP":
            up_prob = confidence
            down_prob = 1 - confidence
        else:
            down_prob = confidence
            up_prob = 1 - confidence
        
        return {
            "symbol": symbol,
            "prediction": prediction,
            "confidence": confidence,
            "up_probability": up_prob,
            "down_probability": down_prob,
            "current_price": current_price,
            "target_price": current_price * (1.025 if prediction == "UP" else 0.975),
            "stop_loss": current_price * (0.985 if prediction == "UP" else 1.015),
            "rsi": np.random.uniform(30, 70),
            "volume_ratio": np.random.uniform(0.8, 2.0),
            "momentum": np.random.uniform(-0.05, 0.05),
            "technical_indicators": {
                "rsi": np.random.uniform(30, 70),
                "volume": np.random.randint(1000000, 50000000),
                "close": current_price
            },
            "reasons": ["Demo modda çalışıyor"],
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "interval": "1m",
            "model_type": "crypto_demo"
        }
    
    def get_top_crypto_opportunities(self, limit: int = 10) -> List[Dict]:
        """En iyi kripto fırsatları"""
        opportunities = []
        
        for symbol in self.crypto_symbols[:limit]:
            prediction = self.get_crypto_prediction(symbol)
            if prediction['confidence'] > 0.7:
                opportunities.append(prediction)
        
        # Güven seviyesine göre sırala
        opportunities.sort(key=lambda x: x['confidence'], reverse=True)
        return opportunities

# Global instance
crypto_api = CryptoAPIIntegration()
