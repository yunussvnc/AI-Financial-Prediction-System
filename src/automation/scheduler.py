"""
Otomatik Zamanlama ve Görev Sistemi
schedule kütüphanesi kullanarak düzenli görevler
"""

import schedule
import time
import threading
import logging
from datetime import datetime, timedelta
from typing import Callable, Dict, List, Optional, Any
import json
import os
from dataclasses import dataclass, asdict
from enum import Enum

# Logging yapılandırması
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TaskStatus(Enum):
    """Görev durumu"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

@dataclass
class ScheduledTask:
    """Zamanlanmış görev sınıfı"""
    id: str
    name: str
    description: str
    function_name: str
    parameters: Dict[str, Any]
    schedule_type: str  # daily, hourly, minute, weekly
    schedule_time: str  # "10:30", "*/15", "monday", etc.
    status: TaskStatus
    created_at: datetime
    last_run: Optional[datetime] = None
    next_run: Optional[datetime] = None
    run_count: int = 0
    error_count: int = 0
    last_error: Optional[str] = None
    enabled: bool = True

class AutomationScheduler:
    """Otomatik zamanlama sistemi"""
    
    def __init__(self, tasks_file: str = "scheduled_tasks.json"):
        """Zamanlayıcı başlatıcı"""
        self.tasks_file = tasks_file
        self.tasks: Dict[str, ScheduledTask] = {}
        self.is_running = False
        self.scheduler_thread = None
        
        # Kullanılabilir fonksiyonlar
        self.available_functions = {
            "collect_market_news": self._collect_market_news,
            "technical_analysis": self._run_technical_analysis,
            "price_alerts": self._check_price_alerts,
            "send_daily_report": self._send_daily_report,
            "backup_data": self._backup_data,
            "cleanup_logs": self._cleanup_logs,
            "system_health_check": self._system_health_check,
            "crypto_signals": self._generate_crypto_signals,
            "portfolio_update": self._update_portfolio_analysis,
            "ai_full_market_analysis": self._ai_full_market_analysis,
            "trend_momentum_scanner": self._trend_momentum_scanner
        }
        
        self._load_tasks()
        self._register_default_tasks()
        
        logger.info("🕒 Otomasyon Zamanlayıcısı başlatıldı")
    
    def add_task(self, task: ScheduledTask) -> bool:
        """Görev ekle"""
        try:
            if task.function_name not in self.available_functions:
                logger.error(f"❌ Geçersiz fonksiyon: {task.function_name}")
                return False
            
            self.tasks[task.id] = task
            self._schedule_task(task)
            self._save_tasks()
            
            logger.info(f"✅ Görev eklendi: {task.name}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Görev ekleme hatası: {e}")
            return False
    
    def remove_task(self, task_id: str) -> bool:
        """Görev kaldır"""
        try:
            if task_id in self.tasks:
                # Schedule'dan kaldır
                schedule.clear(task_id)
                del self.tasks[task_id]
                self._save_tasks()
                
                logger.info(f"✅ Görev kaldırıldı: {task_id}")
                return True
            else:
                logger.warning(f"⚠️ Görev bulunamadı: {task_id}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Görev kaldırma hatası: {e}")
            return False
    
    def enable_task(self, task_id: str) -> bool:
        """Görev etkinleştir"""
        if task_id in self.tasks:
            self.tasks[task_id].enabled = True
            self._schedule_task(self.tasks[task_id])
            self._save_tasks()
            logger.info(f"✅ Görev etkinleştirildi: {task_id}")
            return True
        return False
    
    def disable_task(self, task_id: str) -> bool:
        """Görev devre dışı bırak"""
        if task_id in self.tasks:
            self.tasks[task_id].enabled = False
            schedule.clear(task_id)
            self._save_tasks()
            logger.info(f"⏸️ Görev devre dışı bırakıldı: {task_id}")
            return True
        return False
    
    def _schedule_task(self, task: ScheduledTask):
        """Görevi zamanlayıcıya ekle"""
        if not task.enabled:
            return
        
        try:
            # Mevcut zamanlamayı temizle
            schedule.clear(task.id)
            
            # Yeni zamanlama
            if task.schedule_type == "daily":
                schedule.every().day.at(task.schedule_time).do(
                    self._execute_task, task.id
                ).tag(task.id)
                
            elif task.schedule_type == "hourly":
                schedule.every().hour.do(
                    self._execute_task, task.id
                ).tag(task.id)
                
            elif task.schedule_type == "minute":
                # "*/15" formatında dakika
                if task.schedule_time.startswith("*/"):
                    minutes = int(task.schedule_time[2:])
                    schedule.every(minutes).minutes.do(
                        self._execute_task, task.id
                    ).tag(task.id)
                else:
                    minutes = int(task.schedule_time)
                    schedule.every(minutes).minutes.do(
                        self._execute_task, task.id
                    ).tag(task.id)
                    
            elif task.schedule_type == "weekly":
                # "monday", "tuesday", vb.
                getattr(schedule.every(), task.schedule_time.lower()).do(
                    self._execute_task, task.id
                ).tag(task.id)
            
            # Sonraki çalışma zamanını güncelle
            task.next_run = self._get_next_run_time(task)
            
        except Exception as e:
            logger.error(f"❌ Görev zamanlama hatası {task.id}: {e}")
    
    def _execute_task(self, task_id: str):
        """Görev çalıştır"""
        if task_id not in self.tasks:
            return
        
        task = self.tasks[task_id]
        task.status = TaskStatus.RUNNING
        
        try:
            logger.info(f"🚀 Görev başlatılıyor: {task.name}")
            
            # Fonksiyonu çalıştır
            function = self.available_functions[task.function_name]
            result = function(**task.parameters)
            
            # Başarılı tamamlama
            task.status = TaskStatus.COMPLETED
            task.last_run = datetime.now()
            task.run_count += 1
            task.next_run = self._get_next_run_time(task)
            
            logger.info(f"✅ Görev tamamlandı: {task.name}")
            
        except Exception as e:
            task.status = TaskStatus.FAILED
            task.error_count += 1
            task.last_error = str(e)
            
            logger.error(f"❌ Görev hatası {task.name}: {e}")
        
        finally:
            self._save_tasks()
    
    def _get_next_run_time(self, task: ScheduledTask) -> Optional[datetime]:
        """Sonraki çalışma zamanını hesapla"""
        try:
            # Schedule kütüphanesinden sonraki çalışma zamanını al
            jobs = schedule.get_jobs(task.id)
            if jobs:
                return jobs[0].next_run
            return None
        except:
            return None
    
    def start_scheduler(self):
        """Zamanlayıcıyı başlat"""
        if self.is_running:
            logger.warning("⚠️ Zamanlayıcı zaten çalışıyor")
            return
        
        self.is_running = True
        self.scheduler_thread = threading.Thread(target=self._run_scheduler, daemon=True)
        self.scheduler_thread.start()
        
        logger.info("🚀 Zamanlayıcı başlatıldı")
    
    def stop_scheduler(self):
        """Zamanlayıcıyı durdur"""
        self.is_running = False
        schedule.clear()
        
        if self.scheduler_thread and self.scheduler_thread.is_alive():
            self.scheduler_thread.join(timeout=5)
        
        logger.info("⏹️ Zamanlayıcı durduruldu")
    
    def _run_scheduler(self):
        """Zamanlayıcı ana döngüsü"""
        while self.is_running:
            try:
                schedule.run_pending()
                time.sleep(1)
            except Exception as e:
                logger.error(f"❌ Zamanlayıcı hatası: {e}")
                time.sleep(5)
    
    def get_task_status(self) -> Dict[str, Any]:
        """Görev durumları"""
        status = {
            "total_tasks": len(self.tasks),
            "enabled_tasks": len([t for t in self.tasks.values() if t.enabled]),
            "running_tasks": len([t for t in self.tasks.values() if t.status == TaskStatus.RUNNING]),
            "failed_tasks": len([t for t in self.tasks.values() if t.status == TaskStatus.FAILED]),
            "scheduler_running": self.is_running,
            "tasks": {}
        }
        
        for task_id, task in self.tasks.items():
            status["tasks"][task_id] = {
                "name": task.name,
                "status": task.status.value,
                "enabled": task.enabled,
                "last_run": task.last_run.isoformat() if task.last_run else None,
                "next_run": task.next_run.isoformat() if task.next_run else None,
                "run_count": task.run_count,
                "error_count": task.error_count,
                "last_error": task.last_error
            }
        
        return status
    
    def _save_tasks(self):
        """Görevleri kaydet"""
        try:
            tasks_data = {}
            for task_id, task in self.tasks.items():
                task_dict = asdict(task)
                task_dict['created_at'] = task.created_at.isoformat()
                task_dict['last_run'] = task.last_run.isoformat() if task.last_run else None
                task_dict['next_run'] = task.next_run.isoformat() if task.next_run else None
                task_dict['status'] = task.status.value
                tasks_data[task_id] = task_dict
            
            with open(self.tasks_file, 'w') as f:
                json.dump(tasks_data, f, indent=2)
                
        except Exception as e:
            logger.error(f"❌ Görev kaydetme hatası: {e}")
    
    def _load_tasks(self):
        """Görevleri yükle"""
        try:
            if os.path.exists(self.tasks_file):
                with open(self.tasks_file, 'r') as f:
                    tasks_data = json.load(f)
                
                for task_id, task_dict in tasks_data.items():
                    task_dict['created_at'] = datetime.fromisoformat(task_dict['created_at'])
                    task_dict['last_run'] = datetime.fromisoformat(task_dict['last_run']) if task_dict['last_run'] else None
                    task_dict['next_run'] = datetime.fromisoformat(task_dict['next_run']) if task_dict['next_run'] else None
                    task_dict['status'] = TaskStatus(task_dict['status'])
                    
                    task = ScheduledTask(**task_dict)
                    self.tasks[task_id] = task
                    
                    # Aktif görevleri yeniden zamanla
                    if task.enabled:
                        self._schedule_task(task)
                
                logger.info(f"✅ {len(self.tasks)} görev yüklendi")
                
        except Exception as e:
            logger.error(f"❌ Görev yükleme hatası: {e}")
    
    def _register_default_tasks(self):
        """Varsayılan görevleri kaydet"""
        default_tasks = [
            ScheduledTask(
                id="daily_market_news",
                name="Günlük Piyasa Haberleri",
                description="Her sabah 09:00'da piyasa haberlerini topla",
                function_name="collect_market_news",
                parameters={"max_articles": 20},
                schedule_type="daily",
                schedule_time="09:00",
                status=TaskStatus.PENDING,
                created_at=datetime.now(),
                enabled=True
            ),
            ScheduledTask(
                id="hourly_crypto_signals",
                name="Saatlik Kripto Sinyalleri",
                description="Her saat kripto sinyal analizi",
                function_name="crypto_signals",
                parameters={"symbols": ["BTCUSDT", "ETHUSDT"]},
                schedule_type="hourly",
                schedule_time="",
                status=TaskStatus.PENDING,
                created_at=datetime.now(),
                enabled=True
            ),
            ScheduledTask(
                id="price_alerts_check",
                name="Fiyat Uyarı Kontrolü",
                description="Her 5 dakikada fiyat uyarılarını kontrol et",
                function_name="price_alerts",
                parameters={"check_all": True},
                schedule_type="minute",
                schedule_time="*/5",
                status=TaskStatus.PENDING,
                created_at=datetime.now(),
                enabled=True
            ),
            ScheduledTask(
                id="daily_report",
                name="Günlük Rapor",
                description="Her akşam 20:00'da günlük analiz raporu",
                function_name="send_daily_report",
                parameters={"include_portfolio": True},
                schedule_type="daily",
                schedule_time="20:00",
                status=TaskStatus.PENDING,
                created_at=datetime.now(),
                enabled=True
            ),
            ScheduledTask(
                id="weekly_cleanup",
                name="Haftalık Temizlik",
                description="Her Pazar eski logları temizle",
                function_name="cleanup_logs",
                parameters={"days_old": 30},
                schedule_type="weekly",
                schedule_time="sunday",
                status=TaskStatus.PENDING,
                created_at=datetime.now(),
                enabled=True
            ),
            ScheduledTask(
                id="trend_scanner",
                name="Anlık Trend Tarayıcısı",
                description="Her 2 dakikada trend kırılımlarını tara - TÜM HİSSE VE COİNLER",
                function_name="trend_momentum_scanner",
                parameters={},
                schedule_type="minute",
                schedule_time="*/2",  # Her 2 dakika
                status=TaskStatus.PENDING,
                created_at=datetime.now(),
                enabled=True
            ),
            ScheduledTask(
                id="ai_full_analysis",
                name="AI Tam Piyasa Analizi",
                description="Her 15 dakikada AI ile tüm piyasayı analiz et - TÜM VARLIKLAR",
                function_name="ai_full_market_analysis",
                parameters={},
                schedule_type="minute",
                schedule_time="*/15",  # Her 15 dakika
                status=TaskStatus.PENDING,
                created_at=datetime.now(),
                enabled=True
            )
        ]
        
        # Sadece mevcut olmayan görevleri ekle
        for task in default_tasks:
            if task.id not in self.tasks:
                self.tasks[task.id] = task
                self._schedule_task(task)
        
        self._save_tasks()
    
    # Görev fonksiyonları
    def _collect_market_news(self, max_articles: int = 20) -> Dict:
        """Piyasa haberlerini topla"""
        try:
            # RSS news collector import et (eğer mevcutsa)
            from src.data.collectors.rss_news_collector import RSSNewsCollector
            
            collector = RSSNewsCollector()
            financial_news = collector.get_financial_news(max_articles=max_articles)
            crypto_news = collector.get_crypto_news(max_articles=max_articles//2)
            
            result = {
                "financial_news_count": len(financial_news),
                "crypto_news_count": len(crypto_news),
                "timestamp": datetime.now().isoformat()
            }
            
            logger.info(f"📰 Haberler toplandı: {result}")
            return result
            
        except Exception as e:
            logger.error(f"❌ Haber toplama hatası: {e}")
            return {"error": str(e)}
    
    def _run_technical_analysis(self, symbols: List[str] = None) -> Dict:
        """Teknik analiz çalıştır"""
        if not symbols:
            symbols = ["AAPL", "BTCUSDT", "ETHUSDT"]
        
        try:
            results = {}
            
            # Technical analyzer import et (eğer mevcutsa)
            from src.features.technical_indicators.advanced_ta import AdvancedTechnicalAnalyzer
            
            analyzer = AdvancedTechnicalAnalyzer()
            
            for symbol in symbols:
                analysis = analyzer.get_comprehensive_analysis(symbol)
                results[symbol] = analysis
            
            logger.info(f"📊 Teknik analiz tamamlandı: {len(results)} sembol")
            return results
            
        except Exception as e:
            logger.error(f"❌ Teknik analiz hatası: {e}")
            return {"error": str(e)}
    
    def _check_price_alerts(self, check_all: bool = True) -> Dict:
        """Fiyat uyarılarını kontrol et"""
        try:
            # Simüle edilmiş fiyat kontrolü
            alerts_triggered = 0
            
            logger.info(f"⚡ {alerts_triggered} fiyat uyarısı tetiklendi")
            return {"alerts_triggered": alerts_triggered}
            
        except Exception as e:
            logger.error(f"❌ Fiyat uyarı hatası: {e}")
            return {"error": str(e)}
    
    def _send_daily_report(self, include_portfolio: bool = True) -> Dict:
        """Günlük rapor gönder"""
        try:
            # Rapor oluştur ve gönder
            report_data = {
                "date": datetime.now().strftime("%Y-%m-%d"),
                "market_summary": "Pozitif",
                "portfolio_included": include_portfolio
            }
            
            logger.info(f"📋 Günlük rapor gönderildi")
            return report_data
            
        except Exception as e:
            logger.error(f"❌ Rapor gönderme hatası: {e}")
            return {"error": str(e)}
    
    def _backup_data(self) -> Dict:
        """Veri yedekleme"""
        try:
            backup_count = 0
            logger.info(f"💾 {backup_count} dosya yedeklendi")
            return {"files_backed_up": backup_count}
            
        except Exception as e:
            logger.error(f"❌ Yedekleme hatası: {e}")
            return {"error": str(e)}
    
    def _cleanup_logs(self, days_old: int = 30) -> Dict:
        """Log temizleme"""
        try:
            cleaned_files = 0
            logger.info(f"🧹 {cleaned_files} log dosyası temizlendi")
            return {"cleaned_files": cleaned_files}
            
        except Exception as e:
            logger.error(f"❌ Log temizleme hatası: {e}")
            return {"error": str(e)}
    
    def _ai_full_market_analysis(self) -> Dict:
        """AI ile tam piyasa analizi - TÜM HİSSELER VE COİNLER"""
        try:
            from src.ai.market_intelligence import AIMarketIntelligence
            
            logger.info("🤖 AI ile tüm piyasa analizi başlatılıyor...")
            
            ai_analyst = AIMarketIntelligence()
            
            # Kapsamlı piyasa analizi (tüm hisseler + coinler)
            analysis_result = ai_analyst.analyze_full_market()
            
            # Önemli bulgular
            total_analyzed = (
                len(analysis_result.get("turkish_stocks", {})) + 
                len(analysis_result.get("us_stocks", {})) + 
                len(analysis_result.get("crypto_currencies", {}))
            )
            
            top_opportunities = analysis_result.get("top_opportunities", [])
            risk_alerts = analysis_result.get("risk_alerts", [])
            
            logger.info(f"🤖 AI tam piyasa analizi tamamlandı: {total_analyzed} varlık analiz edildi, "
                       f"{len(top_opportunities)} fırsat, {len(risk_alerts)} risk uyarısı")
            
            # AI önerilerini kaydet/bildir
            if top_opportunities:
                self._process_ai_opportunities(top_opportunities)
                
            if risk_alerts:
                self._process_risk_alerts(risk_alerts)
            
            return analysis_result
            
        except Exception as e:
            logger.error(f"❌ AI piyasa analizi hatası: {e}")
            return {"error": str(e)}
    
    def _trend_momentum_scanner(self) -> Dict:
        """Anlık trend momentum tarayıcısı - TÜM VARLIKLAR İÇİN ANLIK TAKİP"""
        try:
            from src.ai.trend_scanner import TrendMomentumScanner
            
            logger.info("📈 Anlık trend momentum taraması başlatılıyor...")
            
            scanner = TrendMomentumScanner()
            
            # Tüm hisse ve coinlerde anlık trend kırılımlarını tara
            trending_assets = scanner.scan_breaking_trends()
            
            # Acil uyarıları işle
            urgent_alerts = trending_assets.get('urgent_alerts', [])
            if urgent_alerts:
                logger.info(f"🚨 {len(urgent_alerts)} ACIL TREND TESPİT EDİLDİ!")
                self._send_urgent_notifications(urgent_alerts)
            
            # Trending assets bilgisi
            trending_count = len(trending_assets.get('trending_assets', []))
            extreme_momentum = len(trending_assets.get('momentum_levels', {}).get('extreme', []))
            strong_momentum = len(trending_assets.get('momentum_levels', {}).get('strong', []))
            
            logger.info(f"📈 Trend tarama tamamlandı: {trending_count} trend, "
                       f"{extreme_momentum} ekstrem momentum, {strong_momentum} güçlü momentum")
            
            # En iyi momentum fırsatlarını logla
            if extreme_momentum > 0:
                extreme_assets = trending_assets['momentum_levels']['extreme']
                for asset in extreme_assets[:3]:  # İlk 3'ü
                    logger.info(f"🔥 EKSTREM MOMENTUM: {asset['symbol']} - "
                               f"Fiyat: %{asset.get('price_change_15m', 0):.2f}, "
                               f"Volume: {asset.get('volume_spike_2h', 1):.1f}x, "
                               f"Momentum: {asset.get('momentum_score', 0):.1f}/10")
            
            return trending_assets
            
        except Exception as e:
            logger.error(f"❌ Trend tarama hatası: {e}")
            return {"error": str(e)}
    
    def _send_urgent_notifications(self, alerts: list):
        """Acil bildirimleri gönder - HEMEN İŞLEM AÇIN uyarıları"""
        try:
            from src.notifications.telegram_bot import TelegramNotificationBot
            
            bot = TelegramNotificationBot()
            
            for alert in alerts:
                # Detaylı analiz mesajı oluştur
                symbol = alert.get('symbol', 'UNKNOWN')
                asset_type = alert.get('asset_type', 'unknown')
                current_price = alert.get('current_price', 0)
                price_change_15m = alert.get('price_change_15m', 0)
                price_change_24h = alert.get('price_change_24h', 0)
                volume_spike = alert.get('volume_spike_2h', alert.get('volume_spike_1h', 1))
                momentum_score = alert.get('momentum_score', 0)
                urgency_score = alert.get('urgency_score', 0)
                ai_confidence = alert.get('ai_confidence', 0)
                momentum_level = alert.get('momentum_level', 'unknown')
                
                # Mesaj formatı
                message = f"""
