"""
Telegram Bot Basit Test
Bot tokeninizi test edelim
"""

import requests
import json

# Config'den token'ı import et
from config.telegram_config import TELEGRAM_BOT_TOKEN

def test_bot_token():
    """Bot token'ını test et"""
    print("🚀 Telegram Bot Test Başlıyor...")
    print("=" * 50)
    
    if not TELEGRAM_BOT_TOKEN or TELEGRAM_BOT_TOKEN == "BURAYA_TOKEN_GIRIN":
        print("❌ HATA: Bot token'ı girilmemiş!")
        return False
    
    # Bot bilgilerini al
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getMe"
    
    try:
        response = requests.get(url, timeout=10)
        result = response.json()
        
        if result.get("ok"):
            bot_info = result.get("result", {})
            print("✅ Bot token'ı BAŞARILI!")
            print(f"🤖 Bot Adı: {bot_info.get('first_name', 'N/A')}")
            print(f"📝 Kullanıcı Adı: @{bot_info.get('username', 'N/A')}")
            print(f"🆔 Bot ID: {bot_info.get('id', 'N/A')}")
            
            print("\n" + "=" * 50)
            print("📱 ŞİMDİ TELEFONINIZDAN YAPIN:")
            print("=" * 50)
            print(f"1. Telegram'da @{bot_info.get('username', 'bot_username')} botunu bulun")
            print("2. /start yazın")
            print("3. Bot size cevap verirse başarılı!")
            print("\n🔥 Sonra trend sisteminiz 24/7 bildirim gönderecek!")
            
            return True
        else:
            error_msg = result.get("description", "Bilinmeyen hata")
            print(f"❌ Bot token'ı HATALI: {error_msg}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ İnternet bağlantı hatası: {e}")
        return False
    except Exception as e:
        print(f"❌ Beklenmedik hata: {e}")
        return False

def send_test_message(chat_id: str = None):
    """Test mesajı gönder (chat ID biliyorsanız)"""
    if not chat_id:
        print("⚠️ Chat ID gerekli (bot'a /start yazdıktan sonra alabilirsiniz)")
        return False
    
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    
    test_message = f"""
🎉 BOT TEST BAŞARILI! 

🤖 Trend Bot'unuz aktif!
📈 Artık güçlü trend kırılımları tespit edildiğinde
⚡ ANINDA bildirim alacaksınız!

🔥 Sistem 7/24 piyasayı izliyor:
• 50+ Türk hissesi (BIST)
• 50+ ABD hissesi (NASDAQ/NYSE)  
• 50+ Kripto para

⏰ Tespit zamanı: {json.dumps({"timestamp": "test"}, ensure_ascii=False)}

#TrendBot #Test #Başarılı
    """
    
    data = {
        "chat_id": chat_id,
        "text": test_message,
        "parse_mode": "Markdown"
    }
    
    try:
        response = requests.post(url, json=data, timeout=10)
        result = response.json()
        
        if result.get("ok"):
            print("✅ Test mesajı başarıyla gönderildi!")
            return True
        else:
            print(f"❌ Mesaj gönderme hatası: {result.get('description', 'Bilinmeyen hata')}")
            return False
            
    except Exception as e:
        print(f"❌ Mesaj gönderme hatası: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Telegram Bot Basit Test")
    print("=" * 50)
    
    # Bot token'ını test et
    if test_bot_token():
        print("\n💡 İPUCU: Bot'a mesaj gönderdikten sonra")
        print("   sistem otomatik olarak chat ID'nizi bulacak")
        print("   ve trend bildirimleri başlayacak!")
        
        # Chat ID test (opsiyonel)
        chat_id = input("\n🔧 Chat ID'nizi biliyorsanız girin (yoksa ENTER): ").strip()
        if chat_id:
            send_test_message(chat_id)
    
    print("\n" + "=" * 50)
    print("🎯 Sonraki adım: Telefonda bot'a /start yazın!")
