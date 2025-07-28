"""
🔔 Gelişmiş Bildirim Sistemi
Telegram, E-mail, SMS ve diğer bildirim kanalları
"""

import requests
import smtplib
import json
import os
import logging
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
from typing import Dict, List, Optional
import pandas as pd

class AdvancedNotificationSystem:
    """Gelişmiş bildirim sistemi"""
    
    def __init__(self, config_file: str = "config/notification_config.json"):
        self.config_file = config_file
        self.config = {}
        self.notification_history = []
        self.logger = self._setup_logger()
        
        # Konfig dosyası yoksa oluştur
        os.makedirs(os.path.dirname(config_file), exist_ok=True)
        self.load_config()
        
    def _setup_logger(self):
        """Logger kurulumu"""
        logger = logging.getLogger('NotificationSystem')
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            
        return logger
    
    def load_config(self):
        """Konfigurasyon yükle"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
                    self.logger.info("✅ Bildirim konfigürasyonu yüklendi")
            else:
                self.create_default_config()
                
        except Exception as e:
            self.logger.error(f"❌ Konfig yükleme hatası: {e}")
            self.create_default_config()
    
    def create_default_config(self):
        """Varsayılan konfigurasyon oluştur"""
        default_config = {
            "telegram": {
                "enabled": False,
                "bot_token": "YOUR_BOT_TOKEN",
                "chat_id": "YOUR_CHAT_ID",
                "parse_mode": "HTML"
            },
            "email": {
                "enabled": False,
                "smtp_server": "smtp.gmail.com",
                "smtp_port": 587,
                "from_email": "your-email@gmail.com",
                "from_password": "your-app-password",
                "to_emails": ["recipient@gmail.com"]
            },
            "discord": {
                "enabled": False,
                "webhook_url": "YOUR_DISCORD_WEBHOOK_URL"
            },
            "slack": {
                "enabled": False,
                "webhook_url": "YOUR_SLACK_WEBHOOK_URL",
                "channel": "#trading-alerts"
            },
            "settings": {
                "max_notifications_per_hour": 10,
                "priority_levels": ["LOW", "MEDIUM", "HIGH", "CRITICAL"],
                "rate_limiting": True
            }
        }
        
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(default_config, f, indent=2, ensure_ascii=False)
        
        self.config = default_config
        self.logger.info("✅ Varsayılan bildirim konfigürasyonu oluşturuldu")
    
    def send_trading_signal_alert(self, signal: Dict, priority: str = "MEDIUM"):
        """Trading sinyali bildirimi gönder"""
        try:
            symbol = signal.get('symbol', 'Unknown')
            action = signal.get('action', 'Unknown')
            confidence = signal.get('confidence', 0)
            price = signal.get('current_price', 'Unknown')
            
            # Emoji ve renk kodları
            emoji_map = {
                'ALIM': '🟢',
                'SATIM': '🔴',
                'BEKLEMEDİ': '🟡'
            }
            
            emoji = emoji_map.get(action, '⚪')
            
            # Mesaj içeriği
            title = f"{emoji} {action} SİNYALİ: {symbol}"
            
            message = f"""
{emoji} <b>{action} SİNYALİ</b>

💰 <b>Sembol:</b> {symbol}
💵 <b>Fiyat:</b> ${price}
📊 <b>Güven:</b> %{confidence}
🤖 <b>Model:</b> {signal.get('model_type', 'Teknik Analiz')}
📅 <b>Tarih:</b> {datetime.now().strftime('%d.%m.%Y %H:%M')}

📝 <b>Analiz:</b>
{signal.get('analysis', 'Detaylı analiz mevcut değil')}

⚠️ Bu bir yatırım tavsiyesi değildir.
            """.strip()
            
            # Tüm kanallara gönder
            self._send_to_all_channels(title, message, priority)
            
        except Exception as e:
            self.logger.error(f"❌ Trading sinyal bildirimi hatası: {e}")
    
    def send_risk_alert(self, risk_data: Dict, priority: str = "HIGH"):
        """Risk uyarısı gönder"""
        try:
            title = "⚠️ RİSK UYARISI"
            
            message = f"""
⚠️ <b>RİSK UYARISI</b>

🚨 <b>Risk Tipi:</b> {risk_data.get('type', 'Bilinmiyor')}
📊 <b>Seviye:</b> {risk_data.get('level', 'Orta')}
💰 <b>Etkilenen Pozisyon:</b> {risk_data.get('symbol', 'Portfolio')}

