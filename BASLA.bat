@echo off
chcp 65001 >nul
title Bilgi Fişi Yönetim Sistemi

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║                                                            ║
echo ║        💼 Bilgi Fişi Yönetim Sistemi                      ║
echo ║                                                            ║
echo ╚════════════════════════════════════════════════════════════╝
echo.
echo 🔍 Sistem kontrol ediliyor...
echo.

REM Python kontrolü
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python bulunamadı!
    echo.
    echo Python yüklemek için:
    echo 1. https://www.python.org/downloads/ adresine gidin
    echo 2. Python 3.8 veya üzerini indirin
    echo 3. Kurulumda "Add Python to PATH" seçeneğini işaretleyin
    echo.
    pause
    exit /b 1
)

echo ✅ Python bulundu
echo.

REM main.py kontrolü
if not exist "main.py" (
    echo ❌ main.py dosyası bulunamadı!
    echo.
    echo Lütfen tüm dosyaların aynı klasörde olduğundan emin olun.
    echo.
    pause
    exit /b 1
)

echo ✅ Program dosyaları tamam
echo.
echo 🚀 Program başlatılıyor...
echo.
timeout /t 2 >nul

REM Programı başlat
python main.py

if errorlevel 1 (
    echo.
    echo ❌ Program hata ile kapandı!
    echo.
    echo Sorun giderme:
    echo 1. Programı yönetici olarak çalıştırın
    echo 2. Antivirüs programını kontrol edin
    echo 3. test_program.py dosyasını çalıştırın
    echo.
    pause
)
