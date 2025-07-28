"""
Telegram Bot Bildirim Sistemi
Önemli piyasa sinyalleri ve haberler için otomatik bildirimler
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
import json
from datetime import datetime
from dataclasses import dataclass
from enum import Enum
import logging
import os
import asyncio

    def _save_settings(self):
        """Ayarları kaydet"""
        try:
            settings = {
                'chat_ids': self.chat_ids,
                'user_settings': self.user_settings
            }
            
            with open(self.settings_file, 'w') as f:
                json.dump(settings, f, indent=2)
                
        except Exception as e:
            logger.error(f"❌ Ayar kaydetme hatası: {e}")
    
    async def send_urgent_alert(self, message: str, priority: str = "HIGH"):
        """Acil uyarı gönder - tüm kullanıcılara anında"""
        try:
            if not self.bot:
                logger.warning("⚠️ Bot başlatılmamış")
                return False
            
            # Acil mesaj formatı
            urgent_message = f"""
🚨🚨 ACIL TİCARET UYARISI 🚨🚨

{message}

⚡ Öncelik: {priority}
🕐 Zaman: {datetime.now().strftime('%H:%M:%S')}

Bu bir otomatik AI bildirimidir.
Hemen değerlendirin!
            """
            
            # Tüm aktif kullanıcılara gönder
            sent_count = 0
            for chat_id in self.chat_ids:
                try:
                    await self.bot.send_message(
                        chat_id=chat_id,
                        text=urgent_message,
                        parse_mode='Markdown'
                    )
                    sent_count += 1
                    
                except Exception as e:
                    logger.error(f"❌ Kullanıcıya acil mesaj gönderme hatası {chat_id}: {e}")
            
            logger.info(f"🚨 Acil uyarı gönderildi: {sent_count} kullanıcı")
            return sent_count > 0
            
        except Exception as e:
            logger.error(f"❌ Acil uyarı gönderme hatası: {e}")
            return False
    
    def send_urgent_alert_sync(self, message: str, priority: str = "HIGH"):
        """Senkron acil uyarı gönderimi (scheduler için)"""
        try:
            if not TELEGRAM_AVAILABLE:
                logger.info(f"📱 Simülasyon - Acil uyarı: {message[:50]}...")
                return True
            
            import asyncio
            
            # Event loop kontrolü
            try:
                loop = asyncio.get_running_loop()
                # Zaten çalışan loop varsa task oluştur
                task = loop.create_task(self.send_urgent_alert(message, priority))
                return task
            except RuntimeError:
                # Loop yoksa yeni loop oluştur
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                result = loop.run_until_complete(self.send_urgent_alert(message, priority))
                loop.close()
                return result
                
        except Exception as e:
            logger.error(f"❌ Senkron acil uyarı hatası: {e}")
            return Falseon
import os
from dataclasses import dataclass

try:
    from telegram import Bot, Update
    from telegram.ext import Application, CommandHandler, ContextTypes
    TELEGRAM_AVAILABLE = True
except ImportError:
    print("⚠️ python-telegram-bot yüklü değil")
    TELEGRAM_AVAILABLE = False

# Logging yapılandırması
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class TradingAlert:
    """Trading uyarısı veri sınıfı"""
    symbol: str
    alert_type: str  # NEWS, SIGNAL, PRICE_ALERT
    title: str
    message: str
    priority: str  # LOW, MEDIUM, HIGH, CRITICAL
    timestamp: datetime
    data: Dict = None

class TelegramNotificationBot:
    """Telegram bildirim bot sınıfı"""
    
    def __init__(self, bot_token: str = None):
        """Telegram bot başlatıcı"""
        self.bot_token = bot_token or os.getenv('TELEGRAM_BOT_TOKEN')
        self.chat_ids = []  # Aboneler listesi
        self.bot = None
        self.application = None
        
        # Kullanıcı ayarları
        self.user_settings = {}
        self.settings_file = "telegram_settings.json"
        
        if TELEGRAM_AVAILABLE and self.bot_token:
            self._initialize_bot()
        else:
            logger.warning("⚠️ Telegram bot token bulunamadı veya kütüphane yüklü değil")
    
    def _initialize_bot(self):
        """Bot'u başlat"""
        try:
            self.bot = Bot(token=self.bot_token)
            self.application = Application.builder().token(self.bot_token).build()
            
            # Komut handler'ları ekle
            self.application.add_handler(CommandHandler("start", self._start_command))
            self.application.add_handler(CommandHandler("help", self._help_command))
            self.application.add_handler(CommandHandler("subscribe", self._subscribe_command))
            self.application.add_handler(CommandHandler("unsubscribe", self._unsubscribe_command))
            self.application.add_handler(CommandHandler("settings", self._settings_command))
            self.application.add_handler(CommandHandler("status", self._status_command))
            
            logger.info("✅ Telegram bot başlatıldı")
            
        except Exception as e:
            logger.error(f"❌ Telegram bot başlatma hatası: {e}")
    
    async def _start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Start komutu"""
        welcome_msg = """
