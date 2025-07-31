#!/usr/bin/env python3
"""
Pylance Error Fix Validation Script
Fixes ve kontrol sonuçlarını gösterir
"""
import sys
import os
from pathlib import Path

def print_header():
    print("""
🔧 Pylance Error Fix - Validation Report
========================================
""")

def check_critical_files():
    """Critical dosyaları kontrol et"""
    print("📁 Critical Files Check:")
    
    critical_files = [
        "src/dashboard/app.py",
        "src/api/main.py", 
        "config/feature_flags.py",
        "config/env_config.py",
        "src/utils/port_manager.py",
        "src/utils/error_handling.py"
    ]
    
    all_exist = True
    for file_path in critical_files:
        path = Path(file_path)
        if path.exists():
            print(f"   ✅ {file_path}")
        else:
            print(f"   ❌ {file_path} - Missing!")
            all_exist = False
    
    return all_exist

def check_feature_flags():
    """Feature flags sistemi kontrol et"""
    print("\n🚩 Feature Flags System Check:")
    
    try:
        from config.feature_flags import feature_flags, is_feature_enabled
        
        features = feature_flags.get_all_features()
        enabled_count = len([f for f in features.values() if f])
        total_count = len(features)
        
        print(f"   ✅ Feature Flags System: {enabled_count}/{total_count} features enabled")
        
        # Core features check
        core_features = ['OPENAI_ENABLED', 'CRYPTO_BOT_ENABLED']
        for feature in core_features:
            status = "✅" if is_feature_enabled(feature) else "⚠️"
            print(f"   {status} {feature}: {is_feature_enabled(feature)}")
            
        return True
    except Exception as e:
        print(f"   ❌ Feature Flags Error: {e}")
        return False

def check_imports():
    """Import durumlarını kontrol et"""
    print("\n📦 Import Status Check:")
    
    test_imports = [
        ("config.settings", "config"),
        ("config.feature_flags", "feature_flags"),
        ("src.utils.port_manager", "port_manager"),
        ("src.utils.error_handling", "APIError")
    ]
    
    success_count = 0
    for module, item in test_imports:
        try:
            __import__(module)
            print(f"   ✅ {module}")
            success_count += 1
        except ImportError as e:
            print(f"   ❌ {module}: {e}")
    
    return success_count == len(test_imports)

def check_dashboard_globals():
    """Dashboard global değişkenlerini kontrol et"""
    print("\n🎨 Dashboard Globals Check:")
    
    try:
        # Dashboard'ı import etmeden sadece feature flags'i kontrol et
        from config.feature_flags import feature_flags
        
        expected_globals = [
            'OPENAI_ENABLED',
            'CRYPTO_BOT_ENABLED', 
            'FINNHUB_ENABLED',
            'ADVANCED_FEATURES_ENABLED',
            'NEW_FEATURES_ENABLED'
        ]
        
        success_count = 0
        for global_var in expected_globals:
            try:
                value = feature_flags.is_enabled(global_var)
                print(f"   ✅ {global_var}: {value}")
                success_count += 1
            except Exception as e:
                print(f"   ❌ {global_var}: {e}")
        
        return success_count == len(expected_globals)
    except Exception as e:
        print(f"   ❌ Dashboard Globals Error: {e}")
        return False

def check_port_management():
    """Port management sistemi kontrol et"""
    print("\n🔌 Port Management Check:")
    
    try:
        from src.utils.port_manager import port_manager, get_api_port
        
        api_port = get_api_port()
        print(f"   ✅ API Port Available: {api_port}")
        
        status = port_manager.get_status()
        print(f"   ✅ Port Manager Status: {status}")
        
        return True
    except Exception as e:
        print(f"   ❌ Port Management Error: {e}")
        return False

def generate_summary(results):
    """Sonuç özeti"""
    print("\n" + "="*50)
    print("📊 VALIDATION SUMMARY")
    print("="*50)
    
    total_checks = len(results)
    passed_checks = sum(results.values())
    
    print(f"Total Checks: {total_checks}")
    print(f"Passed: {passed_checks}")
    print(f"Failed: {total_checks - passed_checks}")
    print(f"Success Rate: {(passed_checks/total_checks)*100:.1f}%")
    
    if passed_checks == total_checks:
        print("\n🎉 ALL CHECKS PASSED!")
        print("✅ Pylance errors should be resolved")
        print("✅ Project is ready to run")
    elif passed_checks >= total_checks * 0.8:
        print("\n⚠️ MOSTLY SUCCESSFUL")
        print("🔧 Minor issues remain")
        print("✅ Project should be functional")
    else:
        print("\n❌ SIGNIFICANT ISSUES")
        print("🚨 Major fixes needed")
        print("⚠️ Project may not function properly")
    
    print("\n🚀 Next Steps:")
    print("1. Run: python src/main.py (Start API)")
    print("2. Run: streamlit run src/dashboard/app.py (Start Dashboard)")
    print("3. Check: http://localhost:8001/health (API Health)")

def main():
    """Ana validation fonksiyonu"""
    print_header()
    
    # Add current directory to Python path
    sys.path.insert(0, os.getcwd())
    
    # Run all checks
    results = {
        "Critical Files": check_critical_files(),
        "Feature Flags": check_feature_flags(),
        "Imports": check_imports(),
        "Dashboard Globals": check_dashboard_globals(),
        "Port Management": check_port_management()
    }
    
    # Generate summary
    generate_summary(results)

if __name__ == "__main__":
    main()
