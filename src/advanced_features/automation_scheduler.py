"""
⏰ Zamanlanmış Görevler ve Otomasyon Sistemi
Cron benzeri zamanlanmış işlemler ve bot otomasyonu
"""

import schedule
import time
import threading
from datetime import datetime, timedelta
import json
import os
import logging
from typing import Dict, List, Callable, Optional
import pandas as pd

class AdvancedScheduler:
    """Gelişmiş zamanlama sistemi"""
    
    def __init__(self, config_file: str = "config/scheduler_config.json"):
        self.config_file = config_file
        self.running = False
        self.jobs = {}
        self.job_history = []
        self.logger = self._setup_logger()
        
        # Konfig dosyası yoksa oluştur
        os.makedirs(os.path.dirname(config_file), exist_ok=True)
        self.load_config()
        
    def _setup_logger(self):
        """Logger kurulumu"""
        logger = logging.getLogger('AdvancedScheduler')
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
                    config = json.load(f)
                    self.jobs = config.get('jobs', {})
                    self.logger.info(f"✅ {len(self.jobs)} zamanlama konfigürasyonu yüklendi")
            else:
                self.create_default_config()
                
        except Exception as e:
            self.logger.error(f"❌ Konfig yükleme hatası: {e}")
            self.create_default_config()
    
    def create_default_config(self):
        """Varsayılan konfigurasyon oluştur"""
        default_config = {
            "jobs": {
                "market_analysis": {
                    "schedule": "daily_at",
                    "time": "09:00",
                    "enabled": True,
                    "description": "Günlük piyasa analizi",
                    "function": "daily_market_analysis"
                },
                "portfolio_update": {
                    "schedule": "every_minutes",
                    "interval": 15,
                    "enabled": True,
                    "description": "15 dakikada bir portföy güncelleme",
                    "function": "update_portfolio"
                },
                "risk_check": {
                    "schedule": "every_hours",
                    "interval": 2,
                    "enabled": True,
                    "description": "2 saatte bir risk kontrolü",
                    "function": "risk_management_check"
                },
                "weekly_report": {
                    "schedule": "weekly_on",
                    "day": "sunday",
                    "time": "20:00",
                    "enabled": True,
                    "description": "Haftalık rapor",
                    "function": "generate_weekly_report"
                }
            }
        }
        
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(default_config, f, indent=2, ensure_ascii=False)
        
        self.jobs = default_config['jobs']
        self.logger.info("✅ Varsayılan konfigurasyon oluşturuldu")
    
    def add_job(self, job_id: str, schedule_type: str, function_callback: Callable, 
                enabled: bool = True, **kwargs):
        """Yeni görev ekle"""
        try:
            job_config = {
                "schedule": schedule_type,
                "enabled": enabled,
                "function": function_callback.__name__,
                "callback": function_callback,
                **kwargs
            }
            
            self.jobs[job_id] = job_config
            
            # Schedule'a ekle
            if enabled:
                self._schedule_job(job_id, job_config)
            
            self.logger.info(f"✅ Görev eklendi: {job_id}")
            
        except Exception as e:
            self.logger.error(f"❌ Görev ekleme hatası: {e}")
    
    def _schedule_job(self, job_id: str, job_config: Dict):
        """Görevi schedule'a ekle"""
        try:
            callback = job_config.get('callback')
            if not callback:
                self.logger.warning(f"❌ {job_id} için callback bulunamadı")
                return
            
            schedule_type = job_config['schedule']
            
            if schedule_type == "daily_at":
                time_str = job_config.get('time', '09:00')
                schedule.every().day.at(time_str).do(self._execute_job, job_id, callback)
                
            elif schedule_type == "every_minutes":
                interval = job_config.get('interval', 15)
                schedule.every(interval).minutes.do(self._execute_job, job_id, callback)
                
            elif schedule_type == "every_hours":
                interval = job_config.get('interval', 1)
                schedule.every(interval).hours.do(self._execute_job, job_id, callback)
                
            elif schedule_type == "weekly_on":
                day = job_config.get('day', 'monday')
                time_str = job_config.get('time', '09:00')
                getattr(schedule.every(), day).at(time_str).do(self._execute_job, job_id, callback)
                
            elif schedule_type == "cron_like":
                # Basit cron benzeri syntax
                cron_expr = job_config.get('cron', '0 9 * * *')  # Her gün 09:00
                self._parse_cron_expression(cron_expr, job_id, callback)
            
            self.logger.info(f"✅ {job_id} zamanlandı: {schedule_type}")
            
        except Exception as e:
            self.logger.error(f"❌ Görev zamanlama hatası: {e}")
    
    def _execute_job(self, job_id: str, callback: Callable):
        """Görevi çalıştır"""
        try:
            start_time = datetime.now()
            self.logger.info(f"🚀 Görev başlatılıyor: {job_id}")
            
            # Callback'i çalıştır
            result = callback()
            
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            # Geçmişe kaydet
            job_record = {
                'job_id': job_id,
                'start_time': start_time.isoformat(),
                'end_time': end_time.isoformat(),
                'duration': duration,
                'status': 'success',
                'result': str(result) if result else 'completed'
            }
            
            self.job_history.append(job_record)
            
            # Son 100 kaydı tut
            if len(self.job_history) > 100:
                self.job_history = self.job_history[-100:]
            
            self.logger.info(f"✅ Görev tamamlandı: {job_id} ({duration:.2f}s)")
            
        except Exception as e:
            self.logger.error(f"❌ Görev çalıştırma hatası ({job_id}): {e}")
            
            # Hata kaydı
            job_record = {
                'job_id': job_id,
                'start_time': datetime.now().isoformat(),
                'status': 'error',
                'error': str(e)
            }
            
            self.job_history.append(job_record)
    
    def start_scheduler(self):
        """Zamanlanmış görevleri başlat"""
        try:
            self.running = True
            
            # Mevcut görevleri schedule'a ekle
            for job_id, job_config in self.jobs.items():
                if job_config.get('enabled', True):
                    self._schedule_job(job_id, job_config)
            
            def run_scheduler():
                while self.running:
                    schedule.run_pending()
                    time.sleep(1)
            
            # Thread'de çalıştır
            scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
            scheduler_thread.start()
            
            self.logger.info("⏰ Zamanlanmış görevler başlatıldı")
            
        except Exception as e:
            self.logger.error(f"❌ Scheduler başlatma hatası: {e}")
    
    def stop_scheduler(self):
        """Zamanlanmış görevleri durdur"""
        self.running = False
        schedule.clear()
        self.logger.info("⏸️ Zamanlanmış görevler durduruldu")
    
    def get_job_status(self) -> Dict:
        """Görev durumlarını getir"""
        return {
            'total_jobs': len(self.jobs),
            'enabled_jobs': len([j for j in self.jobs.values() if j.get('enabled', True)]),
            'recent_executions': self.job_history[-10:],  # Son 10 çalıştırma
            'running': self.running
        }