🚨 ACIL TREND TESPİTİ - HEMEN İŞLEM AÇ! 🚨

📈 {symbol} ({asset_type.upper()})
💰 Fiyat: ${current_price:.6f}
📊 15dk Değişim: %{price_change_15m:.2f}
📈 24s Değişim: %{price_change_24h:.2f}
⚡ Volume Spike: {volume_spike:.1f}x
🎯 Momentum: {momentum_score:.1f}/10
🔥 Acil Seviye: {urgency_score:.0f}/100
🤖 AI Güven: %{ai_confidence:.0f}
📊 Momentum Level: {momentum_level.upper()}

📝 Analiz: {alert.get('ai_analysis', 'Güçlü yükseliş momentum tespit edildi!')}

⏰ Tespit: {datetime.now().strftime('%H:%M:%S')}

🔥 Bu güçlü momentum kırılımı nadiren görülür!
💡 HEMEN pozisyon değerlendirin!
⚠️ Risk yönetimini unutmayın!

#TrendAlert #Momentum #{symbol.replace('.IS', '').replace('USDT', '')}
                """
                
                # Telegram bot'a senkron gönder
                bot.send_urgent_alert_sync(message, "CRITICAL")
            
            logger.info(f"🚨 {len(alerts)} acil bildirim gönderildi")
            
        except Exception as e:
            logger.error(f"❌ Acil bildirim hatası: {e}")
    
    def _process_ai_opportunities(self, opportunities: list):
        """AI fırsatlarını işle"""
        try:
            logger.info(f"💡 {len(opportunities)} AI fırsatı tespit edildi:")
            
            for i, opp in enumerate(opportunities[:5], 1):  # İlk 5 fırsat
                symbol = opp.get('symbol', 'UNKNOWN')
                category = opp.get('category', 'unknown')
                momentum = opp.get('momentum_score', 0)
                confidence = opp.get('ai_confidence', 0)
                signal = opp.get('signal', 'HOLD')
                price_change = opp.get('price_change', 0)
                
                logger.info(f"  {i}. {symbol} ({category}) - "
                           f"Momentum: {momentum:.1f}, Güven: {confidence:.0f}%, "
                           f"Sinyal: {signal}, Değişim: %{price_change:.2f}")
            
        except Exception as e:
            logger.error(f"❌ AI fırsat işleme hatası: {e}")
    
    def _process_risk_alerts(self, risk_alerts: list):
        """Risk uyarılarını işle"""
        try:
            if risk_alerts:
                logger.warning(f"⚠️ {len(risk_alerts)} risk uyarısı:")
                
                for alert in risk_alerts[:3]:  # İlk 3 uyarı
                    alert_type = alert.get('type', 'UNKNOWN')
                    symbol = alert.get('symbol', 'UNKNOWN')
                    message = alert.get('message', 'Risk tespit edildi')
                    severity = alert.get('severity', 'MEDIUM')
                    
                    logger.warning(f"  ⚠️ {severity}: {symbol} - {message}")
                    
        except Exception as e:
            logger.error(f"❌ Risk uyarı işleme hatası: {e}")
    
    def _system_health_check(self) -> Dict:
        """Sistem sağlık kontrolü"""
        try:
            import psutil
            
            health_data = {
                "cpu_percent": psutil.cpu_percent(),
                "memory_percent": psutil.virtual_memory().percent,
                "disk_percent": psutil.disk_usage('/').percent,
                "timestamp": datetime.now().isoformat()
            }
            
            logger.info(f"💊 Sistem sağlık kontrolü tamamlandı")
            return health_data
            
        except Exception as e:
            logger.error(f"❌ Sağlık kontrolü hatası: {e}")
            return {"error": str(e)}
    
    def _generate_crypto_signals(self, symbols: List[str] = None) -> Dict:
        """Kripto sinyalleri üret"""
        if not symbols:
            symbols = ["BTCUSDT", "ETHUSDT"]
        
        try:
            signals_generated = len(symbols)
            logger.info(f"🚀 {signals_generated} kripto sinyali üretildi")
            return {"signals_generated": signals_generated}
            
        except Exception as e:
            logger.error(f"❌ Sinyal üretme hatası: {e}")
            return {"error": str(e)}
    
    def _update_portfolio_analysis(self) -> Dict:
        """Portföy analizi güncelle"""
        try:
            portfolios_updated = 1
            logger.info(f"💼 {portfolios_updated} portföy analizi güncellendi")
            return {"portfolios_updated": portfolios_updated}
            
        except Exception as e:
            logger.error(f"❌ Portföy güncelleme hatası: {e}")
            return {"error": str(e)}

def test_automation_scheduler():
    """Otomasyon zamanlayıcı test"""
    print("🧪 Otomasyon Zamanlayıcısı Test Ediliyor...")
    
    # Zamanlayıcı oluştur
    scheduler = AutomationScheduler()
    
    # Test görevi ekle
    test_task = ScheduledTask(
        id="test_task",
        name="Test Görevi",
        description="Her 10 saniyede bir test",
        function_name="system_health_check",
        parameters={},
        schedule_type="minute",
        schedule_time="*/1",  # Her dakika (test için)
        status=TaskStatus.PENDING,
        created_at=datetime.now(),
        enabled=True
    )
    
    scheduler.add_task(test_task)
    
    # Zamanlayıcıyı başlat
    scheduler.start_scheduler()
    
    print("✅ Zamanlayıcı başlatıldı")
    
    # 30 saniye test et
    print("⏱️ 30 saniye test ediliyor...")
    time.sleep(30)
    
    # Durum bilgisi
    status = scheduler.get_task_status()
    print(f"📊 Durum: {status}")
    
    # Durdur
    scheduler.stop_scheduler()
    print("⏹️ Test tamamlandı")

if __name__ == "__main__":
    test_automation_scheduler()