📝 <b>Detay:</b>
{risk_data.get('description', 'Risk detayı bulunamadı')}

🛡️ <b>Önerilen Aksiyon:</b>
{risk_data.get('suggested_action', 'Risk değerlendirmesi yapın')}

📅 <b>Tarih:</b> {datetime.now().strftime('%d.%m.%Y %H:%M')}
            """.strip()
            
            self._send_to_all_channels(title, message, priority)
            
        except Exception as e:
            self.logger.error(f"❌ Risk uyarısı hatası: {e}")
    
    def send_portfolio_update(self, portfolio_data: Dict, priority: str = "LOW"):
        """Portföy güncelleme bildirimi"""
        try:
            title = "💼 Portföy Güncelleme"
            
            total_value = portfolio_data.get('total_value', 0)
            daily_pnl = portfolio_data.get('daily_pnl', 0)
            pnl_pct = portfolio_data.get('daily_pnl_pct', 0)
            
            pnl_emoji = "📈" if daily_pnl >= 0 else "📉"
            pnl_color = "🟢" if daily_pnl >= 0 else "🔴"
            
            message = f"""
💼 <b>Portföy Durumu</b>

💰 <b>Toplam Değer:</b> ${total_value:,.2f}
{pnl_emoji} <b>Günlük P&L:</b> {pnl_color} ${daily_pnl:+,.2f} ({pnl_pct:+.2f}%)

📊 <b>Top Pozisyonlar:</b>
            """.strip()
            
            # En büyük pozisyonları ekle
            top_positions = portfolio_data.get('top_positions', [])
            for i, pos in enumerate(top_positions[:5]):
                symbol = pos.get('symbol', 'Unknown')
                value = pos.get('value', 0)
                pnl = pos.get('pnl_pct', 0)
                pnl_emoji = "📈" if pnl >= 0 else "📉"
                
                message += f"\n{i+1}. {symbol}: ${value:,.2f} {pnl_emoji} {pnl:+.2f}%"
            
            message += f"\n\n📅 <b>Güncelleme:</b> {datetime.now().strftime('%d.%m.%Y %H:%M')}"
            
            self._send_to_all_channels(title, message, priority)
            
        except Exception as e:
            self.logger.error(f"❌ Portföy bildirimi hatası: {e}")
    
    def send_market_summary(self, market_data: Dict, priority: str = "LOW"):
        """Piyasa özeti bildirimi"""
        try:
            title = "📈 Piyasa Özeti"
            
            message = f"""
📈 <b>Günlük Piyasa Özeti</b>

🌍 <b>Kripto Piyasası:</b>
• BTC: ${market_data.get('btc_price', 0):,.2f} ({market_data.get('btc_change', 0):+.2f}%)
• ETH: ${market_data.get('eth_price', 0):,.2f} ({market_data.get('eth_change', 0):+.2f}%)
• Market Cap: ${market_data.get('total_market_cap', 0)/1e12:.2f}T

