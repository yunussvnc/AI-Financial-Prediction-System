"""
Telegram Bot Webhook Temizleme
"""

import requests
from config.telegram_config import TELEGRAM_BOT_TOKEN

def delete_webhook():
    """Bot webhook'unu sil"""
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/deleteWebhook"
    
    try:
        response = requests.post(url, timeout=10)
        result = response.json()
        
        if result.get("ok"):
            print("✅ Webhook başarıyla silindi!")
            return True
        else:
            print(f"❌ Webhook silme hatası: {result.get('description', 'Hata')}")
            return False
            
    except Exception as e:
        print(f"❌ HTTP hatası: {e}")
        return False

def get_webhook_info():
    """Webhook bilgilerini al"""
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getWebhookInfo"
    
    try:
        response = requests.get(url, timeout=10)
        result = response.json()
        
        if result.get("ok"):
            info = result.get("result", {})
            print(f"📡 Webhook URL: {info.get('url', 'Yok')}")
            print(f"📊 Bekleyen güncellemeler: {info.get('pending_update_count', 0)}")
            return info
        else:
            print(f"❌ Webhook bilgisi alınamadı: {result.get('description', 'Hata')}")
            return {}
            
    except Exception as e:
        print(f"❌ HTTP hatası: {e}")
        return {}

if __name__ == "__main__":
    print("🚀 Telegram Webhook Temizleme")
    print("=" * 40)
    
    print("📡 Mevcut webhook bilgileri:")
    get_webhook_info()
    
    print("\n🗑️ Webhook siliniyor...")
    delete_webhook()
    
    print("\n📡 Güncellenmiş webhook bilgileri:")
    get_webhook_info()
    
    print("\n✅ İşlem tamamlandı!")
    print("💡 Artık getUpdates kullanabilirsiniz")