🤖 **Finansal Analiz Bot'a Hoş Geldiniz!**

Bu bot size şunları sunar:
📈 Gerçek zamanlı piyasa sinyalleri
📰 Önemli finansal haberler
⚡ Fiyat uyarıları
📊 Teknik analiz bildirimleri

**Komutlar:**
/subscribe - Bildirimlere abone ol
/unsubscribe - Abonelikten çık
/settings - Ayarları düzenle
/status - Bot durumu
/help - Yardım

Başlamak için `/subscribe` komutunu kullanın!
        """
        await update.message.reply_text(welcome_msg, parse_mode='Markdown')
    
    async def _help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Yardım komutu"""
        help_msg = """
🆘 **Yardım Menüsü**

**Mevcut Komutlar:**
• `/start` - Bot'u başlat
• `/subscribe` - Bildirimlere abone ol
• `/unsubscribe` - Abonelikten çık
• `/settings` - Bildirim ayarlarını düzenle
• `/status` - Bot durumu ve istatistikler

**Bildirim Türleri:**
🔥 **CRITICAL** - Kritik piyasa olayları
⚠️ **HIGH** - Önemli sinyaller ve haberler
📊 **MEDIUM** - Genel piyasa güncellemeleri
ℹ️ **LOW** - Rutin bilgilendirmeler

**Ayarlar:**
Bildirim seviyenizi ve ilgilendiğiniz sembolleri `/settings` komutu ile ayarlayabilirsiniz.
        """
        await update.message.reply_text(help_msg, parse_mode='Markdown')
    
    async def _subscribe_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Abone ol komutu"""
        chat_id = update.effective_chat.id
        
        if chat_id not in self.chat_ids:
            self.chat_ids.append(chat_id)
            self._save_settings()
            
            # Varsayılan kullanıcı ayarları
            self.user_settings[str(chat_id)] = {
                "priority_level": "MEDIUM",
                "symbols": ["BTCUSDT", "ETHUSDT", "AAPL", "TSLA"],
                "news_enabled": True,
                "signals_enabled": True,
                "price_alerts_enabled": True
            }
            
            msg = """
✅ **Başarıyla abone oldunuz!**

Şimdi size şu bildirimler gelecek:
📈 Piyasa sinyalleri
📰 Önemli haberler
⚡ Fiyat uyarıları

Ayarlarınızı düzenlemek için `/settings` komutunu kullanın.
            """
        else:
            msg = "ℹ️ Zaten abone durumundasınız!"
        
        await update.message.reply_text(msg, parse_mode='Markdown')
    
    async def _unsubscribe_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Abonelikten çık komutu"""
        chat_id = update.effective_chat.id
        
        if chat_id in self.chat_ids:
            self.chat_ids.remove(chat_id)
            if str(chat_id) in self.user_settings:
                del self.user_settings[str(chat_id)]
            self._save_settings()
            msg = "✅ Abonelikten başarıyla çıktınız!"
        else:
            msg = "ℹ️ Zaten abone değilsiniz!"
        
        await update.message.reply_text(msg)
    
    async def _settings_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Ayarlar komutu"""
        chat_id = str(update.effective_chat.id)
        
        if chat_id not in self.user_settings:
            await update.message.reply_text("❌ Önce abone olmanız gerekiyor! `/subscribe` komutunu kullanın.")
            return
        
        settings = self.user_settings[chat_id]
        
        settings_msg = f"""
⚙️ **Mevcut Ayarlarınız:**

🔔 **Bildirim Seviyesi:** {settings.get('priority_level', 'MEDIUM')}
📊 **Takip Edilen Semboller:** {', '.join(settings.get('symbols', []))}
📰 **Haberler:** {'Açık' if settings.get('news_enabled', True) else 'Kapalı'}
📈 **Sinyaller:** {'Açık' if settings.get('signals_enabled', True) else 'Kapalı'}
⚡ **Fiyat Uyarıları:** {'Açık' if settings.get('price_alerts_enabled', True) else 'Kapalı'}

**Seviye Açıklamaları:**
• CRITICAL - Sadece kritik olaylar
• HIGH - Önemli olaylar
• MEDIUM - Genel güncellemeler
• LOW - Tüm bildirimler

