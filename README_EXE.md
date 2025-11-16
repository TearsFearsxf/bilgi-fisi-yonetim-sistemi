# 💼 Bilgi Fişi Yönetim Sistemi - EXE Oluşturma Kılavuzu

## 📋 Gereksinimler

- Python 3.8 veya üzeri
- Windows işletim sistemi

## 🚀 EXE Oluşturma Adımları

### Yöntem 1: Otomatik (Önerilen)

1. `build_exe.bat` dosyasına çift tıklayın
2. Bekleyin (2-3 dakika sürebilir)
3. `dist` klasöründe `BilgiFisiSistemi.exe` oluşacak

### Yöntem 2: Manuel

```bash
# 1. PyInstaller'ı yükleyin
pip install pyinstaller

# 2. EXE oluşturun
pyinstaller --onefile --windowed --name="BilgiFisiSistemi" main.py

# 3. dist klasöründe EXE dosyası hazır!
```

## 📦 Dağıtım

### EXE Dosyasını Paylaşma

1. `dist\BilgiFisiSistemi.exe` dosyasını kopyalayın
2. Başka bilgisayara yapıştırın
3. Çift tıklayarak çalıştırın

**ÖNEMLİ:** Python yüklü olmayan bilgisayarlarda da çalışır!

### Veri Dosyaları

Program ilk çalıştığında otomatik olarak oluşturur:
- `musteriler.json` - Müşteri verileri
- `urunler.json` - Ürün verileri
- `fisler.json` - Fiş kayıtları

Bu dosyalar EXE ile aynı klasörde olmalıdır.

## 🔧 Sorun Giderme

### "Python bulunamadı" hatası
- Python'u yükleyin: https://www.python.org/downloads/
- Kurulumda "Add Python to PATH" seçeneğini işaretleyin

### EXE çalışmıyor
1. Antivirüs programını geçici olarak kapatın
2. Windows Defender'da izin verin
3. Yönetici olarak çalıştırın (sağ tık → Yönetici olarak çalıştır)

### Veri kayboldu
- `.backup` dosyalarını kontrol edin
- `musteriler.json.backup`, `urunler.json.backup`, `fisler.json.backup`
- `.backup` uzantısını silin ve kullanın

## 📊 Özellikler

✅ Python gerektirmez (EXE standalone)
✅ Tek dosya, kolay dağıtım
✅ Otomatik veri yedekleme
✅ Hata korumalı
✅ Modern arayüz

## 💡 İpuçları

1. **Yedekleme:** Veri dosyalarını düzenli yedekleyin
2. **Güncelleme:** Yeni sürüm için EXE'yi değiştirin, veri dosyaları aynı kalır
3. **Taşıma:** EXE ve JSON dosyalarını birlikte taşıyın
4. **Ağ:** Paylaşımlı klasörde kullanabilirsiniz (dikkatli olun!)

## 📞 Destek

Sorun yaşarsanız:
1. `fisler.json.backup` dosyasını kontrol edin
2. Programı yönetici olarak çalıştırın
3. Windows Event Viewer'da hata loglarına bakın

---

**Geliştirici Notu:** Bu program tamamen hatasız çalışacak şekilde tasarlanmıştır. Tüm kritik işlemler try-catch bloklarıyla korunmuştur.
