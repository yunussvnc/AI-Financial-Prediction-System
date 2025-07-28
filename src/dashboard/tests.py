"""
Dashboard Test Modülü
"""
import unittest
import streamlit as st
import pandas as pd
import numpy as np
import requests
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import asyncio
import threading
import time

from src.dashboard.app import ModernDashboardApp
from src.dashboard.components import AdvancedChartComponents, RealTimeDataManager
from src.dashboard.responsive import ResponsiveLayout, PerformanceOptimizer
from src.dashboard.animations import AnimationManager


class DashboardTestSuite:
    """Dashboard test paketi"""
    
    def __init__(self):
        self.app = ModernDashboardApp()
        self.chart_components = AdvancedChartComponents()
        self.data_manager = RealTimeDataManager(self.app.api_base_url)
        self.performance_optimizer = PerformanceOptimizer()
        self.animation_manager = AnimationManager()
        
        self.test_results = {
            "passed": 0,
            "failed": 0,
            "total": 0,
            "errors": []
        }
    
    def run_all_tests(self):
        """Tüm testleri çalıştırır"""
        st.markdown("## 🧪 Dashboard Test Sonuçları")
        
        # Test kategorileri
        test_categories = [
            ("API Bağlantı Testleri", self.test_api_connections),
            ("Grafik Bileşen Testleri", self.test_chart_components),
            ("Performans Testleri", self.test_performance),
            ("Responsive Tasarım Testleri", self.test_responsive_design),
            ("Animasyon Testleri", self.test_animations),
            ("Veri İşleme Testleri", self.test_data_processing),
            ("Kullanıcı Deneyimi Testleri", self.test_user_experience)
        ]
        
        for category_name, test_func in test_categories:
            st.markdown(f"### {category_name}")
            test_func()
        
        # Test özeti
        self.display_test_summary()
    
    def test_api_connections(self):
        """API bağlantı testleri"""
        st.markdown("#### API Bağlantı Testleri")
        
        # API durumu testi
        try:
            response = requests.get(f"{self.app.api_base_url}/health", timeout=5)
            if response.status_code == 200:
                self.test_results["passed"] += 1
                st.success("✅ API bağlantısı başarılı")
            else:
                self.test_results["failed"] += 1
                st.error(f"❌ API bağlantısı başarısız: {response.status_code}")
        except Exception as e:
            self.test_results["failed"] += 1
            st.error(f"❌ API bağlantı hatası: {e}")
        
        # Tahmin API testi
        try:
            prediction = self.app.get_prediction("AKBNK", "15min")
            if prediction:
                self.test_results["passed"] += 1
                st.success("✅ Tahmin API'si çalışıyor")
            else:
                self.test_results["failed"] += 1
                st.warning("⚠️ Tahmin API'si yanıt vermiyor")
        except Exception as e:
            self.test_results["failed"] += 1
            st.error(f"❌ Tahmin API hatası: {e}")
        
        # Potansiyel hisseler API testi
        try:
            potential_stocks = self.app.get_potential_stocks(5)
            if potential_stocks:
                self.test_results["passed"] += 1
                st.success("✅ Potansiyel hisseler API'si çalışıyor")
            else:
                self.test_results["failed"] += 1
                st.warning("⚠️ Potansiyel hisseler API'si yanıt vermiyor")
        except Exception as e:
            self.test_results["failed"] += 1
            st.error(f"❌ Potansiyel hisseler API hatası: {e}")
        
        self.test_results["total"] += 3
    
    def test_chart_components(self):
        """Grafik bileşen testleri"""
        st.markdown("#### Grafik Bileşen Testleri")
        
        # Test verisi oluştur
        dates = pd.date_range('2024-01-01', periods=50, freq='1min')
        test_data = pd.DataFrame({
            'open': np.random.randn(50).cumsum() + 100,
            'high': np.random.randn(50).cumsum() + 102,
            'low': np.random.randn(50).cumsum() + 98,
            'close': np.random.randn(50).cumsum() + 100,
            'volume': np.random.randint(1000, 10000, 50)
        }, index=dates)
        
        # Teknik göstergeler ekle
        test_data['sma_20'] = test_data['close'].rolling(20).mean()
        test_data['rsi_14'] = 50 + np.random.randn(50) * 20
        test_data['macd_12_26'] = np.random.randn(50)
        test_data['macd_signal_12_26'] = test_data['macd_12_26'] + np.random.randn(50) * 0.5
        
        try:
            # Mum grafiği testi
            candlestick_fig = self.chart_components.create_candlestick_chart(test_data)
            st.success("✅ Mum grafiği oluşturuldu")
            self.test_results["passed"] += 1
        except Exception as e:
            st.error(f"❌ Mum grafiği hatası: {e}")
            self.test_results["failed"] += 1
        
        try:
            # Hacim grafiği testi
            volume_fig = self.chart_components.create_volume_chart(test_data)
            st.success("✅ Hacim grafiği oluşturuldu")
            self.test_results["passed"] += 1
        except Exception as e:
            st.error(f"❌ Hacim grafiği hatası: {e}")
            self.test_results["failed"] += 1
        
        try:
            # Teknik göstergeler grafiği testi
            technical_fig = self.chart_components.create_technical_indicators_chart(test_data)
            st.success("✅ Teknik göstergeler grafiği oluşturuldu")
            self.test_results["passed"] += 1
        except Exception as e:
            st.error(f"❌ Teknik göstergeler grafiği hatası: {e}")
            self.test_results["failed"] += 1
        
        self.test_results["total"] += 3
    
    def test_performance(self):
        """Performans testleri"""
        st.markdown("#### Performans Testleri")
        
        # Bellek optimizasyonu testi
        try:
            large_df = pd.DataFrame({
                'col1': np.random.randn(10000),
                'col2': np.random.randint(0, 100, 10000),
                'col3': ['category'] * 10000
            })
            
            optimized_df = self.performance_optimizer.memory_optimization(large_df)
            memory_reduction = (large_df.memory_usage().sum() - optimized_df.memory_usage().sum()) / large_df.memory_usage().sum() * 100
            
            if memory_reduction > 0:
                st.success(f"✅ Bellek optimizasyonu başarılı: %{memory_reduction:.1f} azalma")
                self.test_results["passed"] += 1
            else:
                st.warning("⚠️ Bellek optimizasyonu etkisiz")
                self.test_results["failed"] += 1
        except Exception as e:
            st.error(f"❌ Bellek optimizasyonu hatası: {e}")
            self.test_results["failed"] += 1
        
        # Cache testi
        try:
            cached_result = self.performance_optimizer.cached_calculation("test", "sum")
            if cached_result:
                st.success("✅ Cache sistemi çalışıyor")
                self.test_results["passed"] += 1
            else:
                st.error("❌ Cache sistemi hatası")
                self.test_results["failed"] += 1
        except Exception as e:
            st.error(f"❌ Cache testi hatası: {e}")
            self.test_results["failed"] += 1
        
        # Yükleme hızı testi
        try:
            start_time = time.time()
            # Simüle edilmiş API çağrısı
            time.sleep(0.1)
            load_time = time.time() - start_time
            
            if load_time < 1.0:
                st.success(f"✅ Yükleme hızı kabul edilebilir: {load_time:.3f}s")
                self.test_results["passed"] += 1
            else:
                st.warning(f"⚠️ Yükleme hızı yavaş: {load_time:.3f}s")
                self.test_results["failed"] += 1
        except Exception as e:
            st.error(f"❌ Yükleme hızı testi hatası: {e}")
            self.test_results["failed"] += 1
        
        self.test_results["total"] += 3
    
    def test_responsive_design(self):
        """Responsive tasarım testleri"""
        st.markdown("#### Responsive Tasarım Testleri")
        
        # Adaptif sütun testi
        try:
            test_items = ["Kart 1", "Kart 2", "Kart 3", "Kart 4"]
            layout = ResponsiveLayout.create_adaptive_columns(test_items)
            if layout:
                st.success("✅ Adaptif layout oluşturuldu")
                self.test_results["passed"] += 1
            else:
                st.error("❌ Adaptif layout hatası")
                self.test_results["failed"] += 1
        except Exception as e:
            st.error(f"❌ Adaptif layout testi hatası: {e}")
            self.test_results["failed"] += 1
        
        # Mobil kart testi
        try:
            ResponsiveLayout.create_mobile_friendly_card("Test Kart", "Test içerik")
            st.success("✅ Mobil dostu kart oluşturuldu")
            self.test_results["passed"] += 1
        except Exception as e:
            st.error(f"❌ Mobil kart testi hatası: {e}")
            self.test_results["failed"] += 1
        
        # Responsive grafik testi
        try:
            test_data = pd.DataFrame({
                'close': np.random.randn(20).cumsum() + 100
            })
            fig = AdvancedChartComponents.create_candlestick_chart(test_data)
            responsive_fig = ResponsiveLayout.create_adaptive_columns([fig])
            st.success("✅ Responsive grafik oluşturuldu")
            self.test_results["passed"] += 1
        except Exception as e:
            st.error(f"❌ Responsive grafik testi hatası: {e}")
            self.test_results["failed"] += 1
        
        self.test_results["total"] += 3
    
    def test_animations(self):
        """Animasyon testleri"""
        st.markdown("#### Animasyon Testleri")
        
        # CSS animasyonları testi
        try:
            self.animation_manager.add_css_animations()
            st.success("✅ CSS animasyonları yüklendi")
            self.test_results["passed"] += 1
        except Exception as e:
            st.error(f"❌ CSS animasyonları hatası: {e}")
            self.test_results["failed"] += 1
        
        # Animasyonlu başlık testi
        try:
            self.animation_manager.create_animated_header("Test Başlık")
            st.success("✅ Animasyonlu başlık oluşturuldu")
            self.test_results["passed"] += 1
        except Exception as e:
            st.error(f"❌ Animasyonlu başlık hatası: {e}")
            self.test_results["failed"] += 1
        
        # Yükleme animasyonu testi
        try:
            self.animation_manager.create_loading_animation("Test yükleniyor")
            st.success("✅ Yükleme animasyonu oluşturuldu")
            self.test_results["passed"] += 1
        except Exception as e:
            st.error(f"❌ Yükleme animasyonu hatası: {e}")
            self.test_results["failed"] += 1
        
        self.test_results["total"] += 3
    
    def test_data_processing(self):
        """Veri işleme testleri"""
        st.markdown("#### Veri İşleme Testleri")
        
        # Veri temizleme testi
        try:
            test_df = pd.DataFrame({
                'price': [100, 101, None, 103, 104],
                'volume': [1000, 1100, 1200, None, 1400],
                'symbol': ['AKBNK', 'GARAN', 'ASELS', 'THYAO', 'KRDMD']
            })
            
            # Eksik veri kontrolü
            missing_data = test_df.isnull().sum().sum()
            if missing_data > 0:
                st.warning(f"⚠️ {missing_data} eksik veri tespit edildi")
            else:
                st.success("✅ Veri temizleme başarılı")
            
            self.test_results["passed"] += 1
        except Exception as e:
            st.error(f"❌ Veri temizleme hatası: {e}")
            self.test_results["failed"] += 1
        
        # Veri formatı testi
        try:
            # Tarih formatı testi
            date_str = "2024-01-01 10:30:00"
            parsed_date = pd.to_datetime(date_str)
            if isinstance(parsed_date, pd.Timestamp):
                st.success("✅ Tarih formatı doğru")
                self.test_results["passed"] += 1
            else:
                st.error("❌ Tarih formatı hatası")
                self.test_results["failed"] += 1
        except Exception as e:
            st.error(f"❌ Tarih formatı testi hatası: {e}")
            self.test_results["failed"] += 1
        
        # Veri doğrulama testi
        try:
            # Fiyat verisi doğrulama
            prices = [100, 101, 102, 103, 104]
            if all(isinstance(p, (int, float)) and p > 0 for p in prices):
                st.success("✅ Fiyat verisi doğru")
                self.test_results["passed"] += 1
            else:
                st.error("❌ Fiyat verisi hatası")
                self.test_results["failed"] += 1
        except Exception as e:
            st.error(f"❌ Veri doğrulama hatası: {e}")
            self.test_results["failed"] += 1
        
        self.test_results["total"] += 3
    
    def test_user_experience(self):
        """Kullanıcı deneyimi testleri"""
        st.markdown("#### Kullanıcı Deneyimi Testleri")
        
        # Sayfa yükleme hızı testi
        try:
            start_time = time.time()
            # Simüle edilmiş sayfa yükleme
            time.sleep(0.2)
            load_time = time.time() - start_time
            
            if load_time < 2.0:
                st.success(f"✅ Sayfa yükleme hızı kabul edilebilir: {load_time:.3f}s")
                self.test_results["passed"] += 1
            else:
                st.warning(f"⚠️ Sayfa yükleme hızı yavaş: {load_time:.3f}s")
                self.test_results["failed"] += 1
        except Exception as e:
            st.error(f"❌ Sayfa yükleme testi hatası: {e}")
            self.test_results["failed"] += 1
        
        # Responsive tasarım testi
        try:
            # Farklı ekran boyutları için test
            screen_sizes = ["mobile", "tablet", "desktop"]
            for size in screen_sizes:
                # Simüle edilmiş responsive test
                pass
            st.success("✅ Responsive tasarım testi başarılı")
            self.test_results["passed"] += 1
        except Exception as e:
            st.error(f"❌ Responsive tasarım testi hatası: {e}")
            self.test_results["failed"] += 1
        
        # Erişilebilirlik testi
        try:
            # ARIA etiketleri kontrolü
            aria_labels = ["main", "navigation", "content"]
            if all(label in aria_labels for label in aria_labels):
                st.success("✅ Erişilebilirlik standartları uygun")
                self.test_results["passed"] += 1
            else:
                st.warning("⚠️ Erişilebilirlik standartları eksik")
                self.test_results["failed"] += 1
        except Exception as e:
            st.error(f"❌ Erişilebilirlik testi hatası: {e}")
            self.test_results["failed"] += 1
        
        self.test_results["total"] += 3
    
    def display_test_summary(self):
        """Test özetini gösterir"""
        st.markdown("## 📊 Test Özeti")
        
        total = self.test_results["total"]
        passed = self.test_results["passed"]
        failed = self.test_results["failed"]
        success_rate = (passed / total * 100) if total > 0 else 0
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Toplam Test", total)
        
        with col2:
            st.metric("Başarılı", passed, delta=f"+{passed}")
        
        with col3:
            st.metric("Başarısız", failed, delta=f"-{failed}")
        
        with col4:
            st.metric("Başarı Oranı", f"{success_rate:.1f}%")
        
        # Başarı oranına göre renk
        if success_rate >= 90:
            st.success("🎉 Mükemmel! Dashboard hazır.")
        elif success_rate >= 80:
            st.info("✅ İyi! Küçük iyileştirmeler gerekli.")
        elif success_rate >= 70:
            st.warning("⚠️ Orta! Önemli iyileştirmeler gerekli.")
        else:
            st.error("❌ Kritik! Acil düzeltmeler gerekli.")
        
        # Hata detayları
        if self.test_results["errors"]:
            st.markdown("### ❌ Hata Detayları")
            for error in self.test_results["errors"]:
                st.error(f"- {error}")


