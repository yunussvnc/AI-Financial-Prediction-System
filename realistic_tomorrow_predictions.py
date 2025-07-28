"""
Gerçekçi Yarın Tahmin Sistemi
Sorumlu AI ile piyasa analizi
"""
import requests
import json
import random
from datetime import datetime, timedelta
from typing import Dict, List

class RealisticTomorrowPredictor:
    """Gerçekçi yarın tahmin sistemi"""
    
    def __init__(self):
        self.api_base_url = "http://localhost:8001"
        self.popular_stocks = ["AKBNK", "GARAN", "THYAO", "ASELS", "ISCTR", "KCHOL", "TCELL", "ARCLK"]
        
    def get_prediction(self, symbol: str) -> Dict:
        """API'den tahmin alır"""
        try:
            response = requests.post(
                f"{self.api_base_url}/predict",
                json={"symbol": symbol, "interval": "1d"},
                timeout=10
            )
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            print(f"❌ {symbol} tahmin hatası: {e}")
            return None
    
    def add_realistic_warnings(self, prediction: Dict, symbol: str) -> str:
        """Gerçekçi uyarılar ekler"""
        if not prediction:
            return f"❌ **{symbol}** için tahmin yapılamadı!"
        
        confidence = prediction.get('confidence', 0)
        direction = prediction.get('prediction', 'UNKNOWN')
        up_prob = prediction.get('up_probability', 0)
        down_prob = prediction.get('down_probability', 0)
        
        # Risk seviyesi belirleme
        if confidence > 0.8:
            risk_level = "DÜŞÜK"
            risk_emoji = "🟢"
            certainty = "Yüksek olasılık"
        elif confidence > 0.6:
            risk_level = "ORTA"
            risk_emoji = "🟡"
            certainty = "Orta olasılık"
        elif confidence > 0.4:
            risk_level = "YÜKSEK"
            risk_emoji = "🟠"
            certainty = "Düşük olasılık"
        else:
            risk_level = "ÇOK YÜKSEK"
            risk_emoji = "🔴"
            certainty = "Belirsiz"
        
        # Yön analizi
        direction_text = "YÜKSELİŞ" if direction == "UP" else "DÜŞÜŞ"
        direction_emoji = "📈" if direction == "UP" else "📉"
        prob = up_prob if direction == "UP" else down_prob
        
        # Piyasa risk faktörleri
        risk_factors = [
            "Dolar/TL kurundaki ani hareketler",
            "TCMB faiz kararları ve beklentileri", 
            "Küresel piyasa dalgalanmaları",
            "Jeopolitik gelişmeler",
            "Kurumsal kar açıklamaları",
            "Sektörel haberler ve düzenlemeler",
            "Yabancı yatırımcı davranışları",
            "Enflasyon verileri",
            "İç ve dış borç dinamikleri",
            "Seçim ve politik gelişmeler"
        ]
        
        selected_risks = random.sample(risk_factors, 3)
        
        # Stop-loss önerisi
        if direction == "UP":
            stop_loss = f"Stop-loss: Mevcut fiyatın %3-5 altı önerilir"
            target = f"Hedef: Mevcut fiyatın %2-4 üstü makul"
        else:
            stop_loss = f"Stop-loss: Mevcut fiyatın %3-5 üstü önerilir"  
            target = f"Hedef: Mevcut fiyatın %2-4 altı makul"
        
        # Ana rapor
        report = f"""
🎯 **{symbol} - YARIN TAHMİNİ**
═══════════════════════════════════

{direction_emoji} **PREDİKSİYON:** {direction_text}
{risk_emoji} **GÜVEN SEVİYESİ:** %{confidence*100:.1f} ({certainty})
📊 **{direction_text} OLASILĞI:** %{prob*100:.1f}

⚠️ **RİSK SEVİYESİ:** {risk_level}

🎲 **TEMEL RİSK FAKTÖRLERİ:**
• {selected_risks[0]}
• {selected_risks[1]} 
• {selected_risks[2]}

💰 **PARA YÖNETİMİ:**
• {stop_loss}
• {target}
• Pozisyon büyüklüğü: Portföyün max %5'i

⚖️ **YASAL UYARILAR:**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚠️ Bu bir KESİN TAHMİN DEĞİLDİR!
⚠️ Geçmiş performans gelecek getiriyi garanti etmez
⚠️ Yatırım tavsiyesi değildir
⚠️ Kendi araştırmanızı yapın ve risk alabilme kapasitinizi değerlendirin
⚠️ Sadece kaybetmeyi göze alabileceğiniz para ile yatırım yapın

📈 **SON KARAR:** 
Hiçbir model %100 doğru tahmin yapamaz. Bu analiz sadece teknik verilere dayalı bir olasılık hesaplamasıdır.
"""
        
        if confidence < 0.6:
            report += f"\n🚨 **UYARI:** Düşük güven seviyesi! Bu tahminin gerçekleşme olasılığı düşüktür."
        
        return report
    
    def analyze_tomorrow_predictions(self):
        """Yarın için tüm hisseleri analiz eder"""
        print("🔮 YARIN TAHMİN ANALİZİ BAŞLADI")
        print("=" * 60)
        print(f"📅 Analiz Tarihi: {datetime.now().strftime('%d/%m/%Y %H:%M')}")
        print(f"🎯 Hedef Tarih: {(datetime.now() + timedelta(days=1)).strftime('%d/%m/%Y')}")
        print("=" * 60)
        
        all_predictions = []
        
        for symbol in self.popular_stocks:
            print(f"\n🔍 {symbol} analiz ediliyor...")
            prediction = self.get_prediction(symbol)
            
            if prediction:
                report = self.add_realistic_warnings(prediction, symbol)
                print(report)
                all_predictions.append({
                    'symbol': symbol,
                    'prediction': prediction,
                    'report': report
                })
            else:
                print(f"❌ {symbol} için tahmin alınamadı")
        
        # Özet rapor
        self.generate_summary_report(all_predictions)
    
    def generate_summary_report(self, predictions: List[Dict]):
        """Özet rapor oluşturur"""
        if not predictions:
            print("\n❌ Hiçbir tahmin alınamadı!")
            return
        
        print("\n" + "=" * 60)
        print("📊 YARININ GENEL DEĞERLENDİRMESİ")
        print("=" * 60)
        
        up_count = 0
        down_count = 0
        high_confidence = 0
        total_confidence = 0
        
        for pred_data in predictions:
            pred = pred_data['prediction']
            if pred['prediction'] == 'UP':
                up_count += 1
            else:
                down_count += 1
            
            confidence = pred['confidence']
            total_confidence += confidence
            
            if confidence > 0.7:
                high_confidence += 1
        
        avg_confidence = total_confidence / len(predictions)
        
        print(f"📈 Yükseliş Beklentisi: {up_count} hisse")
        print(f"📉 Düşüş Beklentisi: {down_count} hisse")
        print(f"🎯 Yüksek Güvenli: {high_confidence} hisse")
        print(f"📊 Ortalama Güven: %{avg_confidence*100:.1f}")
        
        # Piyasa görünümü
        if up_count > down_count:
            market_mood = "POZITIF" if avg_confidence > 0.6 else "TEMKINLI POZITIF"
            emoji = "📈"
        elif down_count > up_count:
            market_mood = "NEGATIF" if avg_confidence > 0.6 else "TEMKINLI NEGATIF"
            emoji = "📉"
        else:
            market_mood = "KARARSIZ"
            emoji = "🤷‍♂️"
        
        print(f"\n{emoji} **GENEL PİYASA GÖRÜNÜMÜ:** {market_mood}")
        
        # Son uyarılar
        print(f"""
🚨 **HATIRLATMA:**
• Bu tahminler kesinlikle garanti değildir
• Piyasa her an değişebilir
• Risk yönetimi en önemli faktördür
• Duygusal kararlar vermekten kaçının
• Profesyonel yatırım danışmanınıza başvurun

📱 **GÜNCEL TAKİP:**
Yarın piyasa açılışında tahminleri gerçek verilerle karşılaştırın!
""")

if __name__ == "__main__":
    predictor = RealisticTomorrowPredictor()
    predictor.analyze_tomorrow_predictions()
