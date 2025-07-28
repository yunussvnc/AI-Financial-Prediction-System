"""
Basit Telegram Bot - Yeni Python-Telegram-Bot Kütüphanesi
/start komutuna cevap veren bot
"""

import asyncio
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from config.telegram_config import TELEGRAM_BOT_TOKEN

class SimpleTelegramBot:
    def __init__(self):
        self.token = TELEGRAM_BOT_TOKEN
        
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Start komutu - bot'a /start yazıldığında çalışır"""
        chat_id = update.effective_chat.id
        user_name = update.effective_user.first_name
        
        welcome_message = f"""
🎉 Hoş geldiniz {user_name}!

🤖 **Trend Sinyal Botu Aktif!**

📈 Bu bot size şunları sağlar:
• Anlık trend kırılımları
• Güçlü momentum tespit uyarıları  
• AI destekli piyasa analizleri
• Hisse ve kripto sinyalleri

🔥 **Sistem 7/24 çalışıyor:**
• 50+ Türk hissesi (BIST)
• 50+ ABD hissesi 
• 50+ Kripto para

⚡ **Acil bildirimler:**
Güçlü trend kırılımları tespit edildiğinde ANINDA bu chat'e bildirim gelecek!

📊 **Komutlar:**
/start - Bot'u başlat
/status - Sistem durumu
/help - Yardım

🎯 **Chat ID'niz:** {chat_id}
✅ **Bot hazır!** Artık trend bildirimleri alacaksınız.

#TrendBot #Ready #Welcome
        """
        
        await update.message.reply_text(welcome_message)
        print(f"✅ Kullanıcı başlatıldı: {user_name} (Chat ID: {chat_id})")
        
        # Chat ID'yi kaydet
        self.save_chat_id(chat_id)
    
    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Status komutu - sistem durumunu gösterir"""
        status_message = f"""
📊 **Sistem Durumu**

✅ Bot: Aktif
🔄 Trend Tarayıcı: Çalışıyor (Her 2 dakika)
🤖 AI Analiz: Aktif (Her 15 dakika)
📈 İzlenen Varlık: 150+

⏰ Son güncelleme: Şimdi
🎯 Chat ID: {update.effective_chat.id}

🔥 Sistem 7/24 piyasayı izliyor!
        """
        
        await update.message.reply_text(status_message)
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Help komutu - yardım bilgileri"""
        help_message = """
🆘 **Yardım - Trend Sinyal Bot**

📋 **Komutlar:**
/start - Bot'u başlat ve kaydet
/status - Sistem durumu
/help - Bu yardım mesajı

🔔 **Bildirimler:**
• Bot otomatik olarak güçlü trendleri tespit eder
• ACIL uyarılar bu chat'e gelir
• "HEMEN İŞLEM AÇ" mesajları alırsınız

📈 **İzlenen Pazarlar:**
• Türk hisseleri (BIST)
• ABD hisseleri (NASDAQ/NYSE)
• Kripto paralar (Binance)

⚠️ **Not:** 
Tüm sinyaller bilgi amaçlıdır. 
Risk yönetimini unutmayın!

💬 Sorularınız için: @Trendd_sinyalll_bot
        """
        
        await update.message.reply_text(help_message)
    
    def save_chat_id(self, chat_id: int):
        """Chat ID'yi kaydet"""
        try:
            import json
            import os
            
            chat_file = "telegram_chat_ids.json"
            
            # Mevcut chat ID'leri yükle
            chat_ids = set()
            if os.path.exists(chat_file):
                with open(chat_file, 'r') as f:
                    data = json.load(f)
                    chat_ids = set(data.get('chat_ids', []))
            
            # Yeni chat ID'yi ekle
            chat_ids.add(chat_id)
            
            # Kaydet
            with open(chat_file, 'w') as f:
                json.dump({'chat_ids': list(chat_ids)}, f, indent=2)
            
            print(f"💾 Chat ID kaydedildi: {chat_id}")
            
        except Exception as e:
            print(f"❌ Chat ID kaydetme hatası: {e}")
    
    async def run_bot(self):
        """Bot'u çalıştır"""
        try:
            print("🤖 Telegram Bot başlatılıyor...")
            
            # Application oluştur
            app = Application.builder().token(self.token).build()
            
            # Komut handler'ları ekle
            app.add_handler(CommandHandler("start", self.start_command))
            app.add_handler(CommandHandler("status", self.status_command))
            app.add_handler(CommandHandler("help", self.help_command))
            
            print("✅ Bot komutları yüklendi")
            print("📱 Bot çalışıyor - /start yazın!")
            
            # Bot'u başlat
            await app.run_polling()
            
        except Exception as e:
            print(f"❌ Bot hatası: {e}")

def main():
    """Ana fonksiyon"""
    print("🚀 Basit Telegram Bot Başlatılıyor...")
    
    bot = SimpleTelegramBot()
    
    # Bot'u async olarak çalıştır
    asyncio.run(bot.run_bot())

if __name__ == "__main__":
    main()