Ayarları değiştirmek için geliştiriciye ulaşın.
        """
        
        await update.message.reply_text(settings_msg, parse_mode='Markdown')
    
    async def _status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Durum komutu"""
        total_subscribers = len(self.chat_ids)
        uptime = "Aktif"  # Gerçek uptime hesaplanabilir
        
        status_msg = f"""
📊 **Bot Durumu**

🟢 **Durum:** Aktif
👥 **Toplam Abone:** {total_subscribers}
⏰ **Çalışma Süresi:** {uptime}
🔄 **Son Güncelleme:** {datetime.now().strftime('%H:%M:%S')}

**Özellikler:**
✅ Piyasa sinyalleri
✅ Haber bildirimleri
✅ Fiyat uyarıları
✅ Teknik analiz
        """
        
        await update.message.reply_text(status_msg, parse_mode='Markdown')
    
    def _save_settings(self):
        """Ayarları kaydet"""
        try:
            settings_data = {
                "chat_ids": self.chat_ids,
                "user_settings": self.user_settings
            }
            
            with open(self.settings_file, 'w') as f:
                json.dump(settings_data, f, indent=2)
                
        except Exception as e:
            logger.error(f"Ayar kaydetme hatası: {e}")
    
    def _load_settings(self):
        """Ayarları yükle"""
        try:
            if os.path.exists(self.settings_file):
                with open(self.settings_file, 'r') as f:
                    settings_data = json.load(f)
                    
                self.chat_ids = settings_data.get("chat_ids", [])
                self.user_settings = settings_data.get("user_settings", {})
                
        except Exception as e:
            logger.error(f"Ayar yükleme hatası: {e}")
    
    async def send_alert(self, alert: TradingAlert):
        """Uyarı gönder"""
        if not TELEGRAM_AVAILABLE or not self.bot:
            logger.warning("Telegram bot mevcut değil")
            return
        
        # Mesaj formatla
        message = self._format_alert_message(alert)
        
        # Uygun abonelere gönder
        for chat_id in self.chat_ids:
            try:
                settings = self.user_settings.get(str(chat_id), {})
                
                # Öncelik kontrolü
                user_priority = settings.get('priority_level', 'MEDIUM')
                if not self._should_send_alert(alert.priority, user_priority):
                    continue
                
                # Sembol kontrolü
                user_symbols = settings.get('symbols', [])
                if alert.symbol and alert.symbol not in user_symbols:
                    continue
                
                # Tip kontrolü
                if alert.alert_type == 'NEWS' and not settings.get('news_enabled', True):
                    continue
                elif alert.alert_type == 'SIGNAL' and not settings.get('signals_enabled', True):
                    continue
                elif alert.alert_type == 'PRICE_ALERT' and not settings.get('price_alerts_enabled', True):
                    continue
                
                await self.bot.send_message(
                    chat_id=chat_id,
                    text=message,
                    parse_mode='Markdown'
                )
                
                logger.info(f"✅ Uyarı gönderildi: {chat_id}")
                
            except Exception as e:
                logger.error(f"❌ Mesaj gönderme hatası {chat_id}: {e}")
    
    def _format_alert_message(self, alert: TradingAlert) -> str:
        """Uyarı mesajını formatla"""
        
        # Öncelik emoji'si
        priority_emojis = {
            'CRITICAL': '🚨',
            'HIGH': '⚠️',
            'MEDIUM': '📊',
            'LOW': 'ℹ️'
        }
        
        # Tip emoji'si
        type_emojis = {
            'NEWS': '📰',
            'SIGNAL': '📈',
            'PRICE_ALERT': '⚡'
        }
        
        priority_emoji = priority_emojis.get(alert.priority, '📊')
        type_emoji = type_emojis.get(alert.alert_type, '📊')
        
        message = f"""
{priority_emoji} **{alert.title}**

{type_emoji} **Tip:** {alert.alert_type}
💰 **Sembol:** {alert.symbol}
⏰ **Zaman:** {alert.timestamp.strftime('%H:%M:%S')}

{alert.message}
        """
        
        # Ek veri varsa ekle
        if alert.data:
            if 'price' in alert.data:
                message += f"\n💲 **Fiyat:** ${alert.data['price']:.2f}"
            if 'change' in alert.data:
                message += f"\n📈 **Değişim:** {alert.data['change']:.2f}%"
        
        return message.strip()
    
    def _should_send_alert(self, alert_priority: str, user_priority: str) -> bool:
        """Uyarının gönderilip gönderilmeyeceğini kontrol et"""
        priority_levels = {
            'LOW': 0,
            'MEDIUM': 1,
            'HIGH': 2,
            'CRITICAL': 3
        }
        
        alert_level = priority_levels.get(alert_priority, 1)
        user_level = priority_levels.get(user_priority, 1)
        
        return alert_level >= user_level
    
    async def start_bot(self):
        """Bot'u başlat"""
        if not TELEGRAM_AVAILABLE or not self.application:
            logger.warning("Telegram bot başlatılamıyor")
            return
        
        try:
            self._load_settings()
            logger.info("🚀 Telegram bot başlatılıyor...")
            await self.application.run_polling()
        except Exception as e:
            logger.error(f"❌ Bot başlatma hatası: {e}")