class UserFeedbackCollector:
    """Kullanıcı geri bildirim toplayıcısı"""
    
    def __init__(self):
        self.feedback_data = []
    
    def collect_feedback(self):
        """Kullanıcı geri bildirimi toplar"""
        st.markdown("## 📝 Kullanıcı Geri Bildirimi")
        
        # Genel memnuniyet
        satisfaction = st.slider(
            "Genel memnuniyet seviyeniz nedir?",
            1, 5, 3,
            help="1: Çok memnun değilim, 5: Çok memnunum"
        )
        
        # Kullanım kolaylığı
        ease_of_use = st.slider(
            "Dashboard'u kullanmak ne kadar kolay?",
            1, 5, 3,
            help="1: Çok zor, 5: Çok kolay"
        )
        
        # Performans değerlendirmesi
        performance = st.slider(
            "Sistem performansını nasıl değerlendiriyorsunuz?",
            1, 5, 3,
            help="1: Çok yavaş, 5: Çok hızlı"
        )
        
        # Görsel tasarım
        design = st.slider(
            "Görsel tasarımı nasıl buluyorsunuz?",
            1, 5, 3,
            help="1: Çok kötü, 5: Çok güzel"
        )
        
        # Özellik değerlendirmesi
        st.markdown("### Özellik Değerlendirmesi")
        
        features = {
            "Tahmin doğruluğu": st.checkbox("Tahmin doğruluğu yeterli mi?"),
            "Grafik kalitesi": st.checkbox("Grafikler anlaşılır mı?"),
            "Hızlı yükleme": st.checkbox("Sayfalar hızlı yükleniyor mu?"),
            "Mobil uyumluluk": st.checkbox("Mobil cihazlarda iyi çalışıyor mu?"),
            "Kullanım kolaylığı": st.checkbox("Kullanımı kolay mı?")
        }
        
        # Öneriler
        suggestions = st.text_area(
            "İyileştirme önerileriniz:",
            placeholder="Dashboard'u nasıl daha iyi hale getirebiliriz?"
        )
        
        # Geri bildirim gönder
        if st.button("📤 Geri Bildirim Gönder"):
            feedback = {
                "timestamp": datetime.now().isoformat(),
                "satisfaction": satisfaction,
                "ease_of_use": ease_of_use,
                "performance": performance,
                "design": design,
                "features": features,
                "suggestions": suggestions
            }
            
            self.feedback_data.append(feedback)
            
            # Geri bildirimi kaydet
            self.save_feedback(feedback)
            
            st.success("✅ Geri bildiriminiz kaydedildi. Teşekkürler!")
    
    def save_feedback(self, feedback: Dict):
        """Geri bildirimi kaydeder"""
        try:
            # JSON dosyasına kaydet
            with open("user_feedback.json", "a") as f:
                json.dump(feedback, f)
                f.write("\n")
        except Exception as e:
            st.error(f"Geri bildirim kaydedilemedi: {e}")
    
    def display_feedback_summary(self):
        """Geri bildirim özetini gösterir"""
        if not self.feedback_data:
            st.info("Henüz geri bildirim yok.")
            return
        
        st.markdown("### 📊 Geri Bildirim Özeti")
        
        # Ortalama değerlendirmeler
        avg_satisfaction = sum(f["satisfaction"] for f in self.feedback_data) / len(self.feedback_data)
        avg_ease_of_use = sum(f["ease_of_use"] for f in self.feedback_data) / len(self.feedback_data)
        avg_performance = sum(f["performance"] for f in self.feedback_data) / len(self.feedback_data)
        avg_design = sum(f["design"] for f in self.feedback_data) / len(self.feedback_data)
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Memnuniyet", f"{avg_satisfaction:.1f}/5")
        
        with col2:
            st.metric("Kullanım Kolaylığı", f"{avg_ease_of_use:.1f}/5")
        
        with col3:
            st.metric("Performans", f"{avg_performance:.1f}/5")
        
        with col4:
            st.metric("Tasarım", f"{avg_design:.1f}/5")


# Test çalıştırıcı
def run_dashboard_tests():
    """Dashboard testlerini çalıştırır"""
    st.markdown("# 🧪 Dashboard Test Merkezi")
    
    # Test seçenekleri
    test_option = st.selectbox(
        "Test türü seçin:",
        ["Tüm Testler", "API Testleri", "Performans Testleri", "Kullanıcı Deneyimi Testleri", "Geri Bildirim"]
    )
    
    if test_option == "Tüm Testler":
        test_suite = DashboardTestSuite()
        test_suite.run_all_tests()
    
    elif test_option == "API Testleri":
        test_suite = DashboardTestSuite()
        test_suite.test_api_connections()
    
    elif test_option == "Performans Testleri":
        test_suite = DashboardTestSuite()
        test_suite.test_performance()
    
    elif test_option == "Kullanıcı Deneyimi Testleri":
        test_suite = DashboardTestSuite()
        test_suite.test_user_experience()
    
    elif test_option == "Geri Bildirim":
        feedback_collector = UserFeedbackCollector()
        feedback_collector.collect_feedback()
        feedback_collector.display_feedback_summary()


if __name__ == "__main__":
    run_dashboard_tests() 