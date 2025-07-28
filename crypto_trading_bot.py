"""
Kripto Para Trading Bot - Anlık Alım/Satım Sinyalleri
Bitcoin ve Altcoin Analiz Sistemi
"""
import requests
import json
import time
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import warnings
warnings.filterwarnings('ignore')

# API konfigürasyonunu yükle
try:
    from binance_config import BINANCE_API_KEY, BINANCE_API_SECRET
    print("✅ Binance API konfigürasyonu yüklendi")
except ImportError:
    print("⚠️ binance_config.py bulunamadı - halka açık veriler kullanılacak")
    BINANCE_API_KEY = None
    BINANCE_API_SECRET = None

class CryptoTradingBot:
    """Kripto para trading bot sınıfı"""
    
    def __init__(self, api_key: str = None, api_secret: str = None):
        # Binance API ayarları
        self.base_url = "https://api.binance.com/api/v3"
        self.api_key = api_key
        self.api_secret = api_secret
        
        # API anahtarları kontrolü
        if api_key and api_secret:
            print("🔑 Binance API anahtarları yüklendi - GERÇEK VERİ MODU")
            self.headers = {
                'X-MBX-APIKEY': api_key
            }
        else:
            print("📊 Binance halka açık veriler kullanılıyor - GÜVENLİ OKUMA MODU")
            self.headers = {}
        
        # Popüler kripto paralar
        self.crypto_symbols = [
            "BTCUSDT", "ETHUSDT", "BNBUSDT", "XRPUSDT", "ADAUSDT",
            "SOLUSDT", "DOTUSDT", "DOGEUSDT", "AVAXUSDT", "SHIBUSDT",
            "MATICUSDT", "LTCUSDT", "ATOMUSDT", "LINKUSDT", "UNIUSDT",
            "ETCUSDT", "XLMUSDT", "BCHUSDT", "FILUSDT", "TRXUSDT",
            "VETUSDT", "ICPUSDT", "FTMUSDT", "HBARUSDT", "NEARUSDT"
        ]
        
        # Trading parametreleri
        self.min_profit_threshold = 0.02  # %2 minimum kâr hedefi
        self.stop_loss_threshold = 0.015  # %1.5 stop-loss
        self.volume_threshold = 1000000   # Minimum işlem hacmi
        
    def get_crypto_data(self, symbol: str, interval: str = "1m", limit: int = 100) -> Optional[pd.DataFrame]:
        """Binance API'den gerçek kripto para verilerini alır"""
        try:
            # Gerçek Binance API endpoint'i
            url = f"{self.base_url}/klines"
            params = {
                'symbol': symbol,
                'interval': interval,
                'limit': limit
            }
            
            print(f"📡 {symbol} için gerçek piyasa verisi alınıyor...")
            response = requests.get(url, params=params, headers=self.headers, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                
                if not data:
                    print(f"❌ {symbol} için veri bulunamadı")
                    return None
                
                df = pd.DataFrame(data, columns=[
                    'timestamp', 'open', 'high', 'low', 'close', 'volume',
                    'close_time', 'quote_asset_volume', 'number_of_trades',
                    'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'
                ])
                
                # Veri tiplerini dönüştür
                numeric_columns = ['open', 'high', 'low', 'close', 'volume']
                for col in numeric_columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
                
                df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
                df.set_index('timestamp', inplace=True)
                
                # Veri kalitesi kontrolü
                if df[numeric_columns].isnull().any().any():
                    print(f"⚠️ {symbol} verisinde eksik değerler var")
                    df = df.dropna()
                
                print(f"✅ {symbol} - {len(df)} adet gerçek veri noktası alındı")
                return df[numeric_columns]
            else:
                print(f"❌ {symbol} API hatası: {response.status_code} - {response.text}")
                return None
                
        except requests.exceptions.Timeout:
            print(f"⏱️ {symbol} zaman aşımı - API yanıt vermiyor")
            return None
        except requests.exceptions.ConnectionError:
            print(f"🌐 {symbol} bağlantı hatası - İnternet bağlantınızı kontrol edin")
            return None
        except Exception as e:
            print(f"❌ {symbol} beklenmeyen hata: {e}")
            return None
    
    def calculate_technical_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Teknik göstergeleri hesaplar"""
        try:
            # RSI hesaplama
            delta = df['close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            df['rsi'] = 100 - (100 / (1 + rs))
            
            # Moving Averages
            df['sma_9'] = df['close'].rolling(window=9).mean()
            df['sma_21'] = df['close'].rolling(window=21).mean()
            df['ema_12'] = df['close'].ewm(span=12).mean()
            df['ema_26'] = df['close'].ewm(span=26).mean()
            
            # MACD
            df['macd'] = df['ema_12'] - df['ema_26']
            df['macd_signal'] = df['macd'].ewm(span=9).mean()
            df['macd_histogram'] = df['macd'] - df['macd_signal']
            
            # Bollinger Bands
            df['bb_middle'] = df['close'].rolling(window=20).mean()
            bb_std = df['close'].rolling(window=20).std()
            df['bb_upper'] = df['bb_middle'] + (bb_std * 2)
            df['bb_lower'] = df['bb_middle'] - (bb_std * 2)
            
            # Volume indicators
            df['volume_sma'] = df['volume'].rolling(window=20).mean()
            df['volume_ratio'] = df['volume'] / df['volume_sma']
            
            # Momentum
            df['momentum'] = df['close'] / df['close'].shift(10) - 1
            
            # Volatilite
            df['volatility'] = df['close'].rolling(window=20).std() / df['close'].rolling(window=20).mean()
            
            return df
            
        except Exception as e:
            print(f"❌ Teknik gösterge hesaplama hatası: {e}")
            return df
    
    def generate_trading_signal(self, df: pd.DataFrame, symbol: str) -> Dict:
        """Trading sinyali oluşturur"""
        try:
            if df is None or len(df) < 30:
                return {"signal": "HOLD", "confidence": 0, "reason": "Yetersiz veri"}
            
            latest = df.iloc[-1]
            prev = df.iloc[-2]
            
            current_price = latest['close']
            volume_ratio = latest.get('volume_ratio', 1)
            rsi = latest.get('rsi', 50)
            macd = latest.get('macd', 0)
            macd_signal = latest.get('macd_signal', 0)
            
            # Sinyal puanları
            buy_score = 0
            sell_score = 0
            reasons = []
            
            # RSI analizi
            if rsi < 30:
                buy_score += 2
                reasons.append("RSI aşırı satım bölgesinde")
            elif rsi > 70:
                sell_score += 2
                reasons.append("RSI aşırı alım bölgesinde")
            
            # MACD analizi
            if macd > macd_signal and prev['macd'] <= prev['macd_signal']:
                buy_score += 3
                reasons.append("MACD yukarı kırılım")
            elif macd < macd_signal and prev['macd'] >= prev['macd_signal']:
                sell_score += 3
                reasons.append("MACD aşağı kırılım")
            
            # Moving Average analizi
            if latest['close'] > latest['sma_9'] > latest['sma_21']:
                buy_score += 2
                reasons.append("Fiyat MA üstünde, yükseliş trendi")
            elif latest['close'] < latest['sma_9'] < latest['sma_21']:
                sell_score += 2
                reasons.append("Fiyat MA altında, düşüş trendi")
            
            # Bollinger Bands analizi
            if latest['close'] < latest['bb_lower']:
                buy_score += 2
                reasons.append("Bollinger alt bandı altında")
            elif latest['close'] > latest['bb_upper']:
                sell_score += 1
                reasons.append("Bollinger üst bandı üstünde")
            
            # Volume analizi
            if volume_ratio > 1.5:
                if buy_score > sell_score:
                    buy_score += 1
                    reasons.append("Yüksek hacim alış destekli")
                else:
                    sell_score += 1
                    reasons.append("Yüksek hacim satış destekli")
            
            # Momentum analizi
            momentum = latest.get('momentum', 0)
            if momentum > 0.02:
                buy_score += 1
                reasons.append("Pozitif momentum")
            elif momentum < -0.02:
                sell_score += 1
                reasons.append("Negatif momentum")
            
            # Sinyal belirleme
            total_score = buy_score + sell_score
            if total_score == 0:
                signal = "HOLD"
                confidence = 0
            elif buy_score > sell_score:
                signal = "BUY"
                confidence = min(buy_score / 8, 0.95)  # Max %95 güven
            else:
                signal = "SELL"
                confidence = min(sell_score / 8, 0.95)
            
            # Hedef fiyat ve stop-loss hesaplama
            if signal == "BUY":
                target_price = current_price * (1 + self.min_profit_threshold)
                stop_loss = current_price * (1 - self.stop_loss_threshold)
            elif signal == "SELL":
                target_price = current_price * (1 - self.min_profit_threshold)
                stop_loss = current_price * (1 + self.stop_loss_threshold)
            else:
                target_price = current_price
                stop_loss = current_price
            
            return {
                "symbol": symbol,
                "signal": signal,
                "confidence": confidence,
                "current_price": current_price,
                "target_price": target_price,
                "stop_loss": stop_loss,
                "volume_ratio": volume_ratio,
                "rsi": rsi,
                "reasons": reasons,
                "buy_score": buy_score,
                "sell_score": sell_score,
                "timestamp": datetime.now().strftime("%H:%M:%S")
            }
            
        except Exception as e:
            print(f"❌ {symbol} sinyal oluşturma hatası: {e}")
            return {"signal": "HOLD", "confidence": 0, "reason": f"Hata: {e}"}
    
    def get_instant_opportunities(self) -> List[Dict]:
        """Anlık fırsatları tarar"""
        print("🚀 KRİPTO PARA ANLIK FIRSATLAR TARAMASI")
        print("=" * 60)
        print(f"📅 Tarih: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        print("=" * 60)
        
        opportunities = []
        
        for symbol in self.crypto_symbols:
            print(f"🔍 {symbol} analiz ediliyor...")
            
            # 1 dakikalık veri al
            df = self.get_crypto_data(symbol, "1m", 100)
            
            if df is not None:
                # Teknik göstergeleri hesapla
                df = self.calculate_technical_indicators(df)
                
                # Trading sinyali oluştur
                signal = self.generate_trading_signal(df, symbol)
                
                if signal['confidence'] > 0.5:  # Sadece güvenli sinyaller
                    opportunities.append(signal)
                    self.display_trading_signal(signal)
            else:
                print(f"❌ {symbol} veri alınamadı")
            
            time.sleep(0.1)  # API limitlerini aşmamak için
        
        return opportunities
    
    def display_trading_signal(self, signal: Dict):
        """Trading sinyalini gösterir"""
        symbol = signal['symbol']
        action = signal['signal']
        confidence = signal['confidence']
        current_price = signal['current_price']
        target_price = signal['target_price']
        stop_loss = signal['stop_loss']
        volume_ratio = signal.get('volume_ratio', 1)
        rsi = signal.get('rsi', 50)
        
        # Sinyal rengi
        if action == "BUY":
            color_emoji = "🟢"
            action_emoji = "📈"
        elif action == "SELL":
            color_emoji = "🔴"
            action_emoji = "📉"
        else:
            color_emoji = "🟡"
            action_emoji = "➡️"
        
        # Güven seviyesi
        if confidence > 0.8:
            confidence_text = "ÇOK GÜÇLÜ"
            confidence_emoji = "🔥"
        elif confidence > 0.6:
            confidence_text = "GÜÇLÜ"
            confidence_emoji = "💪"
        else:
            confidence_text = "ORTA"
            confidence_emoji = "📊"
        
        print(f"""
{color_emoji} **{symbol} - ANLIK SİNYAL**
{action_emoji} **{action}** - {confidence_text} (%{confidence*100:.1f} güven)

💰 **FİYAT BİLGİLERİ:**
• Şu anki fiyat: ${current_price:.6f}
• Hedef fiyat: ${target_price:.6f}
• Stop-loss: ${stop_loss:.6f}

📊 **TEKNİK DURUM:**
• RSI: {rsi:.1f}
• Hacim oranı: {volume_ratio:.1f}x

🎯 **HEMEN ŞUNU YAP:**
""")
        
        if action == "BUY":
            profit_pct = ((target_price - current_price) / current_price) * 100
            print(f"""
✅ ŞU ANDA HEMEN ALIM YAP!
• {symbol} 'den ${current_price:.6f} fiyattan al
• Hedef: ${target_price:.6f} (yaklaşık %{profit_pct:.1f} kâr)
• Stop-loss: ${stop_loss:.6f} seviyesine koy
• Sebep: {', '.join(signal.get('reasons', []))}
""")
        elif action == "SELL":
            profit_pct = ((current_price - target_price) / current_price) * 100
            print(f"""
❌ ŞU ANDA HEMEN SATIM YAP!
• {symbol} 'i ${current_price:.6f} fiyattan sat
• Hedef: ${target_price:.6f} (yaklaşık %{profit_pct:.1f} kâr)
• Stop-loss: ${stop_loss:.6f} seviyesine koy
• Sebep: {', '.join(signal.get('reasons', []))}
""")
        
        print("-" * 50)
    
    def run_continuous_monitoring(self, interval_seconds: int = 60):
        """Sürekli izleme modu"""
        print("🔄 SÜREKLİ İZLEME MODU BAŞLATILDI")
        print(f"⏰ {interval_seconds} saniyede bir tarama yapılacak")
        print("❌ Durdurmak için Ctrl+C basın")
        print("=" * 60)
        
        try:
            while True:
                opportunities = self.get_instant_opportunities()
                
                if opportunities:
                    print(f"\n🎯 TOPLAM {len(opportunities)} FIRSATT BULUNDU!")
                    
                    # En iyi fırsatı göster
                    best_opportunity = max(opportunities, key=lambda x: x['confidence'])
                    print(f"\n⭐ EN İYİ FIRSAT: {best_opportunity['symbol']} - {best_opportunity['signal']}")
                    print(f"💎 Güven: %{best_opportunity['confidence']*100:.1f}")
                else:
                    print("\n😴 Şu anda güvenli fırsat bulunamadı...")
                
                print(f"\n⏳ {interval_seconds} saniye bekleniyor...")
                time.sleep(interval_seconds)
                
        except KeyboardInterrupt:
            print("\n🛑 İzleme durduruldu.")
    
    def analyze_specific_coin(self, symbol: str):
        """Belirli bir coini detaylı analiz eder"""
        print(f"🔍 {symbol} DETAYLI ANALİZ")
        print("=" * 40)
        
        df = self.get_crypto_data(symbol, "1m", 200)
        
        if df is not None:
            df = self.calculate_technical_indicators(df)
            signal = self.generate_trading_signal(df, symbol)
            
            # Detaylı gösterim
            print(f"📊 Teknik Göstergeler:")
            print(f"• RSI: {signal.get('rsi', 'N/A'):.1f}")
            print(f"• MACD: Pozitif" if df.iloc[-1].get('macd', 0) > 0 else "• MACD: Negatif")
            print(f"• Hacim: {signal.get('volume_ratio', 1):.1f}x normal")
            print(f"• Volatilite: {df.iloc[-1].get('volatility', 0)*100:.2f}%")
            
            self.display_trading_signal(signal)
            
            # AI Yorumu ekle
            self.generate_ai_commentary(signal, df)
        else:
            print(f"❌ {symbol} verisi alınamadı")
    
    def generate_ai_commentary(self, signal: Dict, df: pd.DataFrame):
        """AI yorumu oluşturur"""
        symbol = signal['symbol']
        coin_name = symbol.replace('USDT', '')
        action = signal['signal']
        confidence = signal['confidence']
        current_price = signal['current_price']
        target_price = signal['target_price']
        stop_loss = signal['stop_loss']
        rsi = signal.get('rsi', 50)
        volume_ratio = signal.get('volume_ratio', 1)
        reasons = signal.get('reasons', [])
        
        # Coin özelliklerine göre analiz
        coin_characteristics = {
            'BTC': {'name': 'Bitcoin', 'type': 'King Coin', 'volatility': 'Orta', 'liquidity': 'Çok Yüksek'},
            'ETH': {'name': 'Ethereum', 'type': 'Smart Contract Platform', 'volatility': 'Orta-Yüksek', 'liquidity': 'Yüksek'},
            'DOGE': {'name': 'Dogecoin', 'type': 'Meme Coin', 'volatility': 'Çok Yüksek', 'liquidity': 'Orta'},
            'BNB': {'name': 'Binance Coin', 'type': 'Exchange Token', 'volatility': 'Orta', 'liquidity': 'Yüksek'},
            'XRP': {'name': 'Ripple', 'type': 'Payment Coin', 'volatility': 'Yüksek', 'liquidity': 'Yüksek'},
            'ADA': {'name': 'Cardano', 'type': 'Smart Contract Platform', 'volatility': 'Yüksek', 'liquidity': 'Orta'},
            'SOL': {'name': 'Solana', 'type': 'High Performance Blockchain', 'volatility': 'Çok Yüksek', 'liquidity': 'Orta'},
            'DOT': {'name': 'Polkadot', 'type': 'Interoperability Platform', 'volatility': 'Yüksek', 'liquidity': 'Orta'},
            'AVAX': {'name': 'Avalanche', 'type': 'DeFi Platform', 'volatility': 'Çok Yüksek', 'liquidity': 'Orta'},
            'SHIB': {'name': 'Shiba Inu', 'type': 'Meme Coin', 'volatility': 'Aşırı Yüksek', 'liquidity': 'Düşük'},
            'MATIC': {'name': 'Polygon', 'type': 'Layer 2 Solution', 'volatility': 'Yüksek', 'liquidity': 'Orta'},
            'LTC': {'name': 'Litecoin', 'type': 'Digital Silver', 'volatility': 'Orta', 'liquidity': 'Yüksek'},
            'ATOM': {'name': 'Cosmos', 'type': 'Internet of Blockchains', 'volatility': 'Yüksek', 'liquidity': 'Orta'},
            'LINK': {'name': 'Chainlink', 'type': 'Oracle Network', 'volatility': 'Yüksek', 'liquidity': 'Orta'},
            'UNI': {'name': 'Uniswap', 'type': 'DEX Token', 'volatility': 'Yüksek', 'liquidity': 'Orta'}
        }
        
        coin_info = coin_characteristics.get(coin_name, {
            'name': coin_name, 'type': 'Cryptocurrency', 'volatility': 'Yüksek', 'liquidity': 'Orta'
        })
        
        # Teknik analiz değerlendirmesi
        technical_analysis = ""
        if rsi < 30:
            technical_analysis = "aşırı satım bölgesinde, geri dönüş potansiyeli var"
        elif rsi > 70:
            technical_analysis = "aşırı alım bölgesinde, düzeltme riski yüksek"
        elif 40 <= rsi <= 60:
            technical_analysis = "nötr bölgede, yön belirsiz"
        elif rsi < 40:
            technical_analysis = "satış baskısı altında"
        else:
            technical_analysis = "alış momentumu güçlü"
        
        # Hacim analizi
        volume_analysis = ""
        if volume_ratio > 2:
            volume_analysis = "olağanüstü yüksek hacim - güçlü hareket beklentisi"
        elif volume_ratio > 1.5:
            volume_analysis = "yüksek hacim - sinyaller güvenilir"
        elif volume_ratio < 0.5:
            volume_analysis = "düşük hacim - zayıf sinyal"
        else:
            volume_analysis = "normal hacim seviyesi"
        
        # Risk değerlendirmesi
        risk_level = ""
        if coin_info['volatility'] == 'Aşırı Yüksek':
            risk_level = "ÇOK YÜKSEK RİSK - Sadece risk sermayesi ile"
        elif coin_info['volatility'] == 'Çok Yüksek':
            risk_level = "YÜKSEK RİSK - Dikkatli pozisyon boyutu"
        elif coin_info['volatility'] == 'Yüksek':
            risk_level = "ORTA-YÜKSEK RİSK - Stop-loss şart"
        else:
            risk_level = "ORTA RİSK - Makul seçim"
        
        # Kâr potansiyeli
        profit_potential = abs((target_price - current_price) / current_price * 100)
        
        # Piyasa durumu
        if action == "BUY":
            market_sentiment = "YÜKSELME BEKLENTİSİ"
            action_recommendation = f"${current_price:.6f} seviyelerinden ALIM yapılabilir"
            strategy = f"Hedef ${target_price:.6f}, Stop-loss ${stop_loss:.6f}"
        elif action == "SELL":
            market_sentiment = "DÜŞÜŞ BEKLENTİSİ"
            action_recommendation = f"${current_price:.6f} seviyelerinden SATIM yapılabilir"
            strategy = f"Hedef ${target_price:.6f}, Stop-loss ${stop_loss:.6f}"
        else:
            market_sentiment = "BEKLEMEDİ"
            action_recommendation = "Pozisyon almak için beklemek daha uygun"
            strategy = "Net sinyal bekleyin"
        
        print(f"""
🤖 **{coin_info['name']} ({coin_name}) AI ANALİZİ**
{'='*60}

📊 **TEKNİK DURUM:**
• RSI ({rsi:.1f}): {technical_analysis}
• Hacim: {volume_analysis}
• MACD: {'Pozitif momentum' if df.iloc[-1].get('macd', 0) > 0 else 'Negatif momentum'}

💰 **FİYAT ANALİZİ:**
• Güncel: ${current_price:.6f}
• {market_sentiment}
• Beklenen hareket: %{profit_potential:.2f}

🎯 **YATIRIM STRATEJİSİ:**
• {action_recommendation}
• {strategy}
• Risk seviyesi: {risk_level}

🔍 **COIN ÖZELLİKLERİ:**
• Tür: {coin_info['type']}
• Volatilite: {coin_info['volatility']}
• Likidite: {coin_info['liquidity']}

⚠️ **RİSK UYARILARI:**
• Bu analiz Binance'den alınan gerçek piyasa verilerine dayanmaktadır
• Kripto paralar çok volatil varlıklardır
• Sadece kaybetmeyi göze alabileceğiniz para ile yatırım yapın
• Kendi araştırmanızı da yapın

📋 **SONUÇ:**
{coin_info['name']} için güven seviyesi %{confidence*100:.1f}. 
Teknik göstergeler {action.lower()} yönünde sinyal veriyor.
{', '.join(reasons) if reasons else 'Genel piyasa koşulları değerlendirilmiş.'}

💡 **TAVSİYE:** 
{'Pozisyon alınabilir ama stop-loss şart!' if confidence > 0.7 else 'Daha güçlü sinyal beklemek daha uygun.'}
""")
        print("="*60)
    
    def analyze_all_coins_with_ai(self):
        """Tüm coinler için AI yorumu yapar"""
        print("🧠 TÜM COİNLER İÇİN AI ANALIZ BAŞLADI")
        print("=" * 60)
        print(f"📅 {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        print("=" * 60)
        
        all_analyses = []
        
        for symbol in self.crypto_symbols:
            print(f"\n🔍 {symbol} AI analizi yapılıyor...")
            
            df = self.get_crypto_data(symbol, "1m", 100)
            
            if df is not None:
                df = self.calculate_technical_indicators(df)
                signal = self.generate_trading_signal(df, symbol)
                
                # Kısa AI yorumu
                coin_name = symbol.replace('USDT', '')
                action = signal['signal']
                confidence = signal['confidence']
                current_price = signal['current_price']
                rsi = signal.get('rsi', 50)
                
                if action == "BUY":
                    emoji = "🟢"
                    recommendation = "ALIM ÖNERİSİ"
                elif action == "SELL":
                    emoji = "🔴"
                    recommendation = "SATIM ÖNERİSİ"
                else:
                    emoji = "🟡"
                    recommendation = "BEKLEMEDİ"
                
                # Kısa değerlendirme
                if confidence > 0.8:
                    strength = "ÇOK GÜÇLÜ"
                elif confidence > 0.6:
                    strength = "GÜÇLÜ"
                elif confidence > 0.4:
                    strength = "ORTA"
                else:
                    strength = "ZAYIF"
                
                analysis = {
                    'symbol': symbol,
                    'coin': coin_name,
                    'action': action,
                    'confidence': confidence,
                    'price': current_price,
                    'rsi': rsi,
                    'emoji': emoji,
                    'recommendation': recommendation,
                    'strength': strength
                }
                
                all_analyses.append(analysis)
                
                print(f"{emoji} {coin_name}: {recommendation} - {strength} (%{confidence*100:.1f})")
                
            else:
                print(f"❌ {symbol} veri alınamadı")
            
            time.sleep(0.2)  # API limitlerini aşmamak için
        
        # Özet rapor
        self.generate_summary_ai_report(all_analyses)
    
    def generate_summary_ai_report(self, analyses: List[Dict]):
        """AI analiz özet raporu"""
        if not analyses:
            print("❌ Hiçbir analiz yapılamadı!")
            return
        
        print(f"\n{'='*60}")
        print("🎯 AI ANALIZ ÖZET RAPORU")
        print(f"{'='*60}")
        
        # İstatistikler
        buy_signals = [a for a in analyses if a['action'] == 'BUY']
        sell_signals = [a for a in analyses if a['action'] == 'SELL']
        hold_signals = [a for a in analyses if a['action'] == 'HOLD']
        
        strong_signals = [a for a in analyses if a['confidence'] > 0.7]
        
        print(f"📊 **GENEL İSTATİSTİKLER:**")
        print(f"• Toplam analiz edilen: {len(analyses)}")
        print(f"• 🟢 Alım önerisi: {len(buy_signals)}")
        print(f"• 🔴 Satım önerisi: {len(sell_signals)}")
        print(f"• 🟡 Beklemede: {len(hold_signals)}")
        print(f"• 💪 Güçlü sinyal: {len(strong_signals)}")
        
        # En iyi fırsatlar
        if strong_signals:
            print(f"\n🚀 **EN İYİ FIRSATLAR:**")
            strong_signals.sort(key=lambda x: x['confidence'], reverse=True)
            
            for i, signal in enumerate(strong_signals[:5], 1):
                profit_indicator = ""
                if signal['action'] == 'BUY' and signal['rsi'] < 40:
                    profit_indicator = " (Dip alım fırsatı!)"
                elif signal['action'] == 'SELL' and signal['rsi'] > 60:
                    profit_indicator = " (Kar realizasyon zamanı!)"
                
                print(f"{i}. {signal['emoji']} **{signal['coin']}** - {signal['recommendation']}")
                print(f"   Güven: %{signal['confidence']*100:.1f} | RSI: {signal['rsi']:.1f} | ${signal['price']:.6f}{profit_indicator}")
        
        # Piyasa durumu
        if len(buy_signals) > len(sell_signals):
            market_sentiment = "🟢 POZITIF"
            advice = "Genel olarak alım fırsatları daha fazla"
        elif len(sell_signals) > len(buy_signals):
            market_sentiment = "🔴 NEGATIF"
            advice = "Genel olarak satım sinyalleri daha fazla"
        else:
            market_sentiment = "🟡 NÖTR"
            advice = "Piyasa kararsız, dikkatli olun"
        
        print(f"\n📈 **PİYASA DURUMU:** {market_sentiment}")
        print(f"💡 **AI TAVSİYESİ:** {advice}")
        
        # Risk uyarısı
        print(f"\n⚠️ **GENEL RİSK UYARILARI:**")
        print("• Bu analizler Binance'den alınan gerçek piyasa verilerine dayanmaktadır")
        print("• Kripto para piyasası 7/24 açık ve çok volatildir")
        print("• Sadece kaybetmeyi göze alabileceğiniz para ile yatırım yapın")
        print("• Her zaman stop-loss kullanın")
        print("• Kendi araştırmanızı da yapın (DYOR)")
        
        print(f"{'='*60}")
        print(f"🕒 Analiz tamamlandı: {datetime.now().strftime('%H:%M:%S')}")
        print(f"{'='*60}")

def main():
    """Ana fonksiyon"""
    print("🔐 BİNANCE API AYARLARI")
    print("=" * 50)
    print("1️⃣ Konfigürasyon dosyasından yükle")
    print("2️⃣ Manuel API anahtarı gir")
    print("3️⃣ API anahtarı olmadan devam et (halka açık veriler)")
    print("=" * 50)
    
    api_mode = input("Seçiminizi yapın (1-3): ").strip()
    
    if api_mode == "1":
        # Konfigürasyon dosyasından yükle
        if BINANCE_API_KEY and BINANCE_API_SECRET and BINANCE_API_KEY != "your_api_key_here":
            bot = CryptoTradingBot(BINANCE_API_KEY, BINANCE_API_SECRET)
        else:
            print("❌ Konfigürasyon dosyasında geçerli API anahtarları bulunamadı")
            print("📝 binance_config.py dosyasını düzenleyip API anahtarlarınızı girin")
            bot = CryptoTradingBot()
    
    elif api_mode == "2":
        print("\n🔑 Binance API Anahtarlarını Girin:")
        print("📋 API anahtarınızı almak için:")
        print("   1. Binance.com > Profil > API Management")
        print("   2. Create API > System Generated")
        print("   3. Spot & Margin Trading aktif edin")
        api_key = input("\nAPI Key: ").strip()
        api_secret = input("API Secret: ").strip()
        
        if api_key and api_secret:
            bot = CryptoTradingBot(api_key, api_secret)
        else:
            print("❌ API anahtarları girilmedi, halka açık verilerle devam edilecek")
            bot = CryptoTradingBot()
    else:
        print("📊 Halka açık verilerle devam ediliyor...")
        bot = CryptoTradingBot()
    
    print("\n🤖 KRİPTO TRADING BOT BAŞLATILDI")
    print("=" * 50)
    print("1️⃣ Tek seferlik tarama")
    print("2️⃣ Sürekli izleme (60 saniye)")
    print("3️⃣ Belirli coin analizi")
    print("4️⃣ Hızlı 5 dakika tarama")
    print("5️⃣ Tüm coinler için AI yorumu")
    print("6️⃣ Coin seç ve yorumla")
    print("=" * 50)
    
    try:
        choice = input("Seçiminizi yapın (1-6): ").strip()
        
        if choice == "1":
            bot.get_instant_opportunities()
            
        elif choice == "2":
            bot.run_continuous_monitoring(60)
            
        elif choice == "3":
            coin = input("Hangi coin? (örn: BTCUSDT): ").strip().upper()
            if not coin.endswith("USDT"):
                coin += "USDT"
            bot.analyze_specific_coin(coin)
            
        elif choice == "4":
            print("🚀 5 DAKİKA HIZLI TARAMA!")
            for i in range(5):
                print(f"\n🔄 Tarama {i+1}/5")
                opportunities = bot.get_instant_opportunities()
                if opportunities:
                    print(f"✅ {len(opportunities)} fırsat bulundu!")
                time.sleep(60)
                
        elif choice == "5":
            print("🧠 TÜM COİNLER İÇİN AI YORUMU")
            bot.analyze_all_coins_with_ai()
            
        elif choice == "6":
            print("\n📋 Mevcut Coinler:")
            for i, symbol in enumerate(bot.crypto_symbols, 1):
                coin_name = symbol.replace('USDT', '')
                print(f"{i:2d}. {coin_name} ({symbol})")
            
            try:
                selection = int(input(f"\nHangi coini seçiyorsunuz (1-{len(bot.crypto_symbols)}): "))
                if 1 <= selection <= len(bot.crypto_symbols):
                    selected_symbol = bot.crypto_symbols[selection - 1]
                    print(f"\n🔍 {selected_symbol} seçildi!")
                    bot.analyze_specific_coin(selected_symbol)
                else:
                    print("❌ Geçersiz seçim!")
            except ValueError:
                print("❌ Lütfen geçerli bir sayı girin!")
                
        else:
            print("❌ Geçersiz seçim!")
            
    except KeyboardInterrupt:
        print("\n👋 Bot durduruldu!")
    except Exception as e:
        print(f"❌ Hata: {e}")

if __name__ == "__main__":
    main()
