@echo off
chcp 65001 >nul
cd /d "%~dp0startup-radar"
title Tupras Startup Radar - Kisisel Komuta Merkezi
echo ========================================================
echo   TUPRAS STARTUP RADAR - KISISEL KOMUTA MERKEZI
echo   Yerel Sunucu: http://127.0.0.1:8080
echo   Kapatmak icin Ctrl+C yapin veya pencereyi kapatin.
echo ========================================================
python scripts\web_app.py --port 8080
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [HATA] Port 8080 dolu olabilir. Port 8090 deneniyor...
    python scripts\web_app.py --port 8090
)
pause
