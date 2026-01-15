@echo off
echo =========================================
echo 🏥 OFFLINE AI MEDICAL TRIAGE AGENT
echo =========================================
echo.

echo Checking Python...
python --version
if errorlevel 1 (
    echo ❌ Python not found!
    echo Install Python from python.org
    pause
    exit /b 1
)

echo.
echo Installing required packages...
pip install -r requirements_complete.txt

echo.
echo Checking AI models...
if not exist "models" (
    echo ⚠️ AI models not found!
    echo.
    echo Would you like to download models? (2GB required)
    set /p download="Download now? (y/n): "
    if /i "%download%"=="y" (
        echo Downloading AI models...
        python download_models.py --lightweight
    )
)

echo.
echo Starting application...
echo 🌐 Open: http://localhost:8501
echo.
echo =========================================
echo.

streamlit run app_final_working.py