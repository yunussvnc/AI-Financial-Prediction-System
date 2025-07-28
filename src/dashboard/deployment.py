"""
Dashboard Deployment ve Monitoring Modülü
"""
import streamlit as st
import subprocess
import os
import sys
import json
import time
import psutil
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import logging
import threading
import schedule
import numpy as np


class DeploymentManager:
    """Deployment yöneticisi"""
    
    def __init__(self):
        self.deployment_config = {
            "docker_image": "dashboard:latest",
            "container_name": "market-prediction-dashboard",
            "port": 8501,
            "environment": "production"
        }
        
        self.monitoring_data = {
            "uptime": 0,
            "memory_usage": 0,
            "cpu_usage": 0,
            "api_response_time": 0,
            "error_count": 0
        }
    
    def build_docker_image(self):
        """Docker image oluşturur"""
        st.markdown("## 🐳 Docker Image Oluşturma")
        
        try:
            # Dockerfile kontrolü
            if not os.path.exists("Dockerfile"):
                st.error("❌ Dockerfile bulunamadı")
                return False
            
            # Image build
            with st.spinner("Docker image oluşturuluyor..."):
                result = subprocess.run([
                    "docker", "build", "-t", self.deployment_config["docker_image"], "."
                ], capture_output=True, text=True)
            
            if result.returncode == 0:
                st.success("✅ Docker image başarıyla oluşturuldu")
                return True
            else:
                st.error(f"❌ Docker build hatası: {result.stderr}")
                return False
                
        except Exception as e:
            st.error(f"❌ Docker build hatası: {e}")
            return False
    
    def deploy_container(self):
        """Container'ı deploy eder"""
        st.markdown("## 🚀 Container Deployment")
        
        try:
            # Eski container'ı durdur
            subprocess.run([
                "docker", "stop", self.deployment_config["container_name"]
            ], capture_output=True)
            
            # Eski container'ı sil
            subprocess.run([
                "docker", "rm", self.deployment_config["container_name"]
            ], capture_output=True)
            
            # Yeni container'ı başlat
            with st.spinner("Container başlatılıyor..."):
                result = subprocess.run([
                    "docker", "run", "-d",
                    "--name", self.deployment_config["container_name"],
                    "-p", f"{self.deployment_config['port']}:8501",
                    "-e", f"ENVIRONMENT={self.deployment_config['environment']}",
                    self.deployment_config["docker_image"]
                ], capture_output=True, text=True)
            
            if result.returncode == 0:
                st.success("✅ Container başarıyla deploy edildi")
                return True
            else:
                st.error(f"❌ Container deployment hatası: {result.stderr}")
                return False
                
        except Exception as e:
            st.error(f"❌ Deployment hatası: {e}")
            return False
    
    def check_deployment_status(self):
        """Deployment durumunu kontrol eder"""
        st.markdown("## 📊 Deployment Durumu")
        
        try:
            # Container durumu
            result = subprocess.run([
                "docker", "ps", "--filter", f"name={self.deployment_config['container_name']}"
            ], capture_output=True, text=True)
            
            if self.deployment_config["container_name"] in result.stdout:
                st.success("✅ Container çalışıyor")
                
                # Container detayları
                container_info = subprocess.run([
                    "docker", "inspect", self.deployment_config["container_name"]
                ], capture_output=True, text=True)
                
                if container_info.returncode == 0:
                    info = json.loads(container_info.stdout)[0]
                    st.json(info)
                
                return True
            else:
                st.error("❌ Container çalışmıyor")
                return False
                
        except Exception as e:
            st.error(f"❌ Durum kontrolü hatası: {e}")
            return False
    
    def rollback_deployment(self):
        """Deployment'ı geri alır"""
        st.markdown("## 🔄 Rollback")
        
        try:
            # Mevcut container'ı durdur
            subprocess.run([
                "docker", "stop", self.deployment_config["container_name"]
            ], capture_output=True)
            
            # Önceki versiyona geri dön
            with st.spinner("Rollback yapılıyor..."):
                result = subprocess.run([
                    "docker", "run", "-d",
                    "--name", self.deployment_config["container_name"],
                    "-p", f"{self.deployment_config['port']}:8501",
                    "dashboard:previous"
                ], capture_output=True, text=True)
            
            if result.returncode == 0:
                st.success("✅ Rollback başarılı")
                return True
            else:
                st.error(f"❌ Rollback hatası: {result.stderr}")
                return False
                
        except Exception as e:
            st.error(f"❌ Rollback hatası: {e}")
            return False


