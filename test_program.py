#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Bilgi Fişi Yönetim Sistemi - Test Scripti
Program çalışmadan önce tüm gereksinimleri kontrol eder
"""

import sys
import os

def test_python_version():
    """Python versiyonunu kontrol et"""
    print("🔍 Python versiyonu kontrol ediliyor...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} - UYGUN")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} - UYGUN DEĞİL")
        print("   Python 3.8 veya üzeri gerekli!")
        return False

def test_tkinter():
    """Tkinter modülünü kontrol et"""
    print("\n🔍 Tkinter modülü kontrol ediliyor...")
    try:
        import tkinter as tk
        root = tk.Tk()
        root.withdraw()
        root.destroy()
        print("✅ Tkinter - ÇALIŞIYOR")
        return True
    except Exception as e:
        print(f"❌ Tkinter - HATA: {str(e)}")
        return False

def test_json():
    """JSON modülünü kontrol et"""
    print("\n🔍 JSON modülü kontrol ediliyor...")
    try:
        import json
        test_data = {"test": "data"}
        json.dumps(test_data)
        print("✅ JSON - ÇALIŞIYOR")
        return True
    except Exception as e:
        print(f"❌ JSON - HATA: {str(e)}")
        return False

def test_datetime():
    """Datetime modülünü kontrol et"""
    print("\n🔍 Datetime modülü kontrol ediliyor...")
    try:
        from datetime import datetime, timedelta
        now = datetime.now()
        print(f"✅ Datetime - ÇALIŞIYOR (Şu an: {now.strftime('%d.%m.%Y %H:%M')})")
        return True
    except Exception as e:
        print(f"❌ Datetime - HATA: {str(e)}")
        return False

def test_file_access():
    """Dosya yazma/okuma yetkisini kontrol et"""
    print("\n🔍 Dosya erişim yetkileri kontrol ediliyor...")
    try:
        test_file = "test_write_permission.tmp"
        with open(test_file, 'w') as f:
            f.write("test")
        with open(test_file, 'r') as f:
            content = f.read()
        os.remove(test_file)
        print("✅ Dosya erişimi - ÇALIŞIYOR")
        return True
    except Exception as e:
        print(f"❌ Dosya erişimi - HATA: {str(e)}")
        print("   Programı yönetici olarak çalıştırmayı deneyin!")
        return False

def test_main_file():
    """main.py dosyasının varlığını kontrol et"""
    print("\n🔍 main.py dosyası kontrol ediliyor...")
    if os.path.exists("main.py"):
        size = os.path.getsize("main.py")
        print(f"✅ main.py - MEVCUT ({size:,} bytes)")
        return True
    else:
        print("❌ main.py - BULUNAMADI")
        return False

def main():
    """Tüm testleri çalıştır"""
    print("=" * 60)
    print("  Bilgi Fişi Yönetim Sistemi - Sistem Kontrolü")
    print("=" * 60)
    
    tests = [
        test_python_version,
        test_tkinter,
        test_json,
        test_datetime,
        test_file_access,
        test_main_file
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"❌ Test hatası: {str(e)}")
            results.append(False)
    
    print("\n" + "=" * 60)
    print("  SONUÇ")
    print("=" * 60)
    
    passed = sum(results)
    total = len(results)
    
    print(f"\n✅ Başarılı: {passed}/{total}")
    print(f"❌ Başarısız: {total - passed}/{total}")
    
    if all(results):
        print("\n🎉 TÜM TESTLER BAŞARILI!")
        print("   Program çalıştırılabilir.")
        print("\n   Başlatmak için: python main.py")
    else:
        print("\n⚠️  BAZI TESTLER BAŞARISIZ!")
        print("   Lütfen hataları düzeltin.")
    
    print("\n" + "=" * 60)
    input("\nDevam etmek için Enter'a basın...")

if __name__ == "__main__":
    main()
