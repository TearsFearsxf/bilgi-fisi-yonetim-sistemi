@echo off
echo ========================================
echo Bilgi Fisi Yonetim Sistemi - EXE Olusturucu
echo ========================================
echo.

REM PyInstaller yuklu mu kontrol et
python -m pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo PyInstaller yukleniyor...
    python -m pip install pyinstaller
)

echo.
echo EXE olusturuluyor...
echo.

REM EXE olustur
pyinstaller --onefile --windowed --name="BilgiFisiSistemi" --icon=icon.ico --add-data "*.json;." main.py

echo.
echo ========================================
echo TAMAMLANDI!
echo ========================================
echo.
echo EXE dosyasi: dist\BilgiFisiSistemi.exe
echo.
echo Bu dosyayi baska bilgisayara kopyalayabilirsiniz.
echo Python yuklu olmayan bilgisayarlarda da calisir.
echo.
pause
