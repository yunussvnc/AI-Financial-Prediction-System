@echo off
echo.
echo 🚀 Financial Market Prediction System - Quick Start
echo ================================================
echo.
echo Checking Python virtual environment...
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
    echo ✅ Virtual environment created
) else (
    echo ✅ Virtual environment already exists
)

echo.
echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Installing/updating dependencies...
pip install -q -r requirements-light.txt
echo ✅ Dependencies installed

echo.
echo Checking for models...
if not exist "models\AKBNK_5min_xgboost_model.pkl" (
    echo Creating demo models...
    python create_demo_models.py
    echo ✅ Demo models created
) else (
    echo ✅ Models already exist
)

echo.
echo ================================================
echo 🎉 Setup complete! Starting services...
echo ================================================
echo.
echo Starting API server on port 8001...
echo You can access:
echo   • API: http://localhost:8001
echo   • Health Check: http://localhost:8001/health
echo.
echo To start dashboard separately, run:
echo   streamlit run src/dashboard/app.py --server.port 8502
echo.
echo Starting API now...
python src/main.py