# Test fonksiyonları
def create_test_alerts() -> List[TradingAlert]:
    """Test uyarıları oluştur"""
    alerts = [
        TradingAlert(
            symbol="BTCUSDT",
            alert_type="SIGNAL",
            title="Bitcoin Güçlü Alım Sinyali",
            message="RSI 30'un altına düştü, güçlü alım fırsatı!",
            priority="HIGH",
            timestamp=datetime.now(),
            data={"price": 43250.50, "change": -5.2}
        ),
        TradingAlert(
            symbol="AAPL",
            alert_type="NEWS",
            title="Apple Çeyrek Sonuçları",
            message="Apple Q3 beklentileri aştı. Hisse pre-market %3 yükseldi.",
            priority="MEDIUM",
            timestamp=datetime.now(),
            data={"price": 185.20, "change": 3.1}
        ),
        TradingAlert(
            symbol="ETHUSDT",
            alert_type="PRICE_ALERT",
            title="Ethereum Fiyat Uyarısı",
            message="ETH 2000$ direncini kırdı!",
            priority="CRITICAL",
            timestamp=datetime.now(),
            data={"price": 2010.75, "change": 8.5}
        )
    ]
    return alerts

async def test_telegram_bot():
    """Telegram bot test"""
    print("🧪 Telegram Bot Test Ediliyor...")
    
    # Bot token'ı environment variable'dan al
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
    
    if not bot_token:
        print("⚠️ TELEGRAM_BOT_TOKEN environment variable bulunamadı")
        print("Test için bot token'ı ayarlayın:")
        print("export TELEGRAM_BOT_TOKEN='your_bot_token_here'")
        return
    
    # Bot'u oluştur
    bot = TelegramNotificationBot(bot_token)
    
    if not TELEGRAM_AVAILABLE:
        print("❌ python-telegram-bot kütüphanesi yüklü değil")
        return
    
    # Test uyarıları oluştur
    test_alerts = create_test_alerts()
    
    print(f"📱 {len(test_alerts)} test uyarısı oluşturuldu")
    
    # Uyarıları gönder (gerçek kullanıcılar varsa)
    for alert in test_alerts:
        await bot.send_alert(alert)
        print(f"✅ Test uyarısı gönderildi: {alert.title}")
    
    print("🎉 Test tamamlandı!")

    async def send_urgent_alert(self, message: str, priority: str = "HIGH"):
        """Acil uyarı gönder - tüm kullanıcılara anında"""
        try:
            if not self.bot:
                logger.warning("⚠️ Bot başlatılmamış")
                return False
            
            # Acil mesaj formatı
            urgent_message = f"""
🚨🚨 ACIL TİCARET UYARISI 🚨🚨

{message}

⚡ Öncelik: {priority}
🕐 Zaman: {datetime.now().strftime('%H:%M:%S')}

Bu bir otomatik AI bildirimidir.
Hemen değerlendirin!
            """
            
            # Tüm aktif kullanıcılara gönder
            sent_count = 0
            for chat_id in self.chat_ids:
                try:
                    await self.bot.send_message(
                        chat_id=chat_id,
                        text=urgent_message,
                        parse_mode='Markdown'
                    )
                    sent_count += 1
                    
                except Exception as e:
                    logger.error(f"❌ Kullanıcıya acil mesaj gönderme hatası {chat_id}: {e}")
            
            logger.info(f"🚨 Acil uyarı gönderildi: {sent_count} kullanıcı")
            return sent_count > 0
            
        except Exception as e:
            logger.error(f"❌ Acil uyarı gönderme hatası: {e}")
            return False
    
    def send_urgent_alert_sync(self, message: str, priority: str = "HIGH"):
        """Senkron acil uyarı gönderimi (scheduler için)"""
        try:
            if not TELEGRAM_AVAILABLE:
                logger.info(f"📱 Simülasyon - Acil uyarı: {message[:50]}...")
                return True
            
            import asyncio
            
            # Event loop kontrolü
            try:
                loop = asyncio.get_running_loop()
                # Zaten çalışan loop varsa task oluştur
                task = loop.create_task(self.send_urgent_alert(message, priority))
                return task
            except RuntimeError:
                # Loop yoksa yeni loop oluştur
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                result = loop.run_until_complete(self.send_urgent_alert(message, priority))
                loop.close()
                return result
                
        except Exception as e:
            logger.error(f"❌ Senkron acil uyarı hatası: {e}")
            return False

if __name__ == "__main__":
    # Async test çalıştır
    asyncio.run(test_telegram_bot())