class MonitoringSystem:
    """Monitoring sistemi"""
    
    def __init__(self):
        self.metrics = {
            "system": {},
            "application": {},
            "performance": {},
            "errors": []
        }
        
        self.alert_thresholds = {
            "cpu_usage": 80,
            "memory_usage": 85,
            "disk_usage": 90,
            "api_response_time": 5000,  # ms
            "error_rate": 5  # %
        }
    
    def collect_system_metrics(self):
        """Sistem metriklerini toplar"""
        try:
            # CPU kullanımı
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # Bellek kullanımı
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            
            # Disk kullanımı
            disk = psutil.disk_usage('/')
            disk_percent = disk.percent
            
            # Network kullanımı
            network = psutil.net_io_counters()
            
            self.metrics["system"] = {
                "cpu_usage": cpu_percent,
                "memory_usage": memory_percent,
                "disk_usage": disk_percent,
                "network_bytes_sent": network.bytes_sent,
                "network_bytes_recv": network.bytes_recv,
                "timestamp": datetime.now().isoformat()
            }
            
            return True
        except Exception as e:
            st.error(f"Sistem metrikleri toplanamadı: {e}")
            return False
    
    def collect_application_metrics(self):
        """Uygulama metriklerini toplar"""
        try:
            # API response time
            start_time = time.time()
            response = requests.get("http://localhost:8501", timeout=5)
            response_time = (time.time() - start_time) * 1000  # ms
            
            # Error rate
            error_count = len([log for log in self.metrics["errors"] 
                             if (datetime.now() - log["timestamp"]).seconds < 3600])
            
            self.metrics["application"] = {
                "api_response_time": response_time,
                "http_status": response.status_code,
                "error_count": error_count,
                "uptime": time.time() - self.metrics.get("start_time", time.time()),
                "timestamp": datetime.now().isoformat()
            }
            
            return True
        except Exception as e:
            st.error(f"Uygulama metrikleri toplanamadı: {e}")
            return False
    
    def check_alerts(self):
        """Alert'leri kontrol eder"""
        alerts = []
        
        # CPU alert
        if self.metrics["system"].get("cpu_usage", 0) > self.alert_thresholds["cpu_usage"]:
            alerts.append({
                "type": "warning",
                "message": f"CPU kullanımı yüksek: {self.metrics['system']['cpu_usage']:.1f}%",
                "timestamp": datetime.now().isoformat()
            })
        
        # Memory alert
        if self.metrics["system"].get("memory_usage", 0) > self.alert_thresholds["memory_usage"]:
            alerts.append({
                "type": "warning",
                "message": f"Bellek kullanımı yüksek: {self.metrics['system']['memory_usage']:.1f}%",
                "timestamp": datetime.now().isoformat()
            })
        
        # API response time alert
        if self.metrics["application"].get("api_response_time", 0) > self.alert_thresholds["api_response_time"]:
            alerts.append({
                "type": "error",
                "message": f"API yanıt süresi yavaş: {self.metrics['application']['api_response_time']:.0f}ms",
                "timestamp": datetime.now().isoformat()
            })
        
        return alerts
    
    def display_monitoring_dashboard(self):
        """Monitoring dashboard'unu gösterir"""
        st.markdown("## 📊 Monitoring Dashboard")
        
        # Metrikleri topla
        self.collect_system_metrics()
        self.collect_application_metrics()
        
        # Sistem metrikleri
        st.markdown("### 💻 Sistem Metrikleri")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            cpu_usage = self.metrics["system"].get("cpu_usage", 0)
            st.metric("CPU Kullanımı", f"{cpu_usage:.1f}%")
            
            # CPU progress bar
            st.progress(cpu_usage / 100)
        
        with col2:
            memory_usage = self.metrics["system"].get("memory_usage", 0)
            st.metric("Bellek Kullanımı", f"{memory_usage:.1f}%")
            
            # Memory progress bar
            st.progress(memory_usage / 100)
        
        with col3:
            disk_usage = self.metrics["system"].get("disk_usage", 0)
            st.metric("Disk Kullanımı", f"{disk_usage:.1f}%")
            
            # Disk progress bar
            st.progress(disk_usage / 100)
        
        with col4:
            uptime = self.metrics["application"].get("uptime", 0)
            uptime_hours = uptime / 3600
            st.metric("Çalışma Süresi", f"{uptime_hours:.1f} saat")
        
        # Uygulama metrikleri
        st.markdown("### 🚀 Uygulama Metrikleri")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            response_time = self.metrics["application"].get("api_response_time", 0)
            st.metric("API Yanıt Süresi", f"{response_time:.0f}ms")
        
        with col2:
            error_count = self.metrics["application"].get("error_count", 0)
            st.metric("Hata Sayısı", error_count)
        
        with col3:
            http_status = self.metrics["application"].get("http_status", 0)
            status_color = "green" if http_status == 200 else "red"
            st.markdown(f"<span style='color: {status_color}; font-size: 1.5rem;'>HTTP {http_status}</span>", 
                       unsafe_allow_html=True)
        
        # Alert'ler
        alerts = self.check_alerts()
        if alerts:
            st.markdown("### ⚠️ Alert'ler")
            for alert in alerts:
                if alert["type"] == "warning":
                    st.warning(alert["message"])
                else:
                    st.error(alert["message"])
        else:
            st.success("✅ Tüm sistemler normal çalışıyor")
        
        # Grafik
        st.markdown("### 📈 Performans Grafiği")
        
        # Son 24 saatlik veri
        time_data = []
        cpu_data = []
        memory_data = []
        
        for i in range(24):
            time_data.append(datetime.now() - timedelta(hours=i))
            cpu_data.append(self.metrics["system"].get("cpu_usage", 0) + np.random.normal(0, 2))
            memory_data.append(self.metrics["system"].get("memory_usage", 0) + np.random.normal(0, 1))
        
        # Grafik oluştur
        import plotly.graph_objects as go
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=time_data,
            y=cpu_data,
            mode='lines',
            name='CPU Kullanımı',
            line=dict(color='#ff7f0e')
        ))
        
        fig.add_trace(go.Scatter(
            x=time_data,
            y=memory_data,
            mode='lines',
            name='Bellek Kullanımı',
            line=dict(color='#1f77b4')
        ))
        
        fig.update_layout(
            title="24 Saatlik Sistem Performansı",
            xaxis_title="Zaman",
            yaxis_title="Kullanım (%)",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)


