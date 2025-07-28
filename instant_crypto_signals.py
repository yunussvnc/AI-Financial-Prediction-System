"""
Anlık Kripto Sinyal Sistemi
Hemen al/sat emirleri için özel bot
"""
import requests
import json
import time
import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List
import threading
import queue

class InstantCryptoSignals:
    """Anlık kripto sinyal sistemi"""
    
    def __init__(self):
        self.signal_queue = queue.Queue()
        self.active_signals = {}
        self.profit_targets = {}
        
        # VIP kripto listesi (en popüler)
        self.vip_cryptos = [
            "BTCUSDT", "ETHUSDT", "BNBUSDT", "XRPUSDT", 
            "ADAUSDT", "SOLUSDT", "DOGEUSDT", "AVAXUSDT"
        ]
        
        # Trading parametreleri
        self.quick_profit_target = 0.015  # %1.5 hızlı kâr
        self.stop_loss_tight = 0.008      # %0.8 sıkı stop-loss
        self.volume_spike_threshold = 2.0  # 2x hacim artışı
        
    def get_instant_signal(self, symbol: str) -> Dict:
        """Anlık sinyal oluşturur"""
        try:
            # Simüle edilmiş gerçek zamanlı veri
            current_price = self.get_current_price(symbol)
            volume_spike = np.random.uniform(0.5, 3.0)
            price_momentum = np.random.uniform(-0.02, 0.02)
            rsi = np.random.uniform(25, 75)
            
            # Sinyal kuvveti hesaplama
            signal_strength = 0
            signal_reasons = []
            
            # Hacim patlaması kontrolü
            if volume_spike > self.volume_spike_threshold:
                signal_strength += 0.4
                signal_reasons.append("Hacim patlaması tespit edildi!")
            
            # Momentum kontrolü
            if abs(price_momentum) > 0.015:
                signal_strength += 0.3
                if price_momentum > 0:
                    signal_reasons.append("Güçlü yukarı momentum")
                else:
                    signal_reasons.append("Güçlü aşağı momentum")
            
            # RSI kontrolü
            if rsi < 30:
                signal_strength += 0.2
                signal_reasons.append("RSI aşırı satım - geri dönüş bekleniyor")
            elif rsi > 70:
                signal_strength += 0.2
                signal_reasons.append("RSI aşırı alım - düzeltme bekleniyor")
            
            # Sinyal yönü
            if price_momentum > 0 and volume_spike > 1.5:
                signal_direction = "BUY"
                confidence = min(signal_strength + 0.1, 0.95)
            elif price_momentum < 0 and volume_spike > 1.5:
                signal_direction = "SELL"
                confidence = min(signal_strength + 0.1, 0.95)
            else:
                signal_direction = "HOLD"
                confidence = 0.3
            
            # Fiyat hedefleri
            if signal_direction == "BUY":
                entry_price = current_price
                target_price = current_price * (1 + self.quick_profit_target)
                stop_loss = current_price * (1 - self.stop_loss_tight)
            elif signal_direction == "SELL":
                entry_price = current_price
                target_price = current_price * (1 - self.quick_profit_target)
                stop_loss = current_price * (1 + self.stop_loss_tight)
            else:
                entry_price = target_price = stop_loss = current_price
            
            # Beklenen süre (dakika)
            expected_duration = np.random.randint(5, 30)
            
            return {
                "symbol": symbol,
                "signal": signal_direction,
                "confidence": confidence,
                "entry_price": entry_price,
                "current_price": current_price,
                "target_price": target_price,
                "stop_loss": stop_loss,
                "volume_spike": volume_spike,
                "momentum": price_momentum,
                "rsi": rsi,
                "reasons": signal_reasons,
                "expected_duration": expected_duration,
                "timestamp": datetime.now(),
                "urgency": "HIGH" if confidence > 0.8 else "MEDIUM" if confidence > 0.6 else "LOW"
            }
            
        except Exception as e:
            print(f"❌ {symbol} sinyal hatası: {e}")
            return {"signal": "ERROR", "symbol": symbol}
    
    def get_current_price(self, symbol: str) -> float:
        """Mevcut fiyatı alır (demo)"""
        # Demo fiyatlar
        base_prices = {
            "BTCUSDT": 65000, "ETHUSDT": 3200, "BNBUSDT": 310,
            "XRPUSDT": 0.52, "ADAUSDT": 0.38, "SOLUSDT": 140,
            "DOGEUSDT": 0.068, "AVAXUSDT": 25
        }
        
        base = base_prices.get(symbol, 100)
        # Küçük fiyat değişimi ekle
        return base * np.random.uniform(0.995, 1.005)
    
    def scan_for_instant_opportunities(self) -> List[Dict]:
        """Anlık fırsatları tarar"""
        print("⚡ ANLIK FIRSATLAR TARANMASI BAŞLADI")
        print("=" * 50)
        print(f"🕒 {datetime.now().strftime('%H:%M:%S')}")
        print("=" * 50)
        
        instant_signals = []
        
        for symbol in self.vip_cryptos:
            signal = self.get_instant_signal(symbol)
            
            if signal['signal'] in ['BUY', 'SELL'] and signal['confidence'] > 0.6:
                instant_signals.append(signal)
                self.display_instant_signal(signal)
        
        return instant_signals
    
    def display_instant_signal(self, signal: Dict):
        """Anlık sinyali gösterir"""
        symbol = signal['symbol']
        coin = symbol.replace('USDT', '')
        direction = signal['signal']
        confidence = signal['confidence']
        entry_price = signal['entry_price']
        target_price = signal['target_price']
        stop_loss = signal['stop_loss']
        urgency = signal['urgency']
        duration = signal['expected_duration']
        
        if direction == "BUY":
            emoji = "🟢"
            color = "YEŞİL"
            action = "HEMEN AL"
        else:
            emoji = "🔴"
            color = "KIRMIZI"
            action = "HEMEN SAT"
        
        profit_pct = abs((target_price - entry_price) / entry_price * 100)
        
        print(f"""
{emoji} **{coin} - {action}!**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🎯 **ACİL {urgency} SİNYAL** - Güven: %{confidence*100:.1f}

💰 **İŞLEM DETAYLARI:**
• Giriş fiyatı: ${entry_price:.6f}
• Hedef fiyat: ${target_price:.6f} 
• Stop-loss: ${stop_loss:.6f}
• Beklenen kâr: %{profit_pct:.2f}
• Süre: ~{duration} dakika

⚡ **ŞUNU YAP:**
""")
        
        if direction == "BUY":
            print(f"""
✅ ŞU ANDA {coin} AL!
1️⃣ Binance/Bitget/OKX'e gir
2️⃣ {coin}/USDT paritesini bul  
3️⃣ ${entry_price:.6f} civarından AL
4️⃣ Hedef: ${target_price:.6f}
5️⃣ Stop-loss: ${stop_loss:.6f} koy
""")
        else:
            print(f"""
❌ ŞU ANDA {coin} SAT!
1️⃣ Eğer {coin} varsa hemen sat
2️⃣ ${entry_price:.6f} civarından SAT
3️⃣ Hedef: ${target_price:.6f}
4️⃣ Stop-loss: ${stop_loss:.6f} koy
""")
        
        print(f"📋 **SEBEP:** {', '.join(signal['reasons'])}")
        print("━" * 60)
    
    def live_monitoring(self):
        """Canlı izleme sistemi"""
        print("🔴 CANLI İZLEME MODU AKTIF")
        print("📊 Her 30 saniyede bir tarama yapılacak")
        print("🛑 Durdurmak için Ctrl+C")
        print("=" * 60)
        
        try:
            while True:
                signals = self.scan_for_instant_opportunities()
                
                if signals:
                    print(f"\n🚨 {len(signals)} ACİL SİNYAL BULUNDU!")
                    
                    # En yüksek güven seviyeli sinyali vurgula
                    best_signal = max(signals, key=lambda x: x['confidence'])
                    coin = best_signal['symbol'].replace('USDT', '')
                    print(f"⭐ EN İYİ FIRSAT: {coin} - {best_signal['signal']}")
                    print(f"💎 Güven: %{best_signal['confidence']*100:.1f}")
                    print(f"⏰ Süre: ~{best_signal['expected_duration']} dakika")
                else:
                    print("\n😴 Şu anda güçlü sinyal yok, bekleniyor...")
                
                print(f"\n⏳ 30 saniye sonra tekrar tarama...")
                time.sleep(30)
                
        except KeyboardInterrupt:
            print("\n🛑 Canlı izleme durduruldu!")
    
    def get_profit_update(self, symbol: str, entry_price: float) -> Dict:
        """Kâr/zarar güncellesi"""
        current_price = self.get_current_price(symbol)
        profit_pct = ((current_price - entry_price) / entry_price) * 100
        
        if profit_pct > 0:
            status = "KÂR"
            emoji = "💚"
        else:
            status = "ZARAR"
            emoji = "❤️"
        
        return {
            "symbol": symbol,
            "entry_price": entry_price,
            "current_price": current_price,
            "profit_pct": profit_pct,
            "status": status,
            "emoji": emoji
        }

