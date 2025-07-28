"""
AI Destekli Tüm Hisse ve Coin Tarayıcısı - Ana Çalıştırma Script'i
Bu script tüm hisseleri ve coinleri sürekli tarayarak anlık yükseliş trendlerini tespit eder
"""

from src.automation.scheduler import AutomationScheduler
import time
import logging
from datetime import datetime

# Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/trend_scanner.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def main():
    """Ana fonksiyon - Sürekli çalışan trend tarayıcısı"""
    print("🚀 AI DESTEKLI TÜM PİYASA TARAYICISI BAŞLATILIYOR...")
    print("=" * 60)
    print("📈 TÜM HİSSELER VE COİNLER ANLIK TAKİP EDİLİYOR")
    print("🚨 YÜKSELIŞ TRENDLERİ TESPİT EDİLDİĞİNDE BİLDİRİM GÖNDERİLECEK")
    print("=" * 60)
    
    # Zamanlayıcı oluştur
    scheduler = AutomationScheduler()
    
    try:
        # Zamanlayıcıyı başlat
        scheduler.start_scheduler()
        
        logger.info("🎯 Tüm piyasa tarayıcısı aktif!")
        logger.info("📊 Görevler:")
        logger.info("   • Her 2 dakikada: Anlık trend momentum taraması")
        logger.info("   • Her 15 dakikada: AI ile tam piyasa analizi")
        logger.info("   • Her 5 dakikada: Fiyat uyarı kontrolü")
        logger.info("   • Her saat: Kripto sinyal analizi")
        
        print("\n🔥 SİSTEM AKTİF - CTRL+C İLE DURDURABİLİRSİNİZ")
        print("📱 Telegram bildirimlerinizi kontrol edin!")
        
        # Sürekli çalıştır
        while True:
            # Durum bilgisi her 5 dakikada
            status = scheduler.get_task_status()
            
            current_time = datetime.now().strftime("%H:%M:%S")
            print(f"\n⏰ {current_time} - Sistem Durumu:")
            print(f"   📋 Toplam Görev: {status['total_tasks']}")
            print(f"   ✅ Aktif Görev: {status['enabled_tasks']}")
            print(f"   🔄 Çalışan Görev: {status['running_tasks']}")
            print(f"   ❌ Başarısız: {status['failed_tasks']}")
            
            # Son çalışan görevleri göster
            for task_id, task_info in status['tasks'].items():
                if task_info['last_run']:
                    last_run = task_info['last_run'][:19]  # Sadece tarih/saat
                    print(f"   📝 {task_info['name']}: Son çalışma {last_run}")
            
            # 5 dakika bekle
            time.sleep(300)
    
    except KeyboardInterrupt:
        print("\n\n🛑 Kullanıcı tarafından durduruldu...")
        logger.info("🛑 Trend tarayıcısı durduruldu")
        
    except Exception as e:
        logger.error(f"❌ Sistem hatası: {e}")
        print(f"❌ Hata: {e}")
        
    finally:
        # Temizlik
        scheduler.stop_scheduler()
        print("✅ Sistem güvenli bir şekilde kapatıldı")
        logger.info("✅ Sistem kapatıldı")

if __name__ == "__main__":
    main()
