"""
Manuel Telegram Bot Test
/start komutu için HTTP API kullanarak test
"""

import requests
import json
from config.telegram_config import TELEGRAM_BOT_TOKEN

def send_message_to_chat(chat_id: str, message: str):
    """Belirli bir chat'e mesaj gönder"""
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    
    data = {
        "chat_id": chat_id,
        "text": message,
        "parse_mode": "Markdown"
    }
    
    try:
        response = requests.post(url, json=data, timeout=10)
        result = response.json()
        
        if result.get("ok"):
            print("✅ Mesaj başarıyla gönderildi!")
            return True
        else:
            print(f"❌ Mesaj gönderme hatası: {result.get('description', 'Bilinmeyen hata')}")
            return False
            
    except Exception as e:
        print(f"❌ HTTP hatası: {e}")
        return False

def get_bot_updates():
    """Bot'a gelen mesajları al"""
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getUpdates"
    
    try:
        response = requests.get(url, timeout=10)
        result = response.json()
        
        if result.get("ok"):
            updates = result.get("result", [])
            print(f"📨 {len(updates)} güncelleme bulundu")
            
            for update in updates[-5:]:  # Son 5 mesaj
                if "message" in update:
                    msg = update["message"]
                    chat_id = msg["chat"]["id"]
                    text = msg.get("text", "")
                    user = msg["from"]["first_name"]
                    
                    print(f"💬 {user} ({chat_id}): {text}")
                    
                    # /start komutuna cevap ver
                    if text == "/start":
                        welcome_msg = f"""
🎉 Hoş geldiniz {user}!

✅ **@Trendd_sinyalll_bot Aktif!**

📈 Sisteminiz çalışıyor:
• Her 2 dakikada trend taraması
• 150+ hisse ve coin izleniyor
• Güçlü momentum tespit edildiğinde ANINDA bildirim

🔥 Chat ID: {chat_id}
⚡ Bildirimler bu chat'e gelecek!

/status - Sistem durumu görmek için
                        """
                        send_message_to_chat(chat_id, welcome_msg)
            
            return updates
        else:
            print(f"❌ Güncellemeler alınamadı: {result.get('description', 'Hata')}")
            return []
            
    except Exception as e:
        print(f"❌ Güncelleme alma hatası: {e}")
        return []

def main():
    """Ana test fonksiyonu"""
    print("🚀 Manuel Telegram Bot Test")
    print("=" * 50)
    
    # Bot bilgilerini kontrol et
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getMe"
    try:
        response = requests.get(url, timeout=10)
        result = response.json()
        
        if result.get("ok"):
            bot_info = result.get("result", {})
            print(f"✅ Bot: {bot_info.get('first_name', 'N/A')}")
            print(f"📝 Username: @{bot_info.get('username', 'N/A')}")
            print(f"🆔 ID: {bot_info.get('id', 'N/A')}")
        else:
            print("❌ Bot bilgileri alınamadı")
            return
    except Exception as e:
        print(f"❌ Bot kontrolü hatası: {e}")
        return
    
    print("\n📱 TELEFONUNUZDAN YAPIN:")
    print(f"1. @{bot_info.get('username', 'botname')} botunu bulun")
    print("2. /start yazın")
    print("3. Bu scriptte cevabı göreceksiniz")
    print("\n⏳ Mesajlar bekleniyor...")
    
    # Chat ID'nizi biliyorsanız test mesajı gönder
    chat_id = input("\n🔧 Chat ID'nizi biliyorsanız girin (yoksa ENTER): ").strip()
    if chat_id:
        test_msg = """
🧪 **TEST MESAJI**

✅ Bot çalışıyor!
📈 Trend sistemi aktif
🔔 Bildirimler bu chat'e gelecek

/start - Bot'u başlat
/status - Durum bilgisi
        """
        send_message_to_chat(chat_id, test_msg)
    
    # Son mesajları kontrol et
    print("\n📨 Son gelen mesajlar:")
    get_bot_updates()
    
    print("\n✅ Test tamamlandı!")
    print("💡 Bot'a /start yazdığınızda otomatik cevap verecek")

if __name__ == "__main__":
    main()
