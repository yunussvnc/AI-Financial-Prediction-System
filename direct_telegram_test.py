"""
Telegram Bot Mesaj Gönderme Testi
Direct HTTP API ile mesaj gönder
"""

import requests
import json
from config.telegram_config import TELEGRAM_BOT_TOKEN

def send_message_now():
    """Hemen mesaj gönder"""
    chat_id = "1397472032"  # Sizin chat ID'niz
    
    message = """
🎉 **TELEGRAM BOT TEST**

✅ Bot: @Trendd_sinyalll_bot AKTIF!
🤖 Token: Çalışıyor
📱 Chat ID: 1397472032

🔥 **Sistem Durumu:**
• Trend tarayıcı: Her 2 dakikada çalışıyor
• 150+ hisse ve coin izleniyor
• AI analiz: Her 15 dakikada

⚡ **Test Mesajı:**
Bu mesajı alıyorsanız bot %100 çalışıyor!

📊 **Komutlar:**
/start - Bot'u başlat
/status - Sistem durumu

🎯 Artık güçlü trend kırılımları tespit edildiğinde ANINDA bu chat'e bildirim gelecek!

#TestMesaji #BotAktif #TrendSistemi
    """
    
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    
    data = {
        "chat_id": chat_id,
        "text": message,
        "parse_mode": "Markdown"
    }
    
    try:
        print("📤 Mesaj gönderiliyor...")
        response = requests.post(url, json=data, timeout=10)
        result = response.json()
        
        if result.get("ok"):
            print("✅ MESAJ BAŞARIYLA GÖNDERİLDİ!")
            print(f"📱 Message ID: {result['result']['message_id']}")
            print(f"🕐 Gönderim zamanı: {result['result']['date']}")
            return True
        else:
            print(f"❌ Mesaj gönderme hatası: {result.get('description', 'Bilinmeyen hata')}")
            print(f"🔍 Hata kodu: {result.get('error_code', 'N/A')}")
            return False
            
    except Exception as e:
        print(f"❌ HTTP hatası: {e}")
        return False

def check_bot_status():
    """Bot durumunu kontrol et"""
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getMe"
    
    try:
        response = requests.get(url, timeout=10)
        result = response.json()
        
        if result.get("ok"):
            bot_info = result.get("result", {})
            print("✅ Bot Bilgileri:")
            print(f"   🤖 Ad: {bot_info.get('first_name', 'N/A')}")
            print(f"   📝 Username: @{bot_info.get('username', 'N/A')}")
            print(f"   🆔 ID: {bot_info.get('id', 'N/A')}")
            print(f"   🔗 Can join groups: {bot_info.get('can_join_groups', False)}")
            return True
        else:
            print(f"❌ Bot bilgisi alınamadı: {result.get('description', 'Hata')}")
            return False
            
    except Exception as e:
        print(f"❌ Bot kontrol hatası: {e}")
        return False

def get_chat_info():
    """Chat bilgilerini al"""
    chat_id = "1397472032"
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getChat"
    
    data = {"chat_id": chat_id}
    
    try:
        response = requests.post(url, json=data, timeout=10)
        result = response.json()
        
        if result.get("ok"):
            chat_info = result.get("result", {})
            print("✅ Chat Bilgileri:")
            print(f"   🆔 ID: {chat_info.get('id', 'N/A')}")
            print(f"   📝 Type: {chat_info.get('type', 'N/A')}")
            if 'first_name' in chat_info:
                print(f"   👤 Ad: {chat_info.get('first_name', 'N/A')}")
            if 'username' in chat_info:
                print(f"   📝 Username: @{chat_info.get('username', 'N/A')}")
            return True
        else:
            print(f"❌ Chat bilgisi alınamadı: {result.get('description', 'Hata')}")
            return False
            
    except Exception as e:
        print(f"❌ Chat kontrol hatası: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Telegram Bot Direct Test")
    print("=" * 50)
    
    # 1. Bot durumunu kontrol et
    print("1️⃣ Bot durumu kontrol ediliyor...")
    if not check_bot_status():
        print("❌ Bot çalışmıyor, çıkılıyor...")
        exit()
    
    print("\n2️⃣ Chat bilgileri alınıyor...")
    get_chat_info()
    
    print("\n3️⃣ Test mesajı gönderiliyor...")
    if send_message_now():
        print("\n🎉 BAŞARILI!")
        print("📱 Telefonunuzu kontrol edin - mesaj gelmiş olmalı!")
        print("💡 Eğer mesaj gelmediyse bot'a /start yazın")
    else:
        print("\n❌ BAŞARISIZ!")
        print("🔧 Token veya chat ID kontrol edilmeli")
    
    print("\n" + "=" * 50)
    print("✅ Test tamamlandı!")
