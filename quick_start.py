#!/usr/bin/env python3
"""
Quick Start Script
Automated project setup and health check
"""
import os
import sys
import subprocess
import time
from pathlib import Path

def print_banner():
    print("""
🚀 Piyasa Tahmin Sistemi - Quick Start
=====================================
Otomatik kurulum ve sağlık kontrolü
""")

def check_python():
    """Python version kontrolü"""
    print("🐍 Python version kontrolü...")
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ gerekli")
        return False
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    return True

def check_venv():
    """Virtual environment kontrolü"""
    print("📦 Virtual environment kontrolü...")
    venv_path = Path("venv")
    if not venv_path.exists():
        print("⚠️ Virtual environment bulunamadı, oluşturuluyor...")
        subprocess.run([sys.executable, "-m", "venv", "venv"], check=True)
        print("✅ Virtual environment oluşturuldu")
    else:
        print("✅ Virtual environment mevcut")
    return True

def install_dependencies():
    """Dependencies kurulumu"""
    print("📚 Dependencies kurulumu...")
    
    # Hangi requirements dosyasını kullanacağız?
    if Path("requirements-core.txt").exists():
        req_file = "requirements-core.txt"
        print("📋 Core dependencies kullanılıyor (hızlı kurulum)")
    elif Path("requirements-light.txt").exists():
        req_file = "requirements-light.txt"
        print("📋 Light dependencies kullanılıyor")
    else:
        req_file = "requirements.txt"
        print("📋 Full dependencies kullanılıyor")
    
    # Windows vs Linux/Mac activation
    if os.name == 'nt':
        pip_cmd = ["venv\\Scripts\\pip", "install", "-r", req_file]
    else:
        pip_cmd = ["venv/bin/pip", "install", "-r", req_file]
    
    try:
        subprocess.run(pip_cmd, check=True, capture_output=True)
        print("✅ Dependencies kuruldu")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Dependency kurulum hatası: {e}")
        return False

def check_config():
    """Konfigürasyon kontrolü"""
    print("⚙️ Konfigürasyon kontrolü...")
    
    env_file = Path(".env")
    if not env_file.exists():
        print("⚠️ .env dosyası bulunamadı, örnek oluşturuluyor...")
        env_content = """# Piyasa Tahmin Sistemi Environment Variables
OPENAI_API_KEY=your-openai-api-key-here
DEBUG=True
LOG_LEVEL=INFO
API_HOST=0.0.0.0
API_PORT=8001
"""
        env_file.write_text(env_content)
        print("✅ .env örnek dosyası oluşturuldu")
        print("⚠️ Lütfen .env dosyasında API key'lerinizi güncelleyin")
    else:
        print("✅ .env dosyası mevcut")
    
    return True

def check_models():
    """Model dosyalarını kontrol et"""
    print("🤖 Model dosyalarını kontrol ediliyor...")
    
    models_dir = Path("models")
    if not models_dir.exists():
        print("📁 Models dizini oluşturuluyor...")
        models_dir.mkdir(exist_ok=True)
    
    model_files = list(models_dir.glob("*.pkl"))
    if len(model_files) < 10:
        print("⚠️ Yeterli model dosyası bulunamadı, demo modeller oluşturuluyor...")
        if Path("create_demo_models.py").exists():
            try:
                if os.name == 'nt':
                    subprocess.run(["venv\\Scripts\\python", "create_demo_models.py"], check=True)
                else:
                    subprocess.run(["venv/bin/python", "create_demo_models.py"], check=True)
                print("✅ Demo modeller oluşturuldu")
            except subprocess.CalledProcessError:
                print("⚠️ Demo model oluşturma başarısız")
    else:
        print(f"✅ {len(model_files)} model dosyası bulundu")
    
    return True

def start_api():
    """API server'ı başlat"""
    print("🌐 API server başlatılıyor...")
    
    if os.name == 'nt':
        python_cmd = "venv\\Scripts\\python"
    else:
        python_cmd = "venv/bin/python"
    
    try:
        # API'yi background'da başlat
        process = subprocess.Popen([python_cmd, "src/main.py"])
        time.sleep(3)  # API'nin başlaması için bekle
        
        # Health check
        import requests
        try:
            response = requests.get("http://localhost:8001/health", timeout=5)
            if response.status_code == 200:
                print("✅ API server başarıyla başlatıldı")
                print("🔗 Health Check: http://localhost:8001/health")
                print("📖 API Docs: http://localhost:8001/docs")
                return True
            else:
                print(f"⚠️ API health check başarısız: {response.status_code}")
        except requests.RequestException:
            print("⚠️ API bağlantı testi başarısız")
        
        return False
    except Exception as e:
        print(f"❌ API başlatma hatası: {e}")
        return False

def main():
    """Ana fonksiyon"""
    print_banner()
    
    steps = [
        ("Python Version", check_python),
        ("Virtual Environment", check_venv),
        ("Dependencies", install_dependencies),
        ("Configuration", check_config),
        ("Models", check_models),
        ("API Server", start_api)
    ]
    
    success_count = 0
    for step_name, step_func in steps:
        print(f"\n{'='*50}")
        print(f"🔄 {step_name}")
        print(f"{'='*50}")
        
        try:
            if step_func():
                success_count += 1
                print(f"✅ {step_name} tamamlandı")
            else:
                print(f"❌ {step_name} başarısız")
        except Exception as e:
            print(f"❌ {step_name} hatası: {e}")
    
    print(f"\n{'='*50}")
    print(f"📊 SONUÇ: {success_count}/{len(steps)} adım başarılı")
    print(f"{'='*50}")
    
    if success_count == len(steps):
        print("""
🎉 Kurulum başarıyla tamamlandı!

🔗 Erişim Linkleri:
   • API Health: http://localhost:8001/health
   • API Docs: http://localhost:8001/docs
   • Dashboard: streamlit run src/dashboard/app.py

📝 Sonraki Adımlar:
   1. .env dosyasında API key'lerinizi güncelleyin
   2. Dashboard'u başlatın: streamlit run src/dashboard/app.py
   3. Tarayıcınızda http://localhost:8001/docs adresini ziyaret edin
""")
    else:
        print("""
⚠️ Kurulum kısmen başarılı

🔧 Sorun Giderme:
   1. Hataları kontrol edin
   2. Dependencies'i manual kurun: pip install -r requirements-core.txt
   3. API'yi manual başlatın: python src/main.py
""")

if __name__ == "__main__":
    main()