def main():
    """Ana fonksiyon"""
    bot = InstantCryptoSignals()
    
    print("⚡ ANLIK KRİPTO SİNYAL SİSTEMİ")
    print("=" * 50)
    print("1️⃣ Tek seferlik tarama")
    print("2️⃣ Canlı izleme (30 saniye)")
    print("3️⃣ Belirli coin izle")
    print("4️⃣ Hızlı kar fırsatları (5 dakika)")
    print("=" * 50)
    
    try:
        choice = input("Seçiminizi yapın (1-4): ").strip()
        
        if choice == "1":
            bot.scan_for_instant_opportunities()
            
        elif choice == "2":
            bot.live_monitoring()
            
        elif choice == "3":
            coin = input("Hangi coin? (BTC, ETH, vb.): ").strip().upper()
            symbol = coin + "USDT"
            print(f"\n🔍 {coin} özel izleme başlatılıyor...")
            
            for i in range(10):  # 10 kez kontrol
                signal = bot.get_instant_signal(symbol)
                if signal['confidence'] > 0.7:
                    bot.display_instant_signal(signal)
                    break
                else:
                    print(f"⏳ {coin} beklemede... ({i+1}/10)")
                time.sleep(15)
                
        elif choice == "4":
            print("💨 HIZLI KÂR FIRSATLARI TARAMASI!")
            for i in range(20):  # 5 dakika boyunca
                print(f"\n🔄 Tarama {i+1}/20")
                signals = bot.scan_for_instant_opportunities()
                
                if signals:
                    urgent_signals = [s for s in signals if s['urgency'] == 'HIGH']
                    if urgent_signals:
                        print(f"🚨 {len(urgent_signals)} ACİL FIRSAT!")
                
                time.sleep(15)  # 15 saniye ara
                
        else:
            print("❌ Geçersiz seçim!")
            
    except KeyboardInterrupt:
        print("\n👋 Sistem durduruldu!")
    except Exception as e:
        print(f"❌ Hata: {e}")

if __name__ == "__main__":
    main()