class TradingAutomation:
    """Trading otomasyonu"""
    
    def __init__(self, crypto_bot=None, ai_generator=None):
        self.crypto_bot = crypto_bot
        self.ai_generator = ai_generator
        self.logger = self._setup_logger()
        self.positions = {}
        self.trading_enabled = False
        
    def _setup_logger(self):
        """Logger kurulumu"""
        logger = logging.getLogger('TradingAutomation')
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            
        return logger
    
    def enable_trading(self, enabled: bool = True):
        """Otomatik trading'i aktif/pasif yap"""
        self.trading_enabled = enabled
        status = "aktif" if enabled else "pasif"
        self.logger.info(f"🔄 Otomatik trading {status}")
    
    def daily_market_analysis(self):
        """Günlük piyasa analizi"""
        try:
            self.logger.info("📊 Günlük piyasa analizi başlatılıyor...")
            
            if not self.crypto_bot:
                self.logger.warning("❌ Crypto bot mevcut değil")
                return "Crypto bot bulunamadı"
            
            # Popüler kripto paraları analiz et
            symbols = ['BTCUSDT', 'ETHUSDT', 'ADAUSDT', 'DOTUSDT', 'LINKUSDT']
            analysis_results = []
            
            for symbol in symbols:
                try:
                    # Veri al
                    df = self.crypto_bot.get_crypto_data(symbol, "1h", 100)
                    
                    if df is not None and len(df) > 0:
                        # Teknik analiz
                        df = self.crypto_bot.calculate_technical_indicators(df)
                        signal = self.crypto_bot.generate_trading_signal(df, symbol)
                        
                        # AI tahmin varsa ekle
                        if self.ai_generator:
                            ai_signal = self.ai_generator.predict_signal(df, symbol)
                            signal['ai_prediction'] = ai_signal
                        
                        analysis_results.append(signal)
                        
                        self.logger.info(f"✅ {symbol}: {signal['action']} (%{signal['confidence']})")
                        
                except Exception as e:
                    self.logger.error(f"❌ {symbol} analiz hatası: {e}")
            
            # Sonuçları kaydet
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            results_file = f"data/daily_analysis_{timestamp}.json"
            
            os.makedirs("data", exist_ok=True)
            with open(results_file, 'w', encoding='utf-8') as f:
                json.dump(analysis_results, f, indent=2, ensure_ascii=False, default=str)
            
            self.logger.info(f"📄 Analiz sonuçları kaydedildi: {results_file}")
            return f"Günlük analiz tamamlandı - {len(analysis_results)} sembol"
            
        except Exception as e:
            self.logger.error(f"❌ Günlük analiz hatası: {e}")
            return f"Hata: {e}"
    
    def update_portfolio(self):
        """Portföy güncelleme"""
        try:
            self.logger.info("💼 Portföy güncelleniyor...")
            
            if not self.crypto_bot:
                return "Crypto bot bulunamadı"
            
            # Hesap bilgilerini al (eğer API izin veriyorsa)
            try:
                account_info = self.crypto_bot.client.get_account()
                balances = {b['asset']: float(b['free']) for b in account_info['balances'] 
                           if float(b['free']) > 0}
                
                self.logger.info(f"💰 Bakiyeler güncellendi: {len(balances)} asset")
                
                # Portföy dosyasına kaydet
                portfolio_file = "data/portfolio_snapshot.json"
                portfolio_data = {
                    'timestamp': datetime.now().isoformat(),
                    'balances': balances,
                    'total_assets': len(balances)
                }
                
                with open(portfolio_file, 'w', encoding='utf-8') as f:
                    json.dump(portfolio_data, f, indent=2, ensure_ascii=False)
                
                return f"Portföy güncellendi - {len(balances)} asset"
                
            except Exception as e:
                self.logger.warning(f"⚠️ Hesap bilgisi alınamadı: {e}")
                return "Hesap bilgisi izni gerekli"
            
        except Exception as e:
            self.logger.error(f"❌ Portföy güncelleme hatası: {e}")
            return f"Hata: {e}"
    
    def risk_management_check(self):
        """Risk yönetimi kontrolü"""
        try:
            self.logger.info("⚠️ Risk kontrolü yapılıyor...")
            
            # Risk parametreleri
            max_drawdown = 0.05  # %5 maksimum kayıp
            max_position_size = 0.1  # Toplam bakiyenin %10'u
            
            risk_alerts = []
            
            # Pozisyon kontrolleri
            for symbol, position in self.positions.items():
                position_pnl = position.get('unrealized_pnl', 0)
                position_size = position.get('size', 0)
                
                # Kayıp kontrolü
                if position_pnl < -max_drawdown:
                    risk_alerts.append(f"⚠️ {symbol}: Aşırı kayıp {position_pnl:.2%}")
                
                # Pozisyon büyüklüğü kontrolü
                if position_size > max_position_size:
                    risk_alerts.append(f"⚠️ {symbol}: Aşırı pozisyon büyüklüğü {position_size:.2%}")
            
            # Piyasa volatilitesi kontrolü
            if self.crypto_bot:
                btc_df = self.crypto_bot.get_crypto_data('BTCUSDT', '1h', 24)
                if btc_df is not None:
                    btc_volatility = btc_df['close'].pct_change().std() * 100
                    
                    if btc_volatility > 5:  # %5'ten fazla volatilite
                        risk_alerts.append(f"⚠️ Yüksek piyasa volatilitesi: {btc_volatility:.2f}%")
            
            # Risk uyarıları varsa logla
            if risk_alerts:
                for alert in risk_alerts:
                    self.logger.warning(alert)
                return f"Risk uyarıları: {len(risk_alerts)}"
            else:
                self.logger.info("✅ Risk seviyesi normal")
                return "Risk seviyesi normal"
            
        except Exception as e:
            self.logger.error(f"❌ Risk kontrolü hatası: {e}")
            return f"Hata: {e}"
    
    def generate_weekly_report(self):
        """Haftalık rapor oluştur"""
        try:
            self.logger.info("📈 Haftalık rapor oluşturuluyor...")
            
            # Son haftalık verileri topla
            end_date = datetime.now()
            start_date = end_date - timedelta(days=7)
            
            report_data = {
                'period': {
                    'start': start_date.isoformat(),
                    'end': end_date.isoformat()
                },
                'analysis_count': 0,
                'trading_signals': {'ALIM': 0, 'SATIM': 0, 'BEKLEMEDİ': 0},
                'top_performers': [],
                'summary': ''
            }
            
            # Veri dosyalarını tara
            data_dir = "data"
            if os.path.exists(data_dir):
                for filename in os.listdir(data_dir):
                    if filename.startswith('daily_analysis_') and filename.endswith('.json'):
                        try:
                            file_path = os.path.join(data_dir, filename)
                            with open(file_path, 'r', encoding='utf-8') as f:
                                analysis_data = json.load(f)
                                
                            report_data['analysis_count'] += len(analysis_data)
                            
                            # Sinyal sayılarını topla
                            for signal in analysis_data:
                                action = signal.get('action', 'BEKLEMEDİ')
                                report_data['trading_signals'][action] += 1
                                
                        except Exception as e:
                            self.logger.warning(f"⚠️ Dosya okuma hatası: {filename}")
            
            # Özet oluştur
            total_signals = sum(report_data['trading_signals'].values())
            if total_signals > 0:
                alim_oran = report_data['trading_signals']['ALIM'] / total_signals * 100
                satim_oran = report_data['trading_signals']['SATIM'] / total_signals * 100
                
                report_data['summary'] = f"""
                Haftalık Özet:
                • Toplam analiz: {report_data['analysis_count']}
                • Toplam sinyal: {total_signals}
                • ALIM sinyali: %{alim_oran:.1f}
                • SATIM sinyali: %{satim_oran:.1f}
                • BEKLEMEDİ: %{100-alim_oran-satim_oran:.1f}
                """
            
            # Raporu kaydet
            report_file = f"data/weekly_report_{end_date.strftime('%Y%m%d')}.json"
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(report_data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"📄 Haftalık rapor oluşturuldu: {report_file}")
            return "Haftalık rapor tamamlandı"
            
        except Exception as e:
            self.logger.error(f"❌ Haftalık rapor hatası: {e}")
            return f"Hata: {e}"