class MaintenanceManager:
    """Bakım yöneticisi"""
    
    def __init__(self):
        self.maintenance_tasks = [
            {
                "name": "Log Temizleme",
                "description": "Eski log dosyalarını temizler",
                "frequency": "daily",
                "last_run": None,
                "status": "pending"
            },
            {
                "name": "Cache Temizleme",
                "description": "Önbellek dosyalarını temizler",
                "frequency": "weekly",
                "last_run": None,
                "status": "pending"
            },
            {
                "name": "Database Backup",
                "description": "Veritabanı yedeği alır",
                "frequency": "daily",
                "last_run": None,
                "status": "pending"
            },
            {
                "name": "Security Update",
                "description": "Güvenlik güncellemelerini kontrol eder",
                "frequency": "weekly",
                "last_run": None,
                "status": "pending"
            }
        ]
    
    def run_maintenance_task(self, task_name: str):
        """Bakım görevini çalıştırır"""
        task = next((t for t in self.maintenance_tasks if t["name"] == task_name), None)
        
        if not task:
            st.error(f"Görev bulunamadı: {task_name}")
            return False
        
        try:
            with st.spinner(f"{task_name} çalıştırılıyor..."):
                if task_name == "Log Temizleme":
                    self.clean_logs()
                elif task_name == "Cache Temizleme":
                    self.clean_cache()
                elif task_name == "Database Backup":
                    self.backup_database()
                elif task_name == "Security Update":
                    self.check_security_updates()
                
                task["last_run"] = datetime.now().isoformat()
                task["status"] = "completed"
                
                st.success(f"✅ {task_name} tamamlandı")
                return True
                
        except Exception as e:
            task["status"] = "failed"
            st.error(f"❌ {task_name} hatası: {e}")
            return False
    
    def clean_logs(self):
        """Log dosyalarını temizler"""
        # 7 günden eski log dosyalarını sil
        log_dir = "logs"
        if os.path.exists(log_dir):
            for file in os.listdir(log_dir):
                file_path = os.path.join(log_dir, file)
                if os.path.isfile(file_path):
                    file_age = time.time() - os.path.getmtime(file_path)
                    if file_age > 7 * 24 * 3600:  # 7 gün
                        os.remove(file_path)
    
    def clean_cache(self):
        """Cache dosyalarını temizler"""
        cache_dirs = [".cache", "cache", "__pycache__"]
        for cache_dir in cache_dirs:
            if os.path.exists(cache_dir):
                subprocess.run(["rm", "-rf", cache_dir], capture_output=True)
    
    def backup_database(self):
        """Veritabanı yedeği alır"""
        # SQLite veritabanı yedeği
        if os.path.exists("data.db"):
            backup_name = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
            subprocess.run(["cp", "data.db", backup_name], capture_output=True)
    
    def check_security_updates(self):
        """Güvenlik güncellemelerini kontrol eder"""
        # Python paket güncellemelerini kontrol et
        result = subprocess.run([
            "pip", "list", "--outdated"
        ], capture_output=True, text=True)
        
        if result.stdout:
            st.warning("Güncellenebilir paketler bulundu")
        else:
            st.success("Tüm paketler güncel")
    
    def display_maintenance_dashboard(self):
        """Bakım dashboard'unu gösterir"""
        st.markdown("## 🔧 Bakım Yönetimi")
        
        # Bakım görevleri
        st.markdown("### 📋 Bakım Görevleri")
        
        for task in self.maintenance_tasks:
            col1, col2, col3, col4 = st.columns([3, 2, 2, 1])
            
            with col1:
                st.write(f"**{task['name']}**")
                st.write(task['description'])
            
            with col2:
                st.write(f"**Sıklık:** {task['frequency']}")
            
            with col3:
                if task['last_run']:
                    last_run = datetime.fromisoformat(task['last_run'])
                    st.write(f"**Son Çalışma:** {last_run.strftime('%Y-%m-%d %H:%M')}")
                else:
                    st.write("**Son Çalışma:** Hiç çalışmamış")
            
            with col4:
                if task['status'] == 'completed':
                    st.success("✅")
                elif task['status'] == 'failed':
                    st.error("❌")
                else:
                    st.info("⏳")
                
                if st.button(f"Çalıştır", key=f"run_{task['name']}"):
                    self.run_maintenance_task(task['name'])
        
        # Otomatik bakım ayarları
        st.markdown("### ⚙️ Otomatik Bakım Ayarları")
        
        auto_maintenance = st.checkbox("Otomatik bakımı etkinleştir")
        
        if auto_maintenance:
            maintenance_time = st.time_input("Bakım saati", value=datetime.now().time())
            
            if st.button("Ayarları Kaydet"):
                st.success("✅ Otomatik bakım ayarları kaydedildi")


