@echo off
echo 🚀 Piyasa Tahmin Sistemi Başlatılıyor...
echo.

echo 📊 API Sunucusu başlatılıyor...
start "API Server" cmd /k "cd /d %~dp0 && python src/main.py"

timeout /t 5

echo 🌐 Dashboard başlatılıyor...
start "Dashboard" cmd /k "cd /d %~dp0 && streamlit run src/dashboard/app.py --server.port 8502"

timeout /t 5

echo 🌍 Tarayıcı açılıyor...
start http://localhost:8502

echo.
echo ✅ Sistem başlatıldı!
echo 📊 API: http://localhost:8001
echo 🌐 Dashboard: http://localhost:8502
echo.
pause
