# 💼 Bilgi Fişi Yönetim Sistemi

Modern ve kullanıcı dostu bir envanter, müşteri ve fatura yönetim sistemi.

## ✨ Özellikler

### 👥 Müşteri Yönetimi
- Müşteri ekleme, düzenleme, silme
- Fuzzy search ile hızlı arama
- Borç/Alacak takibi
- Detaylı müşteri bilgileri

### 📦 Ürün/Stok Yönetimi
- Ürün ekleme, düzenleme, silme
- Stok takibi
- Alış/Satış fiyatı yönetimi
- Kâr marjı hesaplama

### 📄 Fiş/Fatura Sistemi
- Satış fişi oluşturma
- Profesyonel fiş önizleme
- Toplu fiş yazdırma
- Gelişmiş filtreleme (tarih, müşteri, fiş no, tip)

### 🔄 İade Yönetimi
- Ürün iade işlemleri
- Otomatik stok güncelleme
- Müşteri borç düzeltme

### 💰 Tahsilat Sistemi
- Kasa tahsilatı kayıt
- Müşteri borç ödeme takibi

### 📊 Kâr Analizi
- Aylık kâr/zarar grafikleri
- En kârlı ürünler listesi
- Büyüme oranı göstergeleri
- Detaylı finansal raporlar

### 💾 Yedekleme Sistemi
- Tam sistem yedeği
- Otomatik haftalık yedekleme
- Klasör seçerek yedek alma
- Klasörden yedek geri yükleme
- Yedek listesi ve yönetimi

### ⚙️ Ayarlar
- Koyu/Açık tema desteği
- Otomatik yedekleme ayarları
- Modern ve responsive tasarım

## 🚀 Kullanım

### Hazır EXE ile (Önerilen)
1. `dist/BilgiFisiSistemi.exe` dosyasını çalıştırın
2. Python kurulumu gerektirmez!

### Python ile Çalıştırma
```bash
# Gereksinimleri yükle
pip install -r requirements.txt

# Programı çalıştır
python main.py
```

## 🛠️ EXE Oluşturma

```bash
# PyInstaller ile EXE oluştur
pyinstaller --clean BilgiFisiSistemi.spec
```

## 📋 Gereksinimler

- Python 3.8+ (sadece kaynak koddan çalıştırma için)
- tkinter (Python ile birlikte gelir)
- Pillow (opsiyonel)

## 📁 Dosya Yapısı

```
├── main.py                    # Ana program
├── BilgiFisiSistemi.spec     # PyInstaller yapılandırması
├── icon.ico                   # Program ikonu
├── invoice.png               # Fiş logosu
├── requirements.txt          # Python gereksinimleri
├── dist/                     # EXE dosyası
│   └── BilgiFisiSistemi.exe
├── Yedekler/                 # Otomatik yedekler
├── musteriler.json           # Müşteri verileri
├── urunler.json              # Ürün verileri
├── fisler.json               # Fiş verileri
└── ayarlar.json              # Program ayarları
```

## 🎨 Ekran Görüntüleri

Program modern ve kullanıcı dostu bir arayüze sahiptir:
- Koyu/Açık tema desteği
- Responsive tasarım
- Profesyonel görünüm
- Kolay navigasyon

## 🔒 Veri Güvenliği

- Tüm veriler JSON formatında saklanır
- Otomatik yedekleme sistemi
- Manuel yedek alma/geri yükleme
- Backup dosyaları (.backup)

## 📝 Lisans

Bu proje açık kaynak kodludur ve özgürce kullanılabilir.

## 🤝 Katkıda Bulunma

Katkılarınızı bekliyoruz! Pull request göndermekten çekinmeyin.

## 📞 İletişim

Sorularınız için issue açabilirsiniz.

---

**Not:** Program ilk çalıştırmada otomatik olarak gerekli JSON dosyalarını oluşturur.
