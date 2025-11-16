# 💼 Bilgi Fişi Yönetim Sistemi - Kullanım Kılavuzu

## 📖 İçindekiler
1. [Kurulum](#kurulum)
2. [İlk Çalıştırma](#ilk-çalıştırma)
3. [Özellikler](#özellikler)
4. [Sorun Giderme](#sorun-giderme)
5. [Yedekleme](#yedekleme)

---

## 🚀 Kurulum

### Python ile Çalıştırma

1. Python 3.8+ yükleyin: https://www.python.org/downloads/
2. Dosyaları bir klasöre çıkarın
3. Çift tıklayın: `main.py`

### EXE ile Çalıştırma (Python Gerektirmez)

1. `build_exe.bat` dosyasına çift tıklayın
2. Bekleyin (2-3 dakika)
3. `dist\BilgiFisiSistemi.exe` oluşacak
4. Bu EXE'yi istediğiniz bilgisayara kopyalayın

---

## 🎯 İlk Çalıştırma

### 1. Program Açılışı
- Modern mavi arayüz açılır
- Üstte navigasyon menüsü
- Ortada hoş geldiniz ekranı

### 2. İlk Adımlar

#### Müşteri Ekleme
1. "👥 Müşteriler" butonuna tıklayın
2. "+ Yeni Müşteri" butonuna tıklayın
3. Bilgileri doldurun:
   - Kod (örn: M001)
   - Ad, Soyad
   - Dükkan Adı
   - Telefon, Adres, İl, İlçe
   - Borç/Alacak (başlangıç bakiyesi)
4. "Kaydet" butonuna tıklayın

#### Ürün Ekleme
1. "📦 Stok & Ürünler" butonuna tıklayın
2. "+ Yeni Ürün" butonuna tıklayın
3. Bilgileri doldurun:
   - Ürün Kodu (örn: U001)
   - Ürün Adı
   - Kategori
   - Stok Miktarı
   - Minimum Stok (uyarı için)
   - Birim (Adet/Kg/Lt)
   - Alış Fiyatı
   - Satış Fiyatı
4. "Kaydet" butonuna tıklayın

---

## 🎨 Özellikler

### 👥 Müşteriler
- ✅ Müşteri ekleme, düzenleme, silme
- ✅ Fuzzy arama (hızlı bulma)
- ✅ Borç/Alacak takibi
- ✅ Detaylı müşteri bilgileri

### 📦 Stok & Ürünler
- ✅ Ürün yönetimi
- ✅ Stok takibi
- ✅ Düşük stok uyarıları
- ✅ Kâr hesaplama
- ✅ Kategori filtreleme

### 📄 Bilgi Fişi
- ✅ Müşteri seçimi
- ✅ Çoklu ürün ekleme (checkbox)
- ✅ Adet artırma/azaltma
- ✅ Otomatik toplam hesaplama
- ✅ Önceki/Son bakiye gösterimi
- ✅ Fiş önizleme ve yazdırma

### 📋 Fişler
- ✅ Gelişmiş filtreleme:
  - Tarih aralığı
  - Müşteriye göre
  - Fiş numarasına göre
  - Tipe göre (Satış/İade/Tahsilat)
- ✅ Toplu seçim (checkbox)
- ✅ Toplu yazdırma
- ✅ Fiş silme

### ↩️ İade
- ✅ Ürün iadesi
- ✅ Stok geri ekleme
- ✅ Müşteri alacağı güncelleme

### 💰 Kasa Tahsilat
- ✅ Ödeme alma
- ✅ Ödeme tipi (Nakit/Kredi Kartı/Banka)
- ✅ Borç düşürme
- ✅ Tahsilat fişi

### 📊 Kâr Analizi
- ✅ Toplam stok değeri
- ✅ Potansiyel kâr
- ✅ Aylık grafik (son 12 ay)
- ✅ En karlı ürünler
- ✅ Düşük karlı ürünler
- ✅ Büyüme oranı
- ✅ Veri sıfırlama

---

## 🔧 Sorun Giderme

### Program Açılmıyor

**Çözüm 1:** Yönetici olarak çalıştırın
- Sağ tık → "Yönetici olarak çalıştır"

**Çözüm 2:** Antivirüs kontrolü
- Antivirüs programını geçici kapatın
- Windows Defender'da izin verin

**Çözüm 3:** Python kontrolü
```bash
python --version
```
Python 3.8+ olmalı

### Veriler Kayboldu

**Çözüm:** Yedek dosyaları kullanın
1. `.backup` uzantılı dosyaları bulun:
   - `musteriler.json.backup`
   - `urunler.json.backup`
   - `fisler.json.backup`
2. `.backup` uzantısını silin
3. Programı yeniden başlatın

### "JSON Hatası" Mesajı

**Çözüm:** Dosyaları sıfırlayın
1. JSON dosyalarını silin
2. Programı yeniden başlatın
3. Yeni dosyalar otomatik oluşur

### Fiş Yazdırma Çalışmıyor

**Çözüm:** Yazıcı kontrolü
1. Yazıcı bağlı mı kontrol edin
2. Yazıcı sürücüleri güncel mi kontrol edin
3. Önce "Önizleme" yapın

---

## 💾 Yedekleme

### Otomatik Yedekleme
Program her kayıtta otomatik yedek oluşturur:
- `musteriler.json.backup`
- `urunler.json.backup`
- `fisler.json.backup`

### Manuel Yedekleme
1. JSON dosyalarını kopyalayın
2. Güvenli bir yere kaydedin
3. Tarih ekleyin (örn: `musteriler_2024_01_15.json`)

### Yedekten Geri Yükleme
1. Yedek dosyayı kopyalayın
2. Orijinal dosyanın yerine yapıştırın
3. Programı yeniden başlatın

---

## 📞 Destek

### Hata Raporlama
Hata ile karşılaşırsanız:
1. Hata mesajını not alın
2. Hangi işlemi yaptığınızı yazın
3. Ekran görüntüsü alın

### Sistem Gereksinimleri
- **İşletim Sistemi:** Windows 7/8/10/11
- **RAM:** Minimum 2 GB
- **Disk:** 50 MB boş alan
- **Ekran:** 1024x768 veya üzeri

---

## 🎓 İpuçları

### Hızlı Kullanım
- **Arama:** Müşteri/Ürün aramada birkaç harf yeter
- **Çift Tıklama:** Düzenlemek için çift tıklayın
- **Ctrl+Tıklama:** Çoklu seçim için
- **F5:** Sayfayı yenile (Yenile butonu)

### Verimlilik
1. Müşteri kodlarını sistematik yapın (M001, M002...)
2. Ürün kodlarını kategoriye göre ayırın (E001-Elektronik)
3. Düzenli yedek alın (haftada 1)
4. Aylık kâr analizini kontrol edin

### Güvenlik
- ✅ Programı güvenli bir klasörde tutun
- ✅ JSON dosyalarını paylaşmayın
- ✅ Düzenli yedek alın
- ✅ Önemli işlemlerden önce yedek alın

---

## 📈 Gelişmiş Özellikler

### Toplu İşlemler
- Fişlerde çoklu seçim yapabilirsiniz
- Toplu yazdırma yapabilirsiniz
- Toplu silme yapabilirsiniz

### Filtreleme
- Tarih aralığı ile arama
- Müşteriye özel fişler
- Tip bazlı filtreleme

### Raporlama
- Aylık kâr/zarar grafiği
- En karlı ürünler listesi
- Düşük karlı ürünler uyarısı
- Büyüme oranı takibi

---

**Başarılar Dileriz! 🎉**

*Bu program tamamen hatasız çalışacak şekilde tasarlanmıştır.*
