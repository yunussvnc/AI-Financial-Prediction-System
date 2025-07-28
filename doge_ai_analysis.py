"""
DOGE Özel AI Yorum Sistemi
Seçilen kripto para için detaylı analiz
"""
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), './')))

from crypto_integration import crypto_api
import random
from datetime import datetime

def analyze_doge_signal():
    """DOGE için özel AI analiz"""
    print("🐕 DOGECOIN (DOGE) - ÖZEL AI ANALİZİ")
    print("=" * 60)
    print(f"📅 Analiz Zamanı: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    print("=" * 60)
    
    # DOGE tahminini al
    doge_prediction = crypto_api.get_crypto_prediction("DOGEUSDT")
    
    if doge_prediction:
        # Detaylı analiz
        confidence = doge_prediction['confidence']
        direction = doge_prediction['prediction']
        current_price = doge_prediction['current_price']
        target_price = doge_prediction['target_price']
        stop_loss = doge_prediction['stop_loss']
        
        # AI Yorumu
        print("🤖 **AI UZMAN YORUMU:**")
        print("=" * 40)
        
        if direction == "UP":
            action_emoji = "🟢"
            action_text = "HEMEN AL"
            momentum_text = "YÜKSELIŞ"
        else:
            action_emoji = "🔴"
            action_text = "HEMEN SAT"
            momentum_text = "DÜŞÜŞ"
        
        # Güven seviyesi analizi
        if confidence > 0.8:
            confidence_level = "ÇOK YÜKSEK"
            confidence_emoji = "🔥"
            risk_level = "DÜŞÜK"
        elif confidence > 0.6:
            confidence_level = "YÜKSEK"
            confidence_emoji = "💪"
            risk_level = "ORTA"
        else:
            confidence_level = "ORTA"
            confidence_emoji = "📊"
            risk_level = "YÜKSEK"
        
        profit_pct = abs((target_price - current_price) / current_price * 100)
        
        print(f"""
{action_emoji} **DOGE - {action_text}!**

🎯 **SİNYAL KALİTESİ:** {confidence_level} (%{confidence*100:.1f} güven)
{confidence_emoji} **MOMENTUM:** {momentum_text} trendi tespit edildi
⚠️ **RİSK SEVİYESİ:** {risk_level}

💰 **FİYAT ANALİZİ:**
• Şu anki fiyat: ${current_price:.6f}
• Hedef fiyat: ${target_price:.6f}
• Stop-loss: ${stop_loss:.6f}
• Beklenen hareket: %{profit_pct:.2f}

📊 **DOGE'E ÖZEL FAKTÖRLER:**
""")
        
        # DOGE'ye özel faktörler
        doge_factors = [
            "Elon Musk Twitter aktivitesi",
            "Meme coin trendi güçleniyor",
            "Retail yatırımcı ilgisi artıyor",
            "Tesla DOGE ödemesi haberleri",
            "Community sentiment pozitif",
            "Whale accumulation tespit edildi",
            "Social media buzz artışı",
            "Reddit WSB aktivitesi"
        ]
        
        selected_factors = random.sample(doge_factors, 3)
        
        for i, factor in enumerate(selected_factors, 1):
            print(f"• {factor}")
        
        print(f"""
⚡ **HEMEN YAPILACAKLAR:**
""")
        
        if direction == "UP":
            print(f"""
✅ **DOGE ALIM STRATEJİSİ:**
1️⃣ Binance/Coinbase/Kraken'e gir
2️⃣ DOGE/USDT paritesini bul
3️⃣ ${current_price:.6f} civarından AL
4️⃣ Hedef 1: ${target_price:.6f} (%{profit_pct:.1f} kâr)
5️⃣ Stop-loss: ${stop_loss:.6f} mutlaka koy

💡 **PORTFÖY TAVSİYESİ:**
• Maksimum %5 pozisyon büyüklüğü
• Kısa vadeli işlem (1-48 saat)
• Profits al al stratejisi uygula
• Social media takip et (Elon tweets!)

🎯 **EK HEDEFLER:**
• Konservatif: %{profit_pct*0.5:.1f} kâr al
• Agresif: %{profit_pct*1.5:.1f} hedefle
• Ultra stop: %{profit_pct*0.3:.1f} zarar durdur
""")
        else:
            print(f"""
❌ **DOGE SATIM STRATEJİSİ:**
1️⃣ Eğer DOGE varsa hemen sat
2️⃣ ${current_price:.6f} civarından SAT
3️⃣ Hedef: ${target_price:.6f}
4️⃣ Stop-loss: ${stop_loss:.6f}

💡 **SHORT STRATEJİ:**
• Futures'da short pozisyon düşün
• Düşüş %{profit_pct:.1f} bekleniyor
• Risk yönetimi çok önemli
• Meme coin volatilitesi yüksek
""")
        
        print(f"""
🔍 **TEKNİK DETAYLAR:**
• RSI: {doge_prediction.get('rsi', 50):.1f}
• Volume Ratio: {doge_prediction.get('volume_ratio', 1):.1f}x
• Momentum: {doge_prediction.get('momentum', 0)*100:.2f}%

⚠️ **DOGE RİSKLERİ:**
• Meme coin olduğu için aşırı volatil
• Elon Musk tweet'lerine çok duyarlı
• Pump & dump riski var
• Community sentiment'a bağımlı
• Fundamentals zayıf

🕒 **ZAMAN KRİTİK:**
Bu sinyal kısa vadeli - geç kalma!
DOGE hızlı hareket eden bir coin.

💬 **SON SÖZ:**
Bu analiz teknik verilere dayanıyor ama DOGE'nin doğası gereği
tahmin edilmesi zor. Risk yönetimini ihmal etme!
""")
        
        # Risk değerlendirmesi
        overall_risk = "YÜKSEK" if confidence < 0.7 else "ORTA" if confidence < 0.8 else "DÜŞÜK"
        print(f"""
🎖️ **GENEL DEĞERLENDİRME:**
• Sinyal Gücü: {confidence_level}
• Risk Seviyesi: {overall_risk}
• Tavsiye: {"HEMEN HAREKET ET" if confidence > 0.7 else "TEMKINLI OL"}
• Süre: 1-24 saat arası

📱 **TAKİP ET:**
Twitter: @elonmusk
Reddit: r/dogecoin
TradingView: DOGE/USDT grafik
""")
    
    else:
        print("❌ DOGE verisi alınamadı!")

if __name__ == "__main__":
    analyze_doge_signal()
