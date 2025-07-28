"""
Telegram Bot Test ve Kurulum Scripti
Bu script ile bot'unuzu test edebilir ve chat ID'nizi bulabilirsiniz
"""

import asyncio
from telegram import Bot
from telegram.ext import Application, CommandHandler, MessageHandler, filters
import logging

# Config'den token'ı import et
try:
    from config.telegram_config import TELEGRAM_BOT_TOKEN
except ImportError:
    TELEGRAM_BOT_TOKEN = None

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TelegramBotSetup:
    """Telegram Bot kurulum ve test sınıfı"""
    
    def __init__(self, token: str = None):
        self.token = token or TELEGRAM_BOT_TOKEN
        self.chat_ids = set()
        
    async def setup_bot(self):
        """Bot kurulumunu yap"""
        if not self.token or self.token == "BURAYA_TOKEN_GIRIN":
            print("❌ HATA: Bot token'ı girilmemiş!")
            print("\n📋 Adımlar:")
            print("1. @BotFather'dan bot oluşturun")
            print("2. Token'ı config/telegram_config.py dosyasına girin")
            print("3. Bu scripti tekrar çalıştırın")
            return False
        
        try:
            # Bot oluştur
            application = Application.builder().token(self.token).build()
            
            # Komut handler'ları ekle
            application.add_handler(CommandHandler("start", self.start_command))
            application.add_handler(CommandHandler("test", self.test_command))
            application.add_handler(CommandHandler("subscribe", self.subscribe_command))
            application.add_handler(MessageHandler(filters.TEXT, self.handle_message))
            
            print("🤖 Bot başlatılıyor...")
            print("\n📱 TELEFONINIZDAN YAPMANIZ GEREKENLER:")
            print("1. Telegram'ı açın")
            print("2. Bot'unuzu bulun (@your_bot_name)")
            print("3. /start yazın")
            print("4. /test yazın")
            print("5. /subscribe yazın")
            print("\n🔥 Artık tüm trend bildirimlerini alacaksınız!")
            
            # Bot'u çalıştır
            await application.run_polling()
            
        except Exception as e:
            print(f"❌ Bot başlatma hatası: {e}")
            return False
    
    async def start_command(self, update, context):
        """Bot başlatma komutu"""
        chat_id = update.effective_chat.id
        user_name = update.effective_user.first_name
        
        self.chat_ids.add(chat_id)
        
        welcome_message = f"""
🎉 Hoşgeldiniz {user_name}!

🤖 **Piyasa Trend Bot'a Hoşgeldiniz!**

📈 Bu bot size şunları sağlar:
• Anlık trend kırılımları
• Güçlü momentum tespit uyarıları  
• AI destekli piyasa analizleri
• Hisse ve kripto sinyalleri

📋 **Komutlar:**
/start - Bot'u başlat
/test - Test mesajı gönder
/subscribe - Bildirimlere abone ol
/help - Yardım

💡 **Chat ID'niz:** `{chat_id}`
Bu ID otomatik kaydedildi!

🚨 Artık güçlü trendler tespit edildiğinde anında bildirim alacaksınız!
        """
        
        await update.message.reply_text(welcome_message)
        
        # Chat ID'yi kaydet
        self.save_chat_id(chat_id, user_name)
        
        print(f"✅ Yeni kullanıcı: {user_name} (Chat ID: {chat_id})")
    
    async def test_command(self, update, context):
        """Test komutu"""
        test_message = """
🧪 **TEST MESAJI** 🧪

✅ Bot çalışıyor!
📱 Bildirimler aktif!
🔔 Trend tespit sistemi hazır!

Bu bir test mesajıdır. Gerçek trendlerde aşağıdaki gibi detaylı bilgiler alacaksınız:

🚨 **ÖRNEK TREND TESPİTİ:**
📈 AAPL (US_STOCK)
💰 Fiyat: $150.25
📊 15dk Değişim: %3.45
⚡ Volume Spike: 2.8x
🎯 Momentum: 8.2/10
🤖 AI Güven: %85

Bu kadar detaylı bilgi ile hemen işlem kararınızı verebilirsiniz!
        """
        
        await update.message.reply_text(test_message)
        print(f"🧪 Test mesajı gönderildi: {update.effective_chat.id}")
    
    async def subscribe_command(self, update, context):
        """Abonelik komutu"""
        chat_id = update.effective_chat.id
        
        subscription_message = """
✅ **ABONELİK AKTİF!**

🔔 Şu bildirimleri alacaksınız:

📈 **Anlık Trend Kırılımları** (Her 2 dakikada tarama)
🤖 **AI Piyasa Analizleri** (Her 15 dakikada)
⚡ **Fiyat Uyarıları** (Her 5 dakikada)
🚀 **Kripto Sinyalleri** (Saatlik)

📊 **Taranacak Varlıklar:**
• 50+ Türk Hissesi (BIST)
• 50+ US Hissesi (NASDAQ/NYSE)  
• 50+ Kripto Para (Binance)

🔥 **TOPLAM 150+ VARLIK** sürekli izleniyor!

⚠️ Sadece güçlü momentum (>7/10) tespit edildiğinde bildirim alırsınız.
Bu sayede gereksiz spam olmaz, sadece önemli fırsatları görürsünüz!

💡 İyi kazançlar! 🎯
        """
        
        await update.message.reply_text(subscription_message)
        print(f"✅ Abonelik aktif: {chat_id}")
    
    async def handle_message(self, update, context):
        """Genel mesaj işleyici"""
        user_message = update.message.text.lower()
        
        if "merhaba" in user_message or "selam" in user_message:
            await update.message.reply_text("👋 Merhaba! /start yazarak başlayabilirsiniz.")
        elif "yardım" in user_message or "help" in user_message:
            await update.message.reply_text("📋 Komutlar: /start /test /subscribe")
        else:
            await update.message.reply_text("🤖 Komutlar için /help yazın")
    
    def save_chat_id(self, chat_id: int, username: str):
        """Chat ID'yi kaydet"""
        try:
            import json
            import os
            
            # Chat ID'leri dosyaya kaydet
            chat_file = "config/telegram_subscribers.json"
            
            if os.path.exists(chat_file):
                with open(chat_file, 'r') as f:
                    subscribers = json.load(f)
            else:
                subscribers = {}
            
            subscribers[str(chat_id)] = {
                "username": username,
                "subscribed_at": str(asyncio.get_event_loop().time()),
                "active": True
            }
            
            # Dosyayı güncelle
            os.makedirs("config", exist_ok=True)
            with open(chat_file, 'w') as f:
                json.dump(subscribers, f, indent=2)
                
            print(f"💾 Chat ID kaydedildi: {chat_id}")
            
        except Exception as e:
            print(f"❌ Chat ID kaydetme hatası: {e}")

async def main():
    """Ana fonksiyon"""
    print("🚀 Telegram Bot Kurulum Scripti")
    print("=" * 50)
    
    bot_setup = TelegramBotSetup()
    await bot_setup.setup_bot()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Bot durduruldu")
    except Exception as e:
        print(f"❌ Hata: {e}")
        print("\n💡 Sorun giderme:")
        print("1. Token'ı kontrol edin")
        print("2. Internet bağlantınızı kontrol edin")
        print("3. Bot'un aktif olduğundan emin olun")
