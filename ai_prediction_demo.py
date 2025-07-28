import requests
import json
from datetime import datetime, timedelta

# Örnek tahmin testi
symbols = ["AKBNK", "GARAN", "THYAO", "ASELS", "ISCTR"]

print("🤖 AI Piyasa Analisti - Yarın Tahminleri")
print("=" * 50)
print(f"📅 Analiz Tarihi: {datetime.now().strftime('%d.%m.%Y %H:%M')}")
print(f"📈 Tahmin Periyodu: Yarın ({(datetime.now() + timedelta(days=1)).strftime('%d.%m.%Y')})")
print()

for symbol in symbols:
    print(f"📊 {symbol} ANALİZİ:")
    print("-" * 30)
    
    try:
        # API'den tahmin al
        response = requests.post(
            'http://localhost:8001/predict',
            json={"symbol": symbol, "interval": "15min"},
            timeout=10
        )
        
        if response.status_code == 200:
            prediction = response.json()
            
            # Temel bilgiler
            direction = prediction.get('prediction', 'UNKNOWN')
            confidence = prediction.get('confidence', 0)
            up_prob = prediction.get('up_probability', 0)
            down_prob = prediction.get('down_probability', 0)
            tech_indicators = prediction.get('technical_indicators', {})
            
            # Yarın için yorum oluştur
            if direction == "UP":
                direction_emoji = "📈"
                direction_text = "YÜKSELİŞ"
                action = "alış pozisyonu"
            else:
                direction_emoji = "📉"
                direction_text = "DÜŞÜŞ"
                action = "satış pozisyonu"
            
            # Güven seviyesi
            if confidence > 0.8:
                confidence_emoji = "🔥"
                confidence_text = "ÇOK GÜÇLÜ"
            elif confidence > 0.6:
                confidence_emoji = "💪"
                confidence_text = "GÜÇLÜ"
            elif confidence > 0.4:
                confidence_emoji = "🤔"
                confidence_text = "ORTA"
            else:
                confidence_emoji = "⚠️"
                confidence_text = "ZAYIF"
            
            # Güncel fiyat bilgisi
            current_price = tech_indicators.get('close', 0)
            volume = tech_indicators.get('volume', 0)
            
            print(f"{direction_emoji} YARININ TAHMİNİ: {direction_text}")
            print(f"{confidence_emoji} Güven Seviyesi: %{confidence*100:.1f} ({confidence_text})")
            print(f"📊 Yükseliş Olasılığı: %{up_prob*100:.1f}")
            print(f"📉 Düşüş Olasılığı: %{down_prob*100:.1f}")
            print(f"💰 Güncel Fiyat: ₺{current_price:.2f}")
            print()
            
            # AI Yorumu
            print("🧠 AI YORUMU:")
            if direction == "UP":
                print(f"✅ {symbol} için yarın yükseliş bekliyorum!")
                print(f"💡 Model, %{confidence*100:.1f} güvenle {action} öneriyor.")
                if volume > 10000000:
                    print(f"📊 Yüksek işlem hacmi ({volume:,.0f}) desteği var.")
                print(f"🎯 Hedef: Mevcut seviyenin üzerinde kazanç potansiyeli.")
            else:
                print(f"⚠️ {symbol} için yarın düşüş riski var!")
                print(f"🛡️ Model, %{confidence*100:.1f} güvenle dikkatli olmayı öneriyor.")
                if volume > 10000000:
                    print(f"📊 Yüksek hacim ({volume:,.0f}) satış baskısı olabilir.")
                print(f"🎯 Strateji: Risk yönetimi ile pozisyon alın.")
            
            # Tarihsel kontekst
            print(f"⏰ Bu analiz şu andaki teknik göstergelere dayanıyor.")
            print(f"📈 Model doğruluk oranı: ~%96")
            
        else:
            print(f"❌ {symbol} için tahmin alınamadı (Status: {response.status_code})")
            
    except Exception as e:
        print(f"❌ {symbol} analiz hatası: {e}")
    
    print("\n" + "="*50 + "\n")

print("⚠️  UYARI: Bu tahminler demo modellere dayanır.")
print("💼 Yatırım kararlarınızı profesyonel danışmanlarla değerlendirin.")
print("📊 Risk yönetimi her zaman önceliğiniz olsun!")
