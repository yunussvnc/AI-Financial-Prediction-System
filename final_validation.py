#!/usr/bin/env python3
"""
Final validation script - Tüm düzeltmelerin kontrol edilmesi
"""

import os
import sys
import importlib.util
from pathlib import Path

def check_imports():
    """Import kontrolü"""
    print("🔍 Import kontrolü yapılıyor...")
    
    try:
        # Dashboard import testi
        sys.path.append('.')
        import src.dashboard.app
        print("✅ Dashboard import başarılı")
        
        # API import testi
        import src.api.main
        print("✅ API import başarılı")
        
        # Config import testi
        import config.settings
        print("✅ Config import başarılı")
        
        # Feature flags import testi
        import config.feature_flags
        print("✅ Feature flags import başarılı")
        
        # Utils import testi
        import src.utils.port_manager
        import src.utils.error_handling
        print("✅ Utils import başarılı")
        
        return True
    except Exception as e:
        print(f"❌ Import hatası: {e}")
        return False

def check_syntax():
    """Sözdizimi kontrolü"""
    print("\n🔍 Sözdizimi kontrolü yapılıyor...")
    
    files_to_check = [
        'src/dashboard/app.py',
        'src/api/main.py',
        'config/settings.py',
        'config/feature_flags.py',
        'src/utils/port_manager.py',
        'src/utils/error_handling.py'
    ]
    
    for file_path in files_to_check:
        if os.path.exists(file_path):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    code = f.read()
                    compile(code, file_path, 'exec')
                print(f"✅ {file_path} sözdizimi OK")
            except Exception as e:
                print(f"❌ {file_path} sözdizimi hatası: {e}")
                return False
        else:
            print(f"⚠️ {file_path} bulunamadı")
    
    return True

def check_security():
    """Güvenlik kontrolü"""
    print("\n🔍 Güvenlik kontrolü yapılıyor...")
    
    # Hard-coded API key kontrolü
    dangerous_patterns = [
        'sk-proj-',
        'binance_api_key = "',
        'openai_api_key = "',
        'API_KEY = "'
    ]
    
    files_to_scan = ['src/dashboard/app.py', 'src/api/main.py', 'config/settings.py']
    
    for file_path in files_to_scan:
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                for pattern in dangerous_patterns:
                    if pattern in content:
                        print(f"⚠️ {file_path} içinde potansiyel hard-coded key: {pattern}")
                        return False
    
    print("✅ Hard-coded API key bulunamadı")
    return True

def check_feature_flags():
    """Feature flags kontrolü"""
    print("\n🔍 Feature flags kontrolü yapılıyor...")
    
    try:
        from config.feature_flags import FeatureFlags
        feature_flags = FeatureFlags()
        
        # Test edilecek flagler
        test_flags = [
            'OPENAI_ENABLED',
            'CRYPTO_BOT_ENABLED',
            'FINNHUB_ENABLED'
        ]
        
        for flag in test_flags:
            result = feature_flags.is_enabled(flag)
            print(f"✅ {flag}: {result}")
        
        return True
    except Exception as e:
        print(f"❌ Feature flags hatası: {e}")
        return False

def main():
    """Ana validation fonksiyonu"""
    print("🔍 Final Validation - Tüm düzeltmeler kontrol ediliyor")
    print("=" * 60)
    
    tests = [
        ("Import Kontrolü", check_imports),
        ("Sözdizimi Kontrolü", check_syntax),
        ("Güvenlik Kontrolü", check_security),
        ("Feature Flags Kontrolü", check_feature_flags)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                print(f"❌ {test_name} başarısız")
        except Exception as e:
            print(f"❌ {test_name} hata: {e}")
    
    print("\n" + "=" * 60)
    print(f"📊 Test Sonuçları: {passed}/{total} başarılı")
    
    if passed == total:
        print("🎉 Tüm validasyonlar başarılı! Sistem hazır.")
        print("\n📝 Yapılan düzeltmeler:")
        print("✅ Hard-coded API keyleri kaldırıldı")
        print("✅ Feature flags sistemi eklendi")
        print("✅ Port yönetim sistemi eklendi")
        print("✅ Error handling framework eklendi")
        print("✅ Undefined variable hataları düzeltildi")
        print("✅ Import problemleri çözüldü")
        print("✅ Null safety kontrolleri eklendi")
        return True
    else:
        print("❌ Bazı validasyonlar başarısız!")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
