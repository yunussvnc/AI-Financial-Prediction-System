"""
Basit Kripto AI Yorum Sistemi
Tüm coinler için hızlı analiz
"""
import random
import time
from datetime import datetime

class SimpleCryptoAI:
    """Basit kripto AI sistemi"""
    
    def __init__(self):
        self.crypto_list = [
            {"symbol": "BTCUSDT", "name": "Bitcoin", "type": "King Coin"},
            {"symbol": "ETHUSDT", "name": "Ethereum", "type": "Smart Contract"},
            {"symbol": "BNBUSDT", "name": "Binance Coin", "type": "Exchange Token"},
            {"symbol": "XRPUSDT", "name": "Ripple", "type": "Payment Coin"},
            {"symbol": "ADAUSDT", "name": "Cardano", "type": "Smart Contract"},
            {"symbol": "SOLUSDT", "name": "Solana", "type": "High Performance"},
            {"symbol": "DOTUSDT", "name": "Polkadot", "type": "Interoperability"},
            {"symbol": "DOGEUSDT", "name": "Dogecoin", "type": "Meme Coin"},
            {"symbol": "AVAXUSDT", "name": "Avalanche", "type": "DeFi Platform"},
            {"symbol": "SHIBUSDT", "name": "Shiba Inu", "type": "Meme Coin"},
            {"symbol": "MATICUSDT", "name": "Polygon", "type": "Layer 2"},
            {"symbol": "LTCUSDT", "name": "Litecoin", "type": "Digital Silver"},
            {"symbol": "ATOMUSDT", "name": "Cosmos", "type": "Blockchain Hub"},
            {"symbol": "LINKUSDT", "name": "Chainlink", "type": "Oracle Network"},
            {"symbol": "UNIUSDT", "name": "Uniswap", "type": "DEX Token"}
        ]
    
    def generate_ai_analysis(self, coin_data):
        """Coin için AI analizi oluşturur"""
        symbol = coin_data["symbol"]
        name = coin_data["name"]
        coin_type = coin_data["type"]
        coin_short = symbol.replace("USDT", "")
        
        # Rastgele analiz parametreleri (demo için)
        confidence = random.uniform(0.3, 0.95)
        rsi = random.uniform(25, 75)
        price = random.uniform(0.0001, 70000)
        volume_ratio = random.uniform(0.5, 3.0)
        
        # Sinyal belirleme
        if confidence > 0.7:
            if rsi < 35:
                signal = "BUY"
                emoji = "🟢"
                action = "HEMEN AL"
            elif rsi > 65:
                signal = "SELL"
                emoji = "🔴"
                action = "HEMEN SAT"
            else:
                signal = "HOLD"
                emoji = "🟡"
                action = "BEKLEMEDİ"
        else:
            signal = "HOLD"
            emoji = "🟡"
            action = "BEKLEMEDİ"
        
        # Güven seviyesi
        if confidence > 0.8:
            strength = "ÇOK GÜÇLÜ"
        elif confidence > 0.6:
            strength = "GÜÇLÜ"
        elif confidence > 0.4:
            strength = "ORTA"
        else:
            strength = "ZAYIF"
        
        # Risk seviyesi
        if coin_type in ["Meme Coin"]:
            risk = "ÇOK YÜKSEK RİSK"
        elif coin_type in ["High Performance", "DeFi Platform"]:
            risk = "YÜKSEK RİSK"
        elif coin_type in ["Smart Contract", "Layer 2"]:
            risk = "ORTA RİSK"
        else:
            risk = "DÜŞÜK RİSK"
        
        # Detaylı yorum
        analysis_details = []
        
        if rsi < 30:
            analysis_details.append("Aşırı satım bölgesinde - geri dönüş bekleniyor")
        elif rsi > 70:
            analysis_details.append("Aşırı alım bölgesinde - düzeltme riski")
        else:
            analysis_details.append("RSI nötr seviyede")
        
        if volume_ratio > 2:
            analysis_details.append("Hacim patlaması - güçlü hareket")
        elif volume_ratio > 1.5:
            analysis_details.append("Yüksek hacim - sinyal güvenilir")
        else:
            analysis_details.append("Normal hacim seviyesi")
        
        # Özel coin yorumları
        special_comments = {
            "BTC": "Piyasanın lideri, diğer coinleri etkiler",
            "ETH": "DeFi ve NFT'lerin kralı, güçlü fundamentals",
            "DOGE": "Elon Musk tweet'lerine duyarlı, meme coin",
            "SHIB": "DOGE'nin rakibi, topluluk odaklı",
            "BNB": "Binance ekosistemi güçlü",
            "ADA": "Akademik yaklaşım, yavaş gelişim",
            "SOL": "Hızlı blockchain, ETH rakibi",
            "XRP": "Bankacılık sektörü odaklı",
            "MATIC": "Ethereum'un Layer 2 çözümü",
            "LINK": "Oracle lideri, DeFi'da kritik rol"
        }
        
        special_comment = special_comments.get(coin_short, "Güçlü proje fundamentals")
        
        return {
            "symbol": symbol,
            "name": name,
            "signal": signal,
            "confidence": confidence,
            "price": price,
            "rsi": rsi,
            "emoji": emoji,
            "action": action,
            "strength": strength,
            "risk": risk,
            "details": analysis_details,
            "special": special_comment,
            "type": coin_type
        }
    
    def analyze_single_coin(self, coin_index):
        """Tek bir coin'i detaylı analiz eder"""
        if 0 <= coin_index < len(self.crypto_list):
            coin_data = self.crypto_list[coin_index]
            analysis = self.generate_ai_analysis(coin_data)
            
            print(f"""
🤖 **{analysis['name']} ({analysis['symbol'].replace('USDT', '')}) AI ANALİZİ**
{'='*60}

{analysis['emoji']} **SİNYAL:** {analysis['action']} - {analysis['strength']}
📊 **Güven Seviyesi:** %{analysis['confidence']*100:.1f}
💰 **Fiyat:** ${analysis['price']:.6f}
📈 **RSI:** {analysis['rsi']:.1f}

🔍 **TEKNİK DURUM:**
• {analysis['details'][0]}
• {analysis['details'][1]}
• Coin türü: {analysis['type']}

⚠️ **RİSK SEVİYESİ:** {analysis['risk']}

💡 **ÖZEL YORUM:**
{analysis['special']}

🎯 **YATIRIM TAVSİYESİ:**
""")
            
            if analysis['signal'] == "BUY":
                profit_target = analysis['price'] * 1.025
                stop_loss = analysis['price'] * 0.985
                print(f"""✅ ALIM ÖNERİSİ!
• Giriş: ${analysis['price']:.6f}
• Hedef: ${profit_target:.6f}
• Stop-loss: ${stop_loss:.6f}
• Beklenen kâr: %2.5""")
            elif analysis['signal'] == "SELL":
                profit_target = analysis['price'] * 0.975
                stop_loss = analysis['price'] * 1.015
                print(f"""❌ SATIM ÖNERİSİ!
• Satış: ${analysis['price']:.6f}
• Hedef: ${profit_target:.6f}
• Stop-loss: ${stop_loss:.6f}
• Beklenen kâr: %2.5""")
            else:
                print("🟡 BEKLEMEDİ - Net sinyal yok")
            
            print(f"""
📋 **SONUÇ:**
{analysis['name']} için AI analizi tamamlandı. 
{'Pozisyon alınabilir ama dikkatli ol!' if analysis['confidence'] > 0.7 else 'Daha güçlü sinyal bekle.'}

⚠️ **UYARI:** Bu demo analizi, gerçek yatırım tavsiyesi değildir!
{'='*60}""")
        else:
            print("❌ Geçersiz coin seçimi!")
    
    def analyze_all_coins(self):
        """Tüm coinler için hızlı analiz"""
        print("🧠 TÜM COİNLER İÇİN AI ANALIZ")
        print("="*50)
        print(f"📅 {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        print("="*50)
        
        all_analyses = []
        
        for coin_data in self.crypto_list:
            analysis = self.generate_ai_analysis(coin_data)
            all_analyses.append(analysis)
            
            print(f"{analysis['emoji']} {analysis['name']:12} | {analysis['action']:12} | %{analysis['confidence']*100:5.1f} | {analysis['strength']}")
        
        # Özet rapor
        buy_signals = [a for a in all_analyses if a['signal'] == 'BUY']
        sell_signals = [a for a in all_analyses if a['signal'] == 'SELL']
        strong_signals = [a for a in all_analyses if a['confidence'] > 0.7]
        
        print(f"\n📊 **ÖZET RAPOR:**")
        print(f"• 🟢 Alım önerisi: {len(buy_signals)}")
        print(f"• 🔴 Satım önerisi: {len(sell_signals)}")
        print(f"• 💪 Güçlü sinyal: {len(strong_signals)}")
        
        if strong_signals:
            print(f"\n🚀 **EN İYİ FIRSATLAR:**")
            strong_signals.sort(key=lambda x: x['confidence'], reverse=True)
            for i, signal in enumerate(strong_signals[:3], 1):
                print(f"{i}. {signal['emoji']} {signal['name']} - %{signal['confidence']*100:.1f} güven")
        
        print("="*50)
    
    def show_coin_menu(self):
        """Coin seçim menüsünü gösterir"""
        print("\n📋 **MEVCUT COİNLER:**")
        print("-"*50)
        for i, coin in enumerate(self.crypto_list, 1):
            coin_short = coin["symbol"].replace("USDT", "")
            print(f"{i:2d}. {coin_short:8} | {coin['name']:15} | {coin['type']}")
        print("-"*50)

def main():
    """Ana fonksiyon"""
    ai = SimpleCryptoAI()
    
    print("🤖 BASİT KRİPTO AI SİSTEMİ")
    print("="*40)
    print("1️⃣ Tüm coinleri analiz et")
    print("2️⃣ Belirli coin seç ve analiz et")
    print("3️⃣ Coin listesini göster")
    print("="*40)
    
    try:
        choice = input("Seçiminizi yapın (1-3): ").strip()
        
        if choice == "1":
            ai.analyze_all_coins()
            
        elif choice == "2":
            ai.show_coin_menu()
            try:
                selection = int(input(f"\nHangi coini seçiyorsunuz (1-{len(ai.crypto_list)}): "))
                ai.analyze_single_coin(selection - 1)
            except ValueError:
                print("❌ Lütfen geçerli bir sayı girin!")
                
        elif choice == "3":
            ai.show_coin_menu()
            
        else:
            print("❌ Geçersiz seçim!")
            
    except KeyboardInterrupt:
        print("\n👋 Sistem durduruldu!")
    except Exception as e:
        print(f"❌ Hata: {e}")

if __name__ == "__main__":
    main()