class AirflowIntegration:
    """Apache Airflow benzeri DAG sistemi"""
    
    def __init__(self):
        self.dags = {}
        self.logger = self._setup_logger()
        
    def _setup_logger(self):
        """Logger kurulumu"""
        logger = logging.getLogger('AirflowIntegration')
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            
        return logger
    
    def create_trading_dag(self, dag_id: str, schedule_interval: str = "0 9 * * *"):
        """Trading için DAG oluştur"""
        try:
            dag_config = {
                'dag_id': dag_id,
                'schedule_interval': schedule_interval,
                'tasks': [
                    {
                        'task_id': 'data_collection',
                        'function': 'collect_market_data',
                        'dependencies': []
                    },
                    {
                        'task_id': 'technical_analysis', 
                        'function': 'run_technical_analysis',
                        'dependencies': ['data_collection']
                    },
                    {
                        'task_id': 'ai_prediction',
                        'function': 'generate_ai_signals',
                        'dependencies': ['technical_analysis']
                    },
                    {
                        'task_id': 'risk_assessment',
                        'function': 'assess_risks',
                        'dependencies': ['ai_prediction']
                    },
                    {
                        'task_id': 'generate_report',
                        'function': 'create_analysis_report',
                        'dependencies': ['risk_assessment']
                    }
                ]
            }
            
            self.dags[dag_id] = dag_config
            self.logger.info(f"✅ DAG oluşturuldu: {dag_id}")
            
        except Exception as e:
            self.logger.error(f"❌ DAG oluşturma hatası: {e}")

# Test fonksiyonu
if __name__ == "__main__":
    print("⏰ Otomasyon Sistemi Test Ediliyor...")
    
    # Scheduler test
    scheduler = AdvancedScheduler()
    
    def test_job():
        print("🚀 Test görevi çalıştırıldı!")
        return "Test başarılı"
    
    scheduler.add_job("test_job", "every_minutes", test_job, interval=1)
    scheduler.start_scheduler()
    
    print("✅ Scheduler başlatıldı")
    
    # Trading automation test
    automation = TradingAutomation()
    result = automation.daily_market_analysis()
    print(f"✅ Market analizi: {result}")
    
    # DAG test
    airflow = AirflowIntegration()
    airflow.create_trading_dag("daily_trading_pipeline")
    print("✅ DAG oluşturuldu")
    
    print("\n🎉 Otomasyon sistemi başarıyla test edildi!")
    
    # Test için 5 saniye bekle
    time.sleep(5)
    scheduler.stop_scheduler()