📊 <b>Günün Kazananları:</b>
            """.strip()
            
            winners = market_data.get('top_gainers', [])
            for winner in winners[:3]:
                symbol = winner.get('symbol', 'Unknown')
                change = winner.get('change_pct', 0)
                message += f"\n🟢 {symbol}: +{change:.2f}%"
            
            message += "\n\n📉 <b>Günün Kaybedenleri:</b>"
            
            losers = market_data.get('top_losers', [])
            for loser in losers[:3]:
                symbol = loser.get('symbol', 'Unknown')
                change = loser.get('change_pct', 0)
                message += f"\n🔴 {symbol}: {change:.2f}%"
            
            message += f"\n\n📅 <b>Tarih:</b> {datetime.now().strftime('%d.%m.%Y %H:%M')}"
            
            self._send_to_all_channels(title, message, priority)
            
        except Exception as e:
            self.logger.error(f"❌ Piyasa özeti hatası: {e}")
    
    def _send_to_all_channels(self, title: str, message: str, priority: str):
        """Tüm aktif kanallara bildirim gönder"""
        try:
            # Rate limiting kontrolü
            if self._check_rate_limit(priority):
                return
            
            results = {}
            
            # Telegram
            if self.config.get('telegram', {}).get('enabled', False):
                results['telegram'] = self._send_telegram(title, message)
            
            # E-mail
            if self.config.get('email', {}).get('enabled', False):
                results['email'] = self._send_email(title, message)
            
            # Discord
            if self.config.get('discord', {}).get('enabled', False):
                results['discord'] = self._send_discord(title, message)
            
            # Slack
            if self.config.get('slack', {}).get('enabled', False):
                results['slack'] = self._send_slack(title, message)
            
            # Bildirim geçmişine ekle
            notification_record = {
                'timestamp': datetime.now().isoformat(),
                'title': title,
                'priority': priority,
                'channels': results,
                'success_count': sum(1 for r in results.values() if r)
            }
            
            self.notification_history.append(notification_record)
            
            # Son 100 bildirimi tut
            if len(self.notification_history) > 100:
                self.notification_history = self.notification_history[-100:]
            
            success_count = sum(1 for r in results.values() if r)
            self.logger.info(f"📱 Bildirim gönderildi: {success_count}/{len(results)} kanal")
            
        except Exception as e:
            self.logger.error(f"❌ Bildirim gönderim hatası: {e}")
    
    def _check_rate_limit(self, priority: str) -> bool:
        """Rate limiting kontrolü"""
        try:
            if not self.config.get('settings', {}).get('rate_limiting', True):
                return False
            
            max_per_hour = self.config.get('settings', {}).get('max_notifications_per_hour', 10)
            
            # Son 1 saatteki bildirimler
            one_hour_ago = datetime.now().timestamp() - 3600
            recent_notifications = [
                n for n in self.notification_history 
                if datetime.fromisoformat(n['timestamp']).timestamp() > one_hour_ago
            ]
            
            # CRITICAL öncelik rate limit'e takılmaz
            if priority == "CRITICAL":
                return False
            
            if len(recent_notifications) >= max_per_hour:
                self.logger.warning(f"⚠️ Rate limit aşıldı: {len(recent_notifications)}/{max_per_hour}")
                return True
            
            return False
            
        except Exception as e:
            self.logger.error(f"❌ Rate limit kontrolü hatası: {e}")
            return False
    
    def _send_telegram(self, title: str, message: str) -> bool:
        """Telegram bildirimi gönder"""
        try:
            telegram_config = self.config.get('telegram', {})
            bot_token = telegram_config.get('bot_token', '')
            chat_id = telegram_config.get('chat_id', '')
            
            if not bot_token or not chat_id or bot_token == "YOUR_BOT_TOKEN":
                return False
            
            url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
            
            full_message = f"<b>{title}</b>\n\n{message}"
            
            payload = {
                'chat_id': chat_id,
                'text': full_message,
                'parse_mode': telegram_config.get('parse_mode', 'HTML'),
                'disable_web_page_preview': True
            }
            
            response = requests.post(url, json=payload, timeout=10)
            
            if response.status_code == 200:
                self.logger.info("✅ Telegram bildirimi gönderildi")
                return True
            else:
                self.logger.error(f"❌ Telegram hatası: {response.status_code}")
                return False
                
        except Exception as e:
            self.logger.error(f"❌ Telegram gönderim hatası: {e}")
            return False
    
    def _send_email(self, title: str, message: str) -> bool:
        """E-mail bildirimi gönder"""
        try:
            email_config = self.config.get('email', {})
            smtp_server = email_config.get('smtp_server', '')
            smtp_port = email_config.get('smtp_port', 587)
            from_email = email_config.get('from_email', '')
            from_password = email_config.get('from_password', '')
            to_emails = email_config.get('to_emails', [])
            
            if not all([smtp_server, from_email, from_password, to_emails]):
                return False
            
            # HTML formatında mesaj
            html_message = f"""
            <html>
                <head></head>
                <body>
                    <h2 style="color: #333;">{title}</h2>
                    <div style="white-space: pre-line; font-family: Arial, sans-serif;">
                        {message.replace('<b>', '<strong>').replace('</b>', '</strong>')}
                    </div>
                    <hr>
                    <p style="color: #666; font-size: 12px;">
                        Bu mesaj otomatik trading sistemi tarafından gönderilmiştir.
                    </p>
                </body>
            </html>
            """
            
            for to_email in to_emails:
                msg = MIMEMultipart('alternative')
                msg['Subject'] = title
                msg['From'] = from_email
                msg['To'] = to_email
                
                html_part = MIMEText(html_message, 'html', 'utf-8')
                msg.attach(html_part)
                
                server = smtplib.SMTP(smtp_server, smtp_port)
                server.starttls()
                server.login(from_email, from_password)
                server.send_message(msg)
                server.quit()
            
            self.logger.info(f"✅ E-mail bildirimi gönderildi: {len(to_emails)} alıcı")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ E-mail gönderim hatası: {e}")
            return False
    
    def _send_discord(self, title: str, message: str) -> bool:
        """Discord bildirimi gönder"""
        try:
            discord_config = self.config.get('discord', {})
            webhook_url = discord_config.get('webhook_url', '')
            
            if not webhook_url or webhook_url == "YOUR_DISCORD_WEBHOOK_URL":
                return False
            
            # Discord embed formatı
            embed = {
                "title": title,
                "description": message.replace('<b>', '**').replace('</b>', '**'),
                "color": 0x00ff00,  # Yeşil
                "timestamp": datetime.now().isoformat(),
                "footer": {
                    "text": "Trading Bot Bildirimi"
                }
            }
            
            payload = {
                "embeds": [embed]
            }
            
            response = requests.post(webhook_url, json=payload, timeout=10)
            
            if response.status_code == 204:
                self.logger.info("✅ Discord bildirimi gönderildi")
                return True
            else:
                self.logger.error(f"❌ Discord hatası: {response.status_code}")
                return False
                
        except Exception as e:
            self.logger.error(f"❌ Discord gönderim hatası: {e}")
            return False
    
    def _send_slack(self, title: str, message: str) -> bool:
        """Slack bildirimi gönder"""
        try:
            slack_config = self.config.get('slack', {})
            webhook_url = slack_config.get('webhook_url', '')
            channel = slack_config.get('channel', '#general')
            
            if not webhook_url or webhook_url == "YOUR_SLACK_WEBHOOK_URL":
                return False
            
            # Slack formatı
            payload = {
                "channel": channel,
                "username": "Trading Bot",
                "text": f"*{title}*\n\n{message.replace('<b>', '*').replace('</b>', '*')}",
                "icon_emoji": ":chart_with_upwards_trend:"
            }
            
            response = requests.post(webhook_url, json=payload, timeout=10)
            
            if response.status_code == 200:
                self.logger.info("✅ Slack bildirimi gönderildi")
                return True
            else:
                self.logger.error(f"❌ Slack hatası: {response.status_code}")
                return False
                
        except Exception as e:
            self.logger.error(f"❌ Slack gönderim hatası: {e}")
            return False
    
    def get_notification_stats(self) -> Dict:
        """Bildirim istatistiklerini getir"""
        try:
            total_notifications = len(self.notification_history)
            
            if total_notifications == 0:
                return {
                    'total_notifications': 0,
                    'success_rate': 0,
                    'channel_stats': {},
                    'priority_distribution': {}
                }
            
            # Başarı oranı
            total_attempts = sum(len(n['channels']) for n in self.notification_history)
            successful_attempts = sum(n['success_count'] for n in self.notification_history)
            success_rate = (successful_attempts / total_attempts * 100) if total_attempts > 0 else 0
            
            # Kanal istatistikleri
            channel_stats = {}
            for notification in self.notification_history:
                for channel, success in notification['channels'].items():
                    if channel not in channel_stats:
                        channel_stats[channel] = {'total': 0, 'success': 0}
                    
                    channel_stats[channel]['total'] += 1
                    if success:
                        channel_stats[channel]['success'] += 1
            
            # Öncelik dağılımı
            priority_distribution = {}
            for notification in self.notification_history:
                priority = notification['priority']
                priority_distribution[priority] = priority_distribution.get(priority, 0) + 1
            
            return {
                'total_notifications': total_notifications,
                'success_rate': round(success_rate, 2),
                'channel_stats': channel_stats,
                'priority_distribution': priority_distribution,
                'last_notification': self.notification_history[-1]['timestamp'] if self.notification_history else None
            }
            
        except Exception as e:
            self.logger.error(f"❌ İstatistik hatası: {e}")
            return {}

# Test fonksiyonu
if __name__ == "__main__":
    print("🔔 Bildirim Sistemi Test Ediliyor...")
    
    # Bildirim sistemi başlat
    notification_system = AdvancedNotificationSystem()
    
    # Test bildirimi
    test_signal = {
        'symbol': 'BTCUSDT',
        'action': 'ALIM',
        'confidence': 85,
        'current_price': 45000,
        'model_type': 'AI Model',
        'analysis': 'Güçlü yükseliş sinyali tespit edildi. RSI aşırı satım bölgesinden çıkıyor.'
    }
    
    print("📱 Test bildirimi gönderiliyor...")
    notification_system.send_trading_signal_alert(test_signal, "HIGH")
    
    # İstatistikler
    stats = notification_system.get_notification_stats()
    print(f"📊 Bildirim istatistikleri: {stats}")
    
    print("\n🎉 Bildirim sistemi başarıyla test edildi!")