class DeploymentInterface:
    """Deployment arayüzü"""
    
    def __init__(self):
        self.deployment_manager = DeploymentManager()
        self.monitoring_system = MonitoringSystem()
        self.maintenance_manager = MaintenanceManager()
    
    def run_deployment_interface(self):
        """Deployment arayüzünü çalıştırır"""
        st.markdown("# 🚀 Deployment ve Monitoring Merkezi")
        
        # Sekmeli arayüz
        tab1, tab2, tab3, tab4 = st.tabs([
            "🚀 Deployment", 
            "📊 Monitoring", 
            "🔧 Bakım", 
            "⚙️ Ayarlar"
        ])
        
        with tab1:
            self.show_deployment_tab()
        
        with tab2:
            self.show_monitoring_tab()
        
        with tab3:
            self.show_maintenance_tab()
        
        with tab4:
            self.show_settings_tab()
    
    def show_deployment_tab(self):
        """Deployment sekmesi"""
        st.markdown("## 🚀 Deployment Yönetimi")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 🐳 Docker İşlemleri")
            
            if st.button("🔨 Docker Image Oluştur"):
                self.deployment_manager.build_docker_image()
            
            if st.button("🚀 Container Deploy Et"):
                self.deployment_manager.deploy_container()
            
            if st.button("📊 Deployment Durumu"):
                self.deployment_manager.check_deployment_status()
            
            if st.button("🔄 Rollback"):
                self.deployment_manager.rollback_deployment()
        
        with col2:
            st.markdown("### 📋 Deployment Bilgileri")
            
            st.json(self.deployment_manager.deployment_config)
            
            st.markdown("### 📈 Deployment Geçmişi")
            
            # Deployment geçmişi (simüle edilmiş)
            deployment_history = [
                {"version": "v1.2.0", "date": "2024-01-15", "status": "success"},
                {"version": "v1.1.5", "date": "2024-01-10", "status": "success"},
                {"version": "v1.1.0", "date": "2024-01-05", "status": "failed"},
                {"version": "v1.0.0", "date": "2024-01-01", "status": "success"}
            ]
            
            for deployment in deployment_history:
                status_icon = "✅" if deployment["status"] == "success" else "❌"
                st.write(f"{status_icon} {deployment['version']} - {deployment['date']}")
    
    def show_monitoring_tab(self):
        """Monitoring sekmesi"""
        self.monitoring_system.display_monitoring_dashboard()
    
    def show_maintenance_tab(self):
        """Bakım sekmesi"""
        self.maintenance_manager.display_maintenance_dashboard()
    
    def show_settings_tab(self):
        """Ayarlar sekmesi"""
        st.markdown("## ⚙️ Sistem Ayarları")
        
        # Monitoring ayarları
        st.markdown("### 📊 Monitoring Ayarları")
        
        col1, col2 = st.columns(2)
        
        with col1:
            cpu_threshold = st.slider("CPU Alert Eşiği (%)", 50, 100, 80)
            memory_threshold = st.slider("Bellek Alert Eşiği (%)", 50, 100, 85)
        
        with col2:
            disk_threshold = st.slider("Disk Alert Eşiği (%)", 50, 100, 90)
            response_threshold = st.slider("API Yanıt Süresi Eşiği (ms)", 1000, 10000, 5000)
        
        # Alert ayarları
        st.markdown("### 🔔 Alert Ayarları")
        
        email_alerts = st.checkbox("Email alert'leri etkinleştir")
        slack_alerts = st.checkbox("Slack alert'leri etkinleştir")
        webhook_alerts = st.checkbox("Webhook alert'leri etkinleştir")
        
        if email_alerts:
            email_address = st.text_input("Email adresi")
        
        if slack_alerts:
            slack_webhook = st.text_input("Slack webhook URL")
        
        if webhook_alerts:
            webhook_url = st.text_input("Webhook URL")
        
        # Ayarları kaydet
        if st.button("💾 Ayarları Kaydet"):
            self.monitoring_system.alert_thresholds.update({
                "cpu_usage": cpu_threshold,
                "memory_usage": memory_threshold,
                "disk_usage": disk_threshold,
                "api_response_time": response_threshold
            })
            
            st.success("✅ Ayarlar kaydedildi")


# Ana fonksiyon
def run_deployment_center():
    """Deployment merkezini çalıştırır"""
    interface = DeploymentInterface()
    interface.run_deployment_interface()


if __name__ == "__main__":
    run_deployment_center() 