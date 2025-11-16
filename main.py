import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime, timedelta
import os
import json
import sys

class BilgiFisiGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("💼 Bilgi Fişi Yönetim Sistemi")
        self.root.geometry("1200x700")
        
        # Dosya yolları (en başta tanımla)
        self.dosya_adi = "fis.txt"
        self.musteri_dosya = "musteriler.json"
        self.urun_dosya = "urunler.json"
        self.fis_dosya = "fisler.json"
        self.ayarlar_dosya = "ayarlar.json"
        self.yedek_klasor = "Yedekler"
        
        # Varsayılan ayarlar (önce bunlar tanımlanmalı)
        self.koyu_tema = False
        self.otomatik_yedek = True
        self.son_yedek = None
        
        # Ayarları yükle (dosyadan varsa güncelle)
        try:
            self.ayarlar = self.ayarlar_yukle()
            self.koyu_tema = self.ayarlar.get('koyu_tema', False)
            self.otomatik_yedek = self.ayarlar.get('otomatik_yedek', True)
            self.son_yedek = self.ayarlar.get('son_yedek', None)
        except Exception as e:
            print(f"Ayarlar yüklenemedi: {e}")
            self.ayarlar = {'koyu_tema': False, 'otomatik_yedek': True, 'son_yedek': None}
        
        # Tam ekran (ayarlar yüklendikten sonra)
        try:
            self.root.state('zoomed')
        except:
            pass
        
        # Modern renkler - Tema desteği
        if self.koyu_tema:
            self.colors = {
                'primary': '#1E88E5',      # Açık Mavi
                'success': '#66BB6A',      # Açık Yeşil
                'warning': '#FFA726',      # Açık Turuncu
                'danger': '#EF5350',       # Açık Kırmızı
                'info': '#26C6DA',         # Açık Cyan
                'purple': '#AB47BC',       # Açık Mor
                'dark': '#FFFFFF',         # Beyaz (ters)
                'light': '#212121',        # Koyu gri (ters)
                'white': '#263238',        # Koyu arka plan
                'text': '#ECEFF1'          # Açık metin
            }
        else:
            self.colors = {
                'primary': '#1976D2',      # Mavi
                'success': '#388E3C',      # Yeşil
                'warning': '#F57C00',      # Turuncu
                'danger': '#D32F2F',       # Kırmızı
                'info': '#0097A7',         # Cyan
                'purple': '#7B1FA2',       # Mor
                'dark': '#212121',         # Koyu gri
                'light': '#F5F5F5',        # Açık gri
                'white': '#FFFFFF',
                'text': '#424242'
            }
        
        # Verileri yükle
        try:
            self.musteriler = self.musteri_yukle()
            self.urunler = self.urun_yukle()
            self.fisler = self.fis_yukle()
        except Exception as e:
            print(f"Veri yükleme hatası: {e}")
            self.musteriler = []
            self.urunler = []
            self.fisler = []
        
        # Otomatik yedek kontrolü (haftada bir)
        try:
            if self.otomatik_yedek:
                self.root.after(2000, self.otomatik_yedek_kontrol)  # 2 saniye sonra kontrol et
        except Exception as e:
            print(f"Otomatik yedek kontrolü hatası: {e}")
        
        # Fiş için geçici değişkenler
        self.secili_musteri = None
        self.fis_urunler = []
        
        # Modern stil ayarları
        self.setup_styles()
        
        # Ana ekranı oluştur
        self.ana_ekran_olustur()
    
    def setup_styles(self):
        """Modern stil ayarları"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Treeview stilleri
        style.configure("Treeview",
                       background=self.colors['white'],
                       foreground=self.colors['text'],
                       rowheight=35,
                       fieldbackground=self.colors['white'],
                       font=('Segoe UI', 10))
        style.configure("Treeview.Heading",
                       background=self.colors['primary'],
                       foreground=self.colors['white'],
                       font=('Segoe UI', 11, 'bold'),
                       relief='flat')
        style.map('Treeview.Heading',
                 background=[('active', self.colors['info'])])
        style.map('Treeview',
                 background=[('selected', self.colors['primary'])],
                 foreground=[('selected', self.colors['white'])])
    
    def ana_ekran_olustur(self):
        """Ana ekran - Modern ve profesyonel"""
        
        # Üst çerçeve - Gradient efekti için
        ust_cerceve = tk.Frame(self.root, bg=self.colors['primary'], height=80)
        ust_cerceve.pack(side=tk.TOP, fill=tk.X)
        ust_cerceve.pack_propagate(False)
        
        # Logo ve başlık
        baslik_frame = tk.Frame(ust_cerceve, bg=self.colors['primary'])
        baslik_frame.pack(side=tk.LEFT, padx=20, pady=10)
        
        tk.Label(baslik_frame, text="💼", font=('Segoe UI', 32), 
                bg=self.colors['primary']).pack(side=tk.LEFT, padx=5)
        tk.Label(baslik_frame, text="Bilgi Fişi Yönetim Sistemi", 
                font=('Segoe UI', 18, 'bold'), bg=self.colors['primary'], 
                fg=self.colors['white']).pack(side=tk.LEFT, padx=10)
        
        # Saat ve tarih
        self.saat_label = tk.Label(ust_cerceve, font=('Segoe UI', 11), 
                                   bg=self.colors['primary'], fg=self.colors['white'])
        self.saat_label.pack(side=tk.RIGHT, padx=20)
        self.saat_guncelle()
        
        # Navigasyon çubuğu
        nav_cerceve = tk.Frame(self.root, bg=self.colors['dark'], height=60)
        nav_cerceve.pack(side=tk.TOP, fill=tk.X)
        nav_cerceve.pack_propagate(False)
        
        # Modern buton stili
        def create_nav_button(parent, text, icon, command, color):
            btn_frame = tk.Frame(parent, bg=self.colors['dark'])
            btn_frame.pack(side=tk.LEFT, padx=3, pady=8)
            
            btn = tk.Button(btn_frame, text=f"{icon} {text}", 
                          font=('Segoe UI', 10, 'bold'),
                          bg=color, fg=self.colors['white'],
                          activebackground=self.colors['info'],
                          activeforeground=self.colors['white'],
                          relief=tk.FLAT, cursor='hand2',
                          padx=15, pady=10, command=command)
            btn.pack()
            
            # Hover efekti
            def on_enter(e):
                btn['bg'] = self.colors['info']
            def on_leave(e):
                btn['bg'] = color
            
            btn.bind('<Enter>', on_enter)
            btn.bind('<Leave>', on_leave)
            
            return btn
        
        # Butonlar
        create_nav_button(nav_cerceve, "Müşteriler", "👥", self.musteri_ekrani, self.colors['primary'])
        create_nav_button(nav_cerceve, "Stok & Ürünler", "📦", self.stok_ekrani, self.colors['success'])
        create_nav_button(nav_cerceve, "Bilgi Fişi", "📄", self.satis_ekrani, self.colors['info'])
        create_nav_button(nav_cerceve, "Fişler", "📋", self.fisler_ekrani, self.colors['warning'])
        create_nav_button(nav_cerceve, "İade", "↩️", self.iade_ekrani, self.colors['danger'])
        create_nav_button(nav_cerceve, "Kasa Tahsilat", "💰", self.tahsilat_ekrani, self.colors['purple'])
        create_nav_button(nav_cerceve, "Kâr Analizi", "📊", self.kar_analizi_ekrani, '#E91E63')
        create_nav_button(nav_cerceve, "Ayarlar", "⚙️", self.ayarlar_ekrani, '#607D8B')
        
        # Çıkış butonu - sağda
        btn_cikis = tk.Button(nav_cerceve, text="✕ Çıkış", 
                             font=('Segoe UI', 10, 'bold'),
                             bg=self.colors['danger'], fg=self.colors['white'],
                             relief=tk.FLAT, cursor='hand2',
                             padx=15, pady=10, command=self.root.quit)
        btn_cikis.pack(side=tk.RIGHT, padx=10, pady=8)
        
        # Ana içerik alanı
        self.icerik_cerceve = tk.Frame(self.root, bg=self.colors['light'])
        self.icerik_cerceve.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        
        # Hoş geldiniz ekranı
        welcome_frame = tk.Frame(self.icerik_cerceve, bg=self.colors['white'], 
                                relief=tk.FLAT, bd=0)
        welcome_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, width=600, height=400)
        
        tk.Label(welcome_frame, text="💼", font=('Segoe UI', 72), 
                bg=self.colors['white']).pack(pady=20)
        tk.Label(welcome_frame, text="Hoş Geldiniz!", 
                font=('Segoe UI', 28, 'bold'), bg=self.colors['white'],
                fg=self.colors['primary']).pack(pady=10)
        tk.Label(welcome_frame, text="Yukarıdaki menüden bir işlem seçin", 
                font=('Segoe UI', 14), bg=self.colors['white'],
                fg=self.colors['text']).pack(pady=10)
        
        # İstatistik kartları
        stats_frame = tk.Frame(welcome_frame, bg=self.colors['white'])
        stats_frame.pack(pady=30)
        
        def create_stat_card(parent, icon, title, value, color):
            card = tk.Frame(parent, bg=color, relief=tk.FLAT, bd=0)
            card.pack(side=tk.LEFT, padx=10)
            
            tk.Label(card, text=icon, font=('Segoe UI', 24), 
                    bg=color, fg=self.colors['white']).pack(pady=5, padx=20)
            tk.Label(card, text=title, font=('Segoe UI', 10), 
                    bg=color, fg=self.colors['white']).pack()
            tk.Label(card, text=value, font=('Segoe UI', 16, 'bold'), 
                    bg=color, fg=self.colors['white']).pack(pady=5)
        
        create_stat_card(stats_frame, "👥", "Müşteriler", str(len(self.musteriler)), self.colors['primary'])
        create_stat_card(stats_frame, "📦", "Ürünler", str(len(self.urunler)), self.colors['success'])
        create_stat_card(stats_frame, "📋", "Fişler", str(len(self.fisler)), self.colors['warning'])
    
    def saat_guncelle(self):
        """Saat ve tarihi güncelle"""
        simdi = datetime.now()
        saat_text = simdi.strftime("%H:%M:%S")
        tarih_text = simdi.strftime("%d.%m.%Y")
        self.saat_label.config(text=f"📅 {tarih_text}  🕐 {saat_text}")
        self.root.after(1000, self.saat_guncelle)
    
    def icerik_temizle(self):
        """İçerik alanını temizle"""
        for widget in self.icerik_cerceve.winfo_children():
            widget.destroy()
    
    def musteri_yukle(self):
        """Müşterileri dosyadan yükle - Hata korumalı"""
        try:
            if os.path.exists(self.musteri_dosya):
                with open(self.musteri_dosya, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        return data
                    else:
                        messagebox.showwarning("Uyarı", "Müşteri dosyası bozuk, yeni liste oluşturuldu")
                        return []
        except json.JSONDecodeError:
            messagebox.showerror("Hata", "Müşteri dosyası okunamadı (JSON hatası)")
        except Exception as e:
            messagebox.showerror("Hata", f"Müşteri yükleme hatası: {str(e)}")
        return []
    
    def musteri_kaydet(self):
        """Müşterileri dosyaya kaydet - Hata korumalı"""
        try:
            # Yedek oluştur
            if os.path.exists(self.musteri_dosya):
                import shutil
                shutil.copy(self.musteri_dosya, self.musteri_dosya + '.backup')
            
            with open(self.musteri_dosya, 'w', encoding='utf-8') as f:
                json.dump(self.musteriler, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Kritik Hata", f"Müşteri kaydetme hatası: {str(e)}")
    
    def fuzzy_ara(self, arama_metni, musteriler):
        """Fuzzy matching ile müşteri ara"""
        if not arama_metni:
            return musteriler
        
        arama = arama_metni.lower()
        sonuclar = []
        
        for musteri in musteriler:
            # Tüm alanlarda ara
            aranacak = f"{musteri.get('ad', '')} {musteri.get('soyad', '')} {musteri.get('dukkan', '')} {musteri.get('kod', '')} {musteri.get('telefon', '')}".lower()
            if arama in aranacak:
                sonuclar.append(musteri)
        
        return sonuclar
    
    def musteri_ekrani(self):
        """Müşteri ekranı"""
        self.icerik_temizle()
        
        # Üst kısım - Arama ve ekleme
        ust_panel = tk.Frame(self.icerik_cerceve, bg="white")
        ust_panel.pack(side=tk.TOP, fill=tk.X, padx=10, pady=10)
        
        # Arama kutusu
        arama_frame = tk.Frame(ust_panel, bg="white")
        arama_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.arama_entry = tk.Entry(arama_frame, font=('Arial', 12), width=50)
        self.arama_entry.pack(side=tk.LEFT, padx=5)
        self.arama_entry.insert(0, "🔍 Müşteri ara...")
        self.arama_entry.bind('<KeyRelease>', self.musteri_ara_guncelle)
        self.arama_entry.bind('<FocusIn>', lambda e: self.arama_entry.delete(0, tk.END) if self.arama_entry.get() == "🔍 Müşteri ara..." else None)
        
        # Butonlar sağda
        btn_frame = tk.Frame(ust_panel, bg="white")
        btn_frame.pack(side=tk.RIGHT)
        
        btn_duzenle = tk.Button(btn_frame, text="✏️ Düzenle", font=('Arial', 10),
                               bg="#2196F3", fg="white", width=12, height=2,
                               command=self.musteri_duzenle_secili)
        btn_duzenle.pack(side=tk.LEFT, padx=2)
        
        btn_sil = tk.Button(btn_frame, text="🗑️ Sil", font=('Arial', 10),
                           bg="#f44336", fg="white", width=12, height=2,
                           command=self.musteri_sil_secili)
        btn_sil.pack(side=tk.LEFT, padx=2)
        
        btn_ekle = tk.Button(btn_frame, text="+ Yeni Müşteri", font=('Arial', 10, 'bold'),
                            bg="#4CAF50", fg="white", width=15, height=2,
                            command=self.musteri_ekle_dialog)
        btn_ekle.pack(side=tk.LEFT, padx=2)
        
        # Treeview için frame
        tree_frame = tk.Frame(self.icerik_cerceve, bg="white")
        tree_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Treeview - Müşteri listesi
        kolonlar = ('Kod', 'Ad', 'Soyad', 'Dükkan', 'Telefon', 'İl', 'İlçe', 'Borç', 'Alacak')
        self.musteri_tree = ttk.Treeview(tree_frame, columns=kolonlar, show='headings', 
                                         yscrollcommand=scrollbar.set, height=15)
        
        # Kolon başlıkları - hizalama ile
        self.musteri_tree.heading('Kod', text='Kod', anchor='center')
        self.musteri_tree.heading('Ad', text='Ad', anchor='w')
        self.musteri_tree.heading('Soyad', text='Soyad', anchor='w')
        self.musteri_tree.heading('Dükkan', text='Dükkan Adı', anchor='w')
        self.musteri_tree.heading('Telefon', text='Telefon', anchor='center')
        self.musteri_tree.heading('İl', text='İl', anchor='center')
        self.musteri_tree.heading('İlçe', text='İlçe', anchor='center')
        self.musteri_tree.heading('Borç', text='Borç', anchor='e')
        self.musteri_tree.heading('Alacak', text='Alacak', anchor='e')
        
        # Kolon genişlikleri ve hizalama
        self.musteri_tree.column('Kod', width=80, anchor='center', stretch=False)
        self.musteri_tree.column('Ad', width=120, anchor='w', stretch=False)
        self.musteri_tree.column('Soyad', width=120, anchor='w', stretch=False)
        self.musteri_tree.column('Dükkan', width=180, anchor='w', stretch=False)
        self.musteri_tree.column('Telefon', width=120, anchor='center', stretch=False)
        self.musteri_tree.column('İl', width=100, anchor='center', stretch=False)
        self.musteri_tree.column('İlçe', width=100, anchor='center', stretch=False)
        self.musteri_tree.column('Borç', width=100, anchor='e', stretch=False)
        self.musteri_tree.column('Alacak', width=100, anchor='e', stretch=False)
        
        # Treeview stil - büyük font ve satır yüksekliği
        style = ttk.Style()
        style.configure("Treeview", 
                       rowheight=30,
                       font=('Arial', 10),
                       borderwidth=1,
                       relief='solid')
        style.configure("Treeview.Heading", 
                       font=('Arial', 11, 'bold'),
                       borderwidth=1,
                       relief='solid')
        
        scrollbar.config(command=self.musteri_tree.yview)
        self.musteri_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Çift tıklama ile düzenleme
        self.musteri_tree.bind('<Double-1>', lambda e: self.musteri_duzenle_secili())
        
        # Müşterileri listele
        self.musteri_listele()
    
    def musteri_listele(self, musteriler=None):
        """Müşterileri treeview'e ekle"""
        # Önce temizle
        for item in self.musteri_tree.get_children():
            self.musteri_tree.delete(item)
        
        # Müşterileri ekle
        liste = musteriler if musteriler is not None else self.musteriler
        for i, musteri in enumerate(liste):
            # Her satıra unique ID ekle (index)
            self.musteri_tree.insert('', tk.END, iid=str(i), values=(
                musteri.get('kod', ''),
                musteri.get('ad', ''),
                musteri.get('soyad', ''),
                musteri.get('dukkan', ''),
                musteri.get('telefon', ''),
                musteri.get('il', ''),
                musteri.get('ilce', ''),
                f"{musteri.get('borc', 0):.2f} ₺",
                f"{musteri.get('alacak', 0):.2f} ₺"
            ))
    
    def musteri_ara_guncelle(self, event):
        """Arama kutusuna yazıldıkça güncelle"""
        arama_metni = self.arama_entry.get()
        if arama_metni == "🔍 Müşteri ara...":
            arama_metni = ""
        
        sonuclar = self.fuzzy_ara(arama_metni, self.musteriler)
        self.musteri_listele(sonuclar)
    
    def musteri_ekle_dialog(self):
        """Yeni müşteri ekleme dialogu"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Yeni Müşteri Ekle")
        dialog.geometry("500x600")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Form alanları
        fields = [
            ('Kod:', 'kod'),
            ('Ad:', 'ad'),
            ('Soyad:', 'soyad'),
            ('Dükkan Adı:', 'dukkan'),
            ('Telefon:', 'telefon'),
            ('E-posta:', 'eposta'),
            ('Adres:', 'adres'),
            ('İl:', 'il'),
            ('İlçe:', 'ilce'),
            ('Borç:', 'borc'),
            ('Alacak:', 'alacak')
        ]
        
        entries = {}
        
        for i, (label_text, field_name) in enumerate(fields):
            label = tk.Label(dialog, text=label_text, font=('Arial', 10))
            label.grid(row=i, column=0, sticky='w', padx=10, pady=5)
            
            if field_name == 'adres':
                entry = tk.Text(dialog, font=('Arial', 10), width=30, height=3)
                entry.grid(row=i, column=1, padx=10, pady=5)
            else:
                entry = tk.Entry(dialog, font=('Arial', 10), width=30)
                entry.grid(row=i, column=1, padx=10, pady=5)
            
            entries[field_name] = entry
        
        def kaydet():
            yeni_musteri = {}
            for field_name, entry in entries.items():
                if field_name == 'adres':
                    yeni_musteri[field_name] = entry.get('1.0', tk.END).strip()
                else:
                    yeni_musteri[field_name] = entry.get().strip()
            
            # Borç ve alacak sayıya çevir
            try:
                yeni_musteri['borc'] = float(yeni_musteri.get('borc', 0) or 0)
                yeni_musteri['alacak'] = float(yeni_musteri.get('alacak', 0) or 0)
            except:
                yeni_musteri['borc'] = 0
                yeni_musteri['alacak'] = 0
            
            self.musteriler.append(yeni_musteri)
            self.musteri_kaydet()
            self.musteri_listele()
            dialog.destroy()
            messagebox.showinfo("Başarılı", "Müşteri eklendi!")
        
        # Kaydet butonu
        btn_kaydet = tk.Button(dialog, text="Kaydet", font=('Arial', 11, 'bold'),
                              bg="#4CAF50", fg="white", width=15, command=kaydet)
        btn_kaydet.grid(row=len(fields), column=0, columnspan=2, pady=20)
    
    def musteri_sil_secili(self):
        """Seçili müşteriyi sil"""
        secili = self.musteri_tree.selection()
        if not secili:
            messagebox.showwarning("Uyarı", "Lütfen silmek için bir müşteri seçin!")
            return
        
        # Seçili müşteriyi bul - iid kullan
        musteri_index = int(secili[0])
        
        if musteri_index >= len(self.musteriler):
            messagebox.showerror("Hata", "Müşteri bulunamadı!")
            return
        
        musteri = self.musteriler[musteri_index]
        ad = musteri.get('ad', '')
        soyad = musteri.get('soyad', '')
        kod = musteri.get('kod', '')
        
        onay = messagebox.askyesno("Onay", f"{ad} {soyad} ({kod}) müşterisini silmek istediğinize emin misiniz?")
        if not onay:
            return
        
        # Müşteriyi sil
        self.musteriler.pop(musteri_index)
        self.musteri_kaydet()
        self.musteri_listele()
        messagebox.showinfo("Başarılı", "Müşteri silindi!")
    
    def musteri_duzenle_secili(self):
        """Seçili müşteriyi düzenle"""
        secili = self.musteri_tree.selection()
        if not secili:
            messagebox.showwarning("Uyarı", "Lütfen düzenlemek için bir müşteri seçin!")
            return
        
        self.musteri_duzenle(None)
    
    def musteri_duzenle(self, event):
        """Müşteri düzenleme"""
        secili = self.musteri_tree.selection()
        if not secili:
            return
        
        # Seçili müşteriyi bul - iid kullan
        musteri_index = int(secili[0])
        
        if musteri_index >= len(self.musteriler):
            messagebox.showerror("Hata", "Müşteri bulunamadı!")
            return
        
        musteri = self.musteriler[musteri_index]
        
        # Düzenleme dialogu
        dialog = tk.Toplevel(self.root)
        dialog.title("Müşteri Düzenle")
        dialog.geometry("500x600")
        dialog.transient(self.root)
        dialog.grab_set()
        
        fields = [
            ('Kod:', 'kod'),
            ('Ad:', 'ad'),
            ('Soyad:', 'soyad'),
            ('Dükkan Adı:', 'dukkan'),
            ('Telefon:', 'telefon'),
            ('E-posta:', 'eposta'),
            ('Adres:', 'adres'),
            ('İl:', 'il'),
            ('İlçe:', 'ilce'),
            ('Borç:', 'borc'),
            ('Alacak:', 'alacak')
        ]
        
        entries = {}
        
        for i, (label_text, field_name) in enumerate(fields):
            label = tk.Label(dialog, text=label_text, font=('Arial', 10))
            label.grid(row=i, column=0, sticky='w', padx=10, pady=5)
            
            if field_name == 'adres':
                entry = tk.Text(dialog, font=('Arial', 10), width=30, height=3)
                entry.grid(row=i, column=1, padx=10, pady=5)
                entry.insert('1.0', musteri.get(field_name, ''))
            else:
                entry = tk.Entry(dialog, font=('Arial', 10), width=30)
                entry.grid(row=i, column=1, padx=10, pady=5)
                entry.insert(0, musteri.get(field_name, ''))
            
            entries[field_name] = entry
        
        def guncelle():
            for field_name, entry in entries.items():
                if field_name == 'adres':
                    musteri[field_name] = entry.get('1.0', tk.END).strip()
                else:
                    musteri[field_name] = entry.get().strip()
            
            try:
                musteri['borc'] = float(musteri.get('borc', 0) or 0)
                musteri['alacak'] = float(musteri.get('alacak', 0) or 0)
            except:
                musteri['borc'] = 0
                musteri['alacak'] = 0
            
            self.musteriler[musteri_index] = musteri
            self.musteri_kaydet()
            self.musteri_listele()
            dialog.destroy()
            messagebox.showinfo("Başarılı", "Müşteri güncellendi!")
        
        def sil():
            onay = messagebox.askyesno("Onay", "Bu müşteriyi silmek istediğinize emin misiniz?")
            if onay:
                self.musteriler.pop(musteri_index)
                self.musteri_kaydet()
                self.musteri_listele()
                dialog.destroy()
                messagebox.showinfo("Başarılı", "Müşteri silindi!")
        
        # Butonlar
        btn_frame = tk.Frame(dialog)
        btn_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)
        
        btn_guncelle = tk.Button(btn_frame, text="Güncelle", font=('Arial', 11, 'bold'),
                                bg="#4CAF50", fg="white", width=12, command=guncelle)
        btn_guncelle.pack(side=tk.LEFT, padx=5)
        
        btn_sil = tk.Button(btn_frame, text="Sil", font=('Arial', 11, 'bold'),
                           bg="#f44336", fg="white", width=12, command=sil)
        btn_sil.pack(side=tk.LEFT, padx=5)
    
    def urun_yukle(self):
        """Ürünleri dosyadan yükle - Hata korumalı"""
        try:
            if os.path.exists(self.urun_dosya):
                with open(self.urun_dosya, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        return data
                    else:
                        messagebox.showwarning("Uyarı", "Ürün dosyası bozuk, yeni liste oluşturuldu")
                        return []
        except json.JSONDecodeError:
            messagebox.showerror("Hata", "Ürün dosyası okunamadı (JSON hatası)")
        except Exception as e:
            messagebox.showerror("Hata", f"Ürün yükleme hatası: {str(e)}")
        return []
    
    def urun_kaydet(self):
        """Ürünleri dosyaya kaydet - Hata korumalı"""
        try:
            # Yedek oluştur
            if os.path.exists(self.urun_dosya):
                import shutil
                shutil.copy(self.urun_dosya, self.urun_dosya + '.backup')
            
            with open(self.urun_dosya, 'w', encoding='utf-8') as f:
                json.dump(self.urunler, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Kritik Hata", f"Ürün kaydetme hatası: {str(e)}")
    
    def stok_ekrani(self):
        """Stok ve ürünler ekranı"""
        self.icerik_temizle()
        
        # Üst kısım - Butonlar ve arama
        ust_panel = tk.Frame(self.icerik_cerceve, bg="white")
        ust_panel.pack(side=tk.TOP, fill=tk.X, padx=10, pady=10)
        
        # Sol taraf - Filtre butonları
        sol_frame = tk.Frame(ust_panel, bg="white")
        sol_frame.pack(side=tk.LEFT)
        
        btn_tumu = tk.Button(sol_frame, text="Tümü", font=('Arial', 9),
                            bg="#e0e0e0", width=10, height=2,
                            command=lambda: self.urun_filtrele("tumu"))
        btn_tumu.pack(side=tk.LEFT, padx=2)
        
        btn_dusuk_stok = tk.Button(sol_frame, text="Düşük Stok", font=('Arial', 9),
                                   bg="#ff9800", fg="white", width=10, height=2,
                                   command=lambda: self.urun_filtrele("dusuk"))
        btn_dusuk_stok.pack(side=tk.LEFT, padx=2)
        
        btn_stok_yok = tk.Button(sol_frame, text="Stok Yok", font=('Arial', 9),
                                bg="#f44336", fg="white", width=10, height=2,
                                command=lambda: self.urun_filtrele("yok"))
        btn_stok_yok.pack(side=tk.LEFT, padx=2)
        
        btn_kar_analiz = tk.Button(sol_frame, text="Kâr Analizi", font=('Arial', 9),
                                   bg="#9c27b0", fg="white", width=10, height=2,
                                   command=self.kar_analizi_ekrani)
        btn_kar_analiz.pack(side=tk.LEFT, padx=2)
        
        # Sağ taraf - Arama ve işlem butonları
        sag_frame = tk.Frame(ust_panel, bg="white")
        sag_frame.pack(side=tk.RIGHT)
        
        # Arama
        self.urun_arama_entry = tk.Entry(sag_frame, font=('Arial', 11), width=25)
        self.urun_arama_entry.pack(side=tk.LEFT, padx=5)
        self.urun_arama_entry.insert(0, "🔍 Ürün ara...")
        self.urun_arama_entry.bind('<KeyRelease>', self.urun_ara_guncelle)
        self.urun_arama_entry.bind('<FocusIn>', lambda e: self.urun_arama_entry.delete(0, tk.END) if self.urun_arama_entry.get() == "🔍 Ürün ara..." else None)
        
        # İşlem butonları
        btn_duzenle = tk.Button(sag_frame, text="✏️ Düzenle", font=('Arial', 9),
                               bg="#2196F3", fg="white", width=10, height=2,
                               command=self.urun_duzenle_secili)
        btn_duzenle.pack(side=tk.LEFT, padx=2)
        
        btn_sil = tk.Button(sag_frame, text="🗑️ Sil", font=('Arial', 9),
                           bg="#f44336", fg="white", width=10, height=2,
                           command=self.urun_sil_secili)
        btn_sil.pack(side=tk.LEFT, padx=2)
        
        btn_ekle = tk.Button(sag_frame, text="+ Yeni Ürün", font=('Arial', 9, 'bold'),
                            bg="#4CAF50", fg="white", width=12, height=2,
                            command=self.urun_ekle_dialog)
        btn_ekle.pack(side=tk.LEFT, padx=2)
        
        # Treeview için frame
        tree_frame = tk.Frame(self.icerik_cerceve, bg="white")
        tree_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Treeview - Ürün listesi
        kolonlar = ('Kod', 'Ürün Adı', 'Kategori', 'Stok', 'Birim', 'Alış', 'Satış', 'Kâr', 'Kâr %')
        self.urun_tree = ttk.Treeview(tree_frame, columns=kolonlar, show='headings', 
                                      yscrollcommand=scrollbar.set, height=15)
        
        # Kolon başlıkları - hizalama ile
        self.urun_tree.heading('Kod', text='Ürün Kodu', anchor='center')
        self.urun_tree.heading('Ürün Adı', text='Ürün Adı', anchor='w')
        self.urun_tree.heading('Kategori', text='Kategori', anchor='center')
        self.urun_tree.heading('Stok', text='Stok Miktarı', anchor='center')
        self.urun_tree.heading('Birim', text='Birim', anchor='center')
        self.urun_tree.heading('Alış', text='Alış Fiyatı', anchor='e')
        self.urun_tree.heading('Satış', text='Satış Fiyatı', anchor='e')
        self.urun_tree.heading('Kâr', text='Kâr', anchor='e')
        self.urun_tree.heading('Kâr %', text='Kâr %', anchor='e')
        
        # Kolon genişlikleri ve hizalama
        self.urun_tree.column('Kod', width=100, anchor='center', stretch=False)
        self.urun_tree.column('Ürün Adı', width=220, anchor='w', stretch=False)
        self.urun_tree.column('Kategori', width=120, anchor='center', stretch=False)
        self.urun_tree.column('Stok', width=100, anchor='center', stretch=False)
        self.urun_tree.column('Birim', width=80, anchor='center', stretch=False)
        self.urun_tree.column('Alış', width=110, anchor='e', stretch=False)
        self.urun_tree.column('Satış', width=110, anchor='e', stretch=False)
        self.urun_tree.column('Kâr', width=100, anchor='e', stretch=False)
        self.urun_tree.column('Kâr %', width=90, anchor='e', stretch=False)
        
        scrollbar.config(command=self.urun_tree.yview)
        self.urun_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Çift tıklama ile düzenleme
        self.urun_tree.bind('<Double-1>', lambda e: self.urun_duzenle_secili())
        
        # Renklendirme için tag'ler
        self.urun_tree.tag_configure('stok_yok', background='#ffcdd2')
        self.urun_tree.tag_configure('dusuk_stok', background='#fff9c4')
        self.urun_tree.tag_configure('normal', background='white')
        
        # Ürünleri listele
        self.urun_listele()
    
    def urun_listele(self, urunler=None):
        """Ürünleri treeview'e ekle"""
        # Önce temizle
        for item in self.urun_tree.get_children():
            self.urun_tree.delete(item)
        
        # Ürünleri ekle
        liste = urunler if urunler is not None else self.urunler
        for i, urun in enumerate(liste):
            alis = float(urun.get('alis_fiyat', 0))
            satis = float(urun.get('satis_fiyat', 0))
            kar = satis - alis
            kar_yuzde = (kar / alis * 100) if alis > 0 else 0
            stok = float(urun.get('stok', 0))
            
            # Stok durumuna göre renk
            if stok == 0:
                tag = 'stok_yok'
            elif stok <= float(urun.get('min_stok', 5)):
                tag = 'dusuk_stok'
            else:
                tag = 'normal'
            
            self.urun_tree.insert('', tk.END, iid=str(i), tags=(tag,), values=(
                urun.get('kod', ''),
                urun.get('ad', ''),
                urun.get('kategori', ''),
                f"{stok:.0f}",
                urun.get('birim', 'Adet'),
                f"{alis:.2f} ₺",
                f"{satis:.2f} ₺",
                f"{kar:.2f} ₺",
                f"{kar_yuzde:.1f}%"
            ))
    
    def urun_filtrele(self, filtre_tipi):
        """Ürünleri filtrele"""
        if filtre_tipi == "tumu":
            self.urun_listele()
        elif filtre_tipi == "dusuk":
            dusuk_stok = [u for u in self.urunler if float(u.get('stok', 0)) <= float(u.get('min_stok', 5)) and float(u.get('stok', 0)) > 0]
            self.urun_listele(dusuk_stok)
        elif filtre_tipi == "yok":
            stok_yok = [u for u in self.urunler if float(u.get('stok', 0)) == 0]
            self.urun_listele(stok_yok)
    
    def urun_ara_guncelle(self, event):
        """Arama kutusuna yazıldıkça güncelle"""
        arama_metni = self.urun_arama_entry.get()
        if arama_metni == "🔍 Ürün ara...":
            arama_metni = ""
        
        if not arama_metni:
            self.urun_listele()
            return
        
        arama = arama_metni.lower()
        sonuclar = []
        
        for urun in self.urunler:
            aranacak = f"{urun.get('kod', '')} {urun.get('ad', '')} {urun.get('kategori', '')}".lower()
            if arama in aranacak:
                sonuclar.append(urun)
        
        self.urun_listele(sonuclar)
    
    def urun_ekle_dialog(self):
        """Yeni ürün ekleme dialogu"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Yeni Ürün Ekle")
        dialog.geometry("500x650")
        dialog.transient(self.root)
        dialog.grab_set()
        
        fields = [
            ('Ürün Kodu:', 'kod'),
            ('Ürün Adı:', 'ad'),
            ('Kategori:', 'kategori'),
            ('Stok Miktarı:', 'stok'),
            ('Minimum Stok:', 'min_stok'),
            ('Birim (Adet/Kg/Lt):', 'birim'),
            ('Alış Fiyatı:', 'alis_fiyat'),
            ('Satış Fiyatı:', 'satis_fiyat'),
            ('Tedarikçi:', 'tedarikci'),
            ('Barkod:', 'barkod'),
            ('Açıklama:', 'aciklama')
        ]
        
        entries = {}
        
        for i, (label_text, field_name) in enumerate(fields):
            label = tk.Label(dialog, text=label_text, font=('Arial', 10))
            label.grid(row=i, column=0, sticky='w', padx=10, pady=5)
            
            if field_name == 'aciklama':
                entry = tk.Text(dialog, font=('Arial', 10), width=30, height=3)
                entry.grid(row=i, column=1, padx=10, pady=5)
            else:
                entry = tk.Entry(dialog, font=('Arial', 10), width=30)
                entry.grid(row=i, column=1, padx=10, pady=5)
                
                # Varsayılan değerler
                if field_name == 'birim':
                    entry.insert(0, 'Adet')
                elif field_name == 'min_stok':
                    entry.insert(0, '5')
            
            entries[field_name] = entry
        
        def kaydet():
            yeni_urun = {}
            for field_name, entry in entries.items():
                if field_name == 'aciklama':
                    yeni_urun[field_name] = entry.get('1.0', tk.END).strip()
                else:
                    yeni_urun[field_name] = entry.get().strip()
            
            # Sayısal değerleri çevir
            try:
                yeni_urun['stok'] = float(yeni_urun.get('stok', 0) or 0)
                yeni_urun['min_stok'] = float(yeni_urun.get('min_stok', 5) or 5)
                yeni_urun['alis_fiyat'] = float(yeni_urun.get('alis_fiyat', 0) or 0)
                yeni_urun['satis_fiyat'] = float(yeni_urun.get('satis_fiyat', 0) or 0)
            except:
                messagebox.showerror("Hata", "Lütfen sayısal değerleri doğru girin!")
                return
            
            self.urunler.append(yeni_urun)
            self.urun_kaydet()
            self.urun_listele()
            dialog.destroy()
            messagebox.showinfo("Başarılı", "Ürün eklendi!")
        
        btn_kaydet = tk.Button(dialog, text="Kaydet", font=('Arial', 11, 'bold'),
                              bg="#4CAF50", fg="white", width=15, command=kaydet)
        btn_kaydet.grid(row=len(fields), column=0, columnspan=2, pady=20)
    
    def urun_sil_secili(self):
        """Seçili ürünü sil"""
        secili = self.urun_tree.selection()
        if not secili:
            messagebox.showwarning("Uyarı", "Lütfen silmek için bir ürün seçin!")
            return
        
        urun_index = int(secili[0])
        
        if urun_index >= len(self.urunler):
            messagebox.showerror("Hata", "Ürün bulunamadı!")
            return
        
        urun = self.urunler[urun_index]
        ad = urun.get('ad', '')
        kod = urun.get('kod', '')
        
        onay = messagebox.askyesno("Onay", f"{ad} ({kod}) ürünü silmek istediğinize emin misiniz?")
        if not onay:
            return
        
        self.urunler.pop(urun_index)
        self.urun_kaydet()
        self.urun_listele()
        messagebox.showinfo("Başarılı", "Ürün silindi!")
    
    def urun_duzenle_secili(self):
        """Seçili ürünü düzenle"""
        secili = self.urun_tree.selection()
        if not secili:
            messagebox.showwarning("Uyarı", "Lütfen düzenlemek için bir ürün seçin!")
            return
        
        self.urun_duzenle(None)
    
    def urun_duzenle(self, event):
        """Ürün düzenleme"""
        secili = self.urun_tree.selection()
        if not secili:
            return
        
        urun_index = int(secili[0])
        
        if urun_index >= len(self.urunler):
            messagebox.showerror("Hata", "Ürün bulunamadı!")
            return
        
        urun = self.urunler[urun_index]
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Ürün Düzenle")
        dialog.geometry("500x650")
        dialog.transient(self.root)
        dialog.grab_set()
        
        fields = [
            ('Ürün Kodu:', 'kod'),
            ('Ürün Adı:', 'ad'),
            ('Kategori:', 'kategori'),
            ('Stok Miktarı:', 'stok'),
            ('Minimum Stok:', 'min_stok'),
            ('Birim (Adet/Kg/Lt):', 'birim'),
            ('Alış Fiyatı:', 'alis_fiyat'),
            ('Satış Fiyatı:', 'satis_fiyat'),
            ('Tedarikçi:', 'tedarikci'),
            ('Barkod:', 'barkod'),
            ('Açıklama:', 'aciklama')
        ]
        
        entries = {}
        
        for i, (label_text, field_name) in enumerate(fields):
            label = tk.Label(dialog, text=label_text, font=('Arial', 10))
            label.grid(row=i, column=0, sticky='w', padx=10, pady=5)
            
            if field_name == 'aciklama':
                entry = tk.Text(dialog, font=('Arial', 10), width=30, height=3)
                entry.grid(row=i, column=1, padx=10, pady=5)
                entry.insert('1.0', urun.get(field_name, ''))
            else:
                entry = tk.Entry(dialog, font=('Arial', 10), width=30)
                entry.grid(row=i, column=1, padx=10, pady=5)
                entry.insert(0, str(urun.get(field_name, '')))
            
            entries[field_name] = entry
        
        def guncelle():
            for field_name, entry in entries.items():
                if field_name == 'aciklama':
                    urun[field_name] = entry.get('1.0', tk.END).strip()
                else:
                    urun[field_name] = entry.get().strip()
            
            try:
                urun['stok'] = float(urun.get('stok', 0) or 0)
                urun['min_stok'] = float(urun.get('min_stok', 5) or 5)
                urun['alis_fiyat'] = float(urun.get('alis_fiyat', 0) or 0)
                urun['satis_fiyat'] = float(urun.get('satis_fiyat', 0) or 0)
            except:
                messagebox.showerror("Hata", "Lütfen sayısal değerleri doğru girin!")
                return
            
            self.urunler[urun_index] = urun
            self.urun_kaydet()
            self.urun_listele()
            dialog.destroy()
            messagebox.showinfo("Başarılı", "Ürün güncellendi!")
        
        def sil():
            onay = messagebox.askyesno("Onay", "Bu ürünü silmek istediğinize emin misiniz?")
            if onay:
                self.urunler.pop(urun_index)
                self.urun_kaydet()
                self.urun_listele()
                dialog.destroy()
                messagebox.showinfo("Başarılı", "Ürün silindi!")
        
        btn_frame = tk.Frame(dialog)
        btn_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)
        
        btn_guncelle = tk.Button(btn_frame, text="Güncelle", font=('Arial', 11, 'bold'),
                                bg="#4CAF50", fg="white", width=12, command=guncelle)
        btn_guncelle.pack(side=tk.LEFT, padx=5)
        
        btn_sil = tk.Button(btn_frame, text="Sil", font=('Arial', 11, 'bold'),
                           bg="#f44336", fg="white", width=12, command=sil)
        btn_sil.pack(side=tk.LEFT, padx=5)
    
    def kar_analizi_ekrani(self):
        """Kâr Analizi - Gelişmiş 10x"""
        try:
            self.icerik_temizle()
        except Exception as e:
            messagebox.showerror("Hata", f"Ekran temizleme hatası: {str(e)}")
            return
        
        # Başlık
        baslik_frame = tk.Frame(self.icerik_cerceve, bg=self.colors['white'], height=60)
        baslik_frame.pack(side=tk.TOP, fill=tk.X, padx=20, pady=10)
        baslik_frame.pack_propagate(False)
        
        tk.Label(baslik_frame, text="📊 Kâr Analizi ve Raporlama", 
                font=('Segoe UI', 20, 'bold'), bg=self.colors['white'],
                fg=self.colors['primary']).pack(side=tk.LEFT, pady=10)
        
        # Butonlar
        btn_frame = tk.Frame(baslik_frame, bg=self.colors['white'])
        btn_frame.pack(side=tk.RIGHT)
        
        btn_sifirla = tk.Button(btn_frame, text="🗑️ Verileri Sıfırla", 
                               font=('Segoe UI', 9, 'bold'),
                               bg=self.colors['danger'], fg=self.colors['white'],
                               relief=tk.FLAT, cursor='hand2', padx=12, pady=6,
                               command=self.kar_analizi_sifirla)
        btn_sifirla.pack(side=tk.LEFT, padx=5)
        
        btn_yenile = tk.Button(btn_frame, text="🔄 Yenile", 
                              font=('Segoe UI', 9, 'bold'),
                              bg=self.colors['info'], fg=self.colors['white'],
                              relief=tk.FLAT, cursor='hand2', padx=12, pady=6,
                              command=self.kar_analizi_ekrani)
        btn_yenile.pack(side=tk.LEFT, padx=5)
        
        # Ana içerik
        main_frame = tk.Frame(self.icerik_cerceve, bg=self.colors['light'])
        main_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Hata kontrolü ile toplam değerleri hesapla
        try:
            toplam_stok_degeri = sum(float(u.get('stok', 0)) * float(u.get('alis_fiyat', 0)) for u in self.urunler)
            toplam_satis_degeri = sum(float(u.get('stok', 0)) * float(u.get('satis_fiyat', 0)) for u in self.urunler)
            potansiyel_kar = toplam_satis_degeri - toplam_stok_degeri
            kar_yuzdesi = (potansiyel_kar / toplam_stok_degeri * 100) if toplam_stok_degeri > 0 else 0
        except Exception as e:
            messagebox.showerror("Hata", f"Hesaplama hatası: {str(e)}")
            return
        
        # Aylık analiz - Son 12 ay
        try:
            aylik_veriler = self.aylik_kar_hesapla()
        except Exception as e:
            messagebox.showwarning("Uyarı", f"Aylık veri hesaplama hatası: {str(e)}")
            aylik_veriler = []
        
        # Üst kartlar - Özet bilgiler
        ozet_frame = tk.Frame(main_frame, bg=self.colors['light'])
        ozet_frame.pack(side=tk.TOP, fill=tk.X, pady=10)
        
        def create_summary_card(parent, title, value, subtitle, color, icon):
            card = tk.Frame(parent, bg=color, relief=tk.FLAT, bd=0)
            card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10)
            
            tk.Label(card, text=icon, font=('Segoe UI', 36), 
                    bg=color, fg=self.colors['white']).pack(pady=15)
            tk.Label(card, text=title, font=('Segoe UI', 12), 
                    bg=color, fg=self.colors['white']).pack()
            tk.Label(card, text=value, font=('Segoe UI', 24, 'bold'), 
                    bg=color, fg=self.colors['white']).pack(pady=5)
            tk.Label(card, text=subtitle, font=('Segoe UI', 10), 
                    bg=color, fg=self.colors['white']).pack(pady=5)
        
        create_summary_card(ozet_frame, "Toplam Stok Değeri", 
                          f"{toplam_stok_degeri:,.2f} ₺", 
                          f"{len(self.urunler)} ürün", 
                          self.colors['primary'], "💰")
        create_summary_card(ozet_frame, "Potansiyel Satış", 
                          f"{toplam_satis_degeri:,.2f} ₺", 
                          "Tüm stok satılırsa", 
                          self.colors['success'], "💵")
        create_summary_card(ozet_frame, "Potansiyel Kâr", 
                          f"{potansiyel_kar:,.2f} ₺", 
                          f"%{kar_yuzdesi:.1f} kâr marjı", 
                          self.colors['warning'], "📈")
        
        # Aylık kâr/zarar
        try:
            bu_ay_kar = aylik_veriler[0]['kar'] if aylik_veriler else 0
            gecen_ay_kar = aylik_veriler[1]['kar'] if len(aylik_veriler) > 1 else 0
            buyume = ((bu_ay_kar - gecen_ay_kar) / gecen_ay_kar * 100) if gecen_ay_kar > 0 else 0
            buyume_icon = "📈" if buyume >= 0 else "📉"
            buyume_color = self.colors['success'] if buyume >= 0 else self.colors['danger']
        except:
            bu_ay_kar = 0
            buyume = 0
            buyume_icon = "📊"
            buyume_color = self.colors['info']
        
        create_summary_card(ozet_frame, "Bu Ay Kâr", 
                          f"{bu_ay_kar:,.2f} ₺", 
                          f"{buyume_icon} %{abs(buyume):.1f} {'artış' if buyume >= 0 else 'düşüş'}", 
                          buyume_color, "💎")
        
        # Aylık grafik - Düzeltilmiş
        try:
            grafik_frame = tk.Frame(main_frame, bg=self.colors['white'], relief=tk.FLAT, bd=0)
            grafik_frame.pack(side=tk.TOP, fill=tk.X, pady=10)
            
            tk.Label(grafik_frame, text="📊 Aylık Kâr/Zarar Grafiği (Son 12 Ay)", 
                    font=('Segoe UI', 16, 'bold'), bg=self.colors['white'],
                    fg=self.colors['primary']).pack(pady=15)
            
            # Canvas - Sabit genişlik
            grafik_canvas = tk.Canvas(grafik_frame, bg=self.colors['light'], height=250, width=1100)
            grafik_canvas.pack(padx=20, pady=10)
            
            if aylik_veriler and len(aylik_veriler) > 0:
                # Grafik parametreleri
                canvas_width = 1100
                canvas_height = 250
                margin_left = 60
                margin_right = 40
                margin_top = 30
                margin_bottom = 50
                
                graph_width = canvas_width - margin_left - margin_right
                graph_height = canvas_height - margin_top - margin_bottom
                
                # Maksimum değeri bul
                max_kar = max([abs(a['kar']) for a in aylik_veriler] + [100])
                bar_width = graph_width / len(aylik_veriler) - 10
                
                # Y ekseni çizgileri ve değerleri
                for i in range(5):
                    y = margin_top + (graph_height / 4) * i
                    value = max_kar - (max_kar / 2) * i
                    grafik_canvas.create_line(margin_left, y, canvas_width - margin_right, y, 
                                            fill='#E0E0E0', width=1)
                    grafik_canvas.create_text(margin_left - 10, y, text=f"{value:.0f}", 
                                            font=('Segoe UI', 8), anchor='e')
                
                # Sıfır çizgisi (kalın)
                zero_y = margin_top + graph_height / 2
                grafik_canvas.create_line(margin_left, zero_y, canvas_width - margin_right, zero_y, 
                                        fill=self.colors['dark'], width=2)
                
                # Barları çiz
                for i, ay_data in enumerate(aylik_veriler):
                    kar = ay_data['kar']
                    
                    # Bar pozisyonu
                    x1 = margin_left + i * (graph_width / len(aylik_veriler)) + 5
                    x2 = x1 + bar_width
                    
                    # Bar yüksekliği
                    if kar >= 0:
                        bar_height = (kar / max_kar) * (graph_height / 2)
                        y1 = zero_y - bar_height
                        y2 = zero_y
                        color = self.colors['success']
                    else:
                        bar_height = (abs(kar) / max_kar) * (graph_height / 2)
                        y1 = zero_y
                        y2 = zero_y + bar_height
                        color = self.colors['danger']
                    
                    # Bar çiz
                    grafik_canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline=color, width=0)
                    
                    # Değer etiketi
                    grafik_canvas.create_text((x1 + x2) / 2, y1 - 5 if kar >= 0 else y2 + 5, 
                                            text=f"{kar:.0f}", font=('Segoe UI', 7, 'bold'), 
                                            fill=color)
                    
                    # Ay etiketi
                    grafik_canvas.create_text((x1 + x2) / 2, canvas_height - margin_bottom + 15, 
                                            text=ay_data['ay'], font=('Segoe UI', 9), 
                                            angle=0, anchor='n')
                
                # Başlık
                grafik_canvas.create_text(canvas_width / 2, 15, 
                                        text="Kâr (Yeşil) / Zarar (Kırmızı)", 
                                        font=('Segoe UI', 10, 'bold'), fill=self.colors['text'])
            else:
                grafik_canvas.create_text(550, 125, text="Henüz veri yok", 
                                        font=('Segoe UI', 14), fill=self.colors['text'])
        except Exception as e:
            tk.Label(grafik_frame, text=f"Grafik yüklenemedi: {str(e)}", 
                    font=('Segoe UI', 10), bg=self.colors['white'],
                    fg=self.colors['danger']).pack(pady=10)
        
        # Alt kısım - Üç kolon
        alt_frame = tk.Frame(main_frame, bg=self.colors['light'])
        alt_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, pady=10)
        
        # Sol kolon - En karlı ürünler
        sol_frame = tk.Frame(alt_frame, bg=self.colors['white'], relief=tk.FLAT, bd=0)
        sol_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        tk.Label(sol_frame, text="🏆 En Karlı Ürünler", 
                font=('Segoe UI', 16, 'bold'), bg=self.colors['white'],
                fg=self.colors['success']).pack(pady=15)
        
        # Treeview - En karlı ürünler
        tree_frame_karli = tk.Frame(sol_frame, bg=self.colors['white'])
        tree_frame_karli.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        scrollbar_karli = ttk.Scrollbar(tree_frame_karli)
        scrollbar_karli.pack(side=tk.RIGHT, fill=tk.Y)
        
        kolonlar_karli = ('Sıra', 'Ürün Adı', 'Kâr', 'Kâr %')
        karli_tree = ttk.Treeview(tree_frame_karli, columns=kolonlar_karli, 
                                  show='headings', yscrollcommand=scrollbar_karli.set)
        
        karli_tree.heading('Sıra', text='#', anchor='center')
        karli_tree.heading('Ürün Adı', text='Ürün Adı', anchor='w')
        karli_tree.heading('Kâr', text='Kâr (₺)', anchor='e')
        karli_tree.heading('Kâr %', text='Kâr %', anchor='e')
        
        karli_tree.column('Sıra', width=50, anchor='center')
        karli_tree.column('Ürün Adı', width=200, anchor='w')
        karli_tree.column('Kâr', width=100, anchor='e')
        karli_tree.column('Kâr %', width=80, anchor='e')
        
        scrollbar_karli.config(command=karli_tree.yview)
        karli_tree.pack(fill=tk.BOTH, expand=True)
        
        # En karlı ürünleri hesapla ve ekle
        karli_urunler = []
        for u in self.urunler:
            alis = float(u.get('alis_fiyat', 0))
            satis = float(u.get('satis_fiyat', 0))
            kar = satis - alis
            kar_yuzde = (kar / alis * 100) if alis > 0 else 0
            karli_urunler.append((u.get('ad', ''), kar, kar_yuzde, u))
        
        karli_urunler.sort(key=lambda x: x[1], reverse=True)
        
        for i, (ad, kar, kar_yuzde, u) in enumerate(karli_urunler[:20], 1):
            karli_tree.insert('', tk.END, values=(
                i, ad, f"{kar:.2f} ₺", f"%{kar_yuzde:.1f}"
            ))
        
        # Sağ kolon - Düşük karlı ürünler
        sag_frame = tk.Frame(alt_frame, bg=self.colors['white'], relief=tk.FLAT, bd=0)
        sag_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        tk.Label(sag_frame, text="⚠️ Düşük Karlı Ürünler", 
                font=('Segoe UI', 16, 'bold'), bg=self.colors['white'],
                fg=self.colors['danger']).pack(pady=15)
        
        # Treeview - Düşük karlı ürünler
        tree_frame_dusuk = tk.Frame(sag_frame, bg=self.colors['white'])
        tree_frame_dusuk.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        scrollbar_dusuk = ttk.Scrollbar(tree_frame_dusuk)
        scrollbar_dusuk.pack(side=tk.RIGHT, fill=tk.Y)
        
        kolonlar_dusuk = ('Sıra', 'Ürün Adı', 'Kâr', 'Kâr %')
        dusuk_tree = ttk.Treeview(tree_frame_dusuk, columns=kolonlar_dusuk, 
                                  show='headings', yscrollcommand=scrollbar_dusuk.set)
        
        dusuk_tree.heading('Sıra', text='#', anchor='center')
        dusuk_tree.heading('Ürün Adı', text='Ürün Adı', anchor='w')
        dusuk_tree.heading('Kâr', text='Kâr (₺)', anchor='e')
        dusuk_tree.heading('Kâr %', text='Kâr %', anchor='e')
        
        dusuk_tree.column('Sıra', width=50, anchor='center')
        dusuk_tree.column('Ürün Adı', width=200, anchor='w')
        dusuk_tree.column('Kâr', width=100, anchor='e')
        dusuk_tree.column('Kâr %', width=80, anchor='e')
        
        scrollbar_dusuk.config(command=dusuk_tree.yview)
        dusuk_tree.pack(fill=tk.BOTH, expand=True)
        
        # Düşük karlı ürünleri ekle (ters sıra)
        for i, (ad, kar, kar_yuzde, u) in enumerate(reversed(karli_urunler[-20:]), 1):
            dusuk_tree.insert('', tk.END, values=(
                i, ad, f"{kar:.2f} ₺", f"%{kar_yuzde:.1f}"
            ))
    
    def aylik_kar_hesapla(self):
        """Son 12 ayın kâr/zarar hesabı"""
        try:
            aylik_data = {}
            simdi = datetime.now()
            
            # Son 12 ay için boş veri oluştur
            for i in range(12):
                ay_tarih = datetime(simdi.year, simdi.month, 1) - timedelta(days=i*30)
                ay_key = ay_tarih.strftime("%Y-%m")
                ay_adi = ay_tarih.strftime("%b %y")
                aylik_data[ay_key] = {'ay': ay_adi, 'satis': 0, 'maliyet': 0, 'kar': 0}
            
            # Fişlerden satış verilerini topla
            for fis in self.fisler:
                try:
                    if fis.get('tip') == 'tahsilat':
                        continue
                    
                    fis_tarih = datetime.strptime(fis['tarih'].split()[0], "%d.%m.%Y")
                    ay_key = fis_tarih.strftime("%Y-%m")
                    
                    if ay_key in aylik_data:
                        if fis.get('tip') == 'iade':
                            aylik_data[ay_key]['satis'] -= fis.get('toplam', 0)
                        else:
                            aylik_data[ay_key]['satis'] += fis.get('toplam', 0)
                        
                        # Maliyet hesapla
                        for urun in fis.get('urunler', []):
                            for u in self.urunler:
                                if u.get('kod') == urun.get('kod'):
                                    maliyet = float(u.get('alis_fiyat', 0)) * urun.get('adet', 0)
                                    if fis.get('tip') == 'iade':
                                        aylik_data[ay_key]['maliyet'] -= maliyet
                                    else:
                                        aylik_data[ay_key]['maliyet'] += maliyet
                                    break
                except Exception as e:
                    continue
            
            # Kâr hesapla
            for ay_key in aylik_data:
                aylik_data[ay_key]['kar'] = aylik_data[ay_key]['satis'] - aylik_data[ay_key]['maliyet']
            
            # Sırala (en yeni ay önce)
            sorted_data = sorted(aylik_data.items(), key=lambda x: x[0], reverse=True)
            return [data[1] for data in sorted_data]
        
        except Exception as e:
            return []
    
    def kar_analizi_sifirla(self):
        """Kâr analizi verilerini sıfırla"""
        try:
            onay = messagebox.askyesnocancel(
                "Veri Sıfırlama",
                "Hangi verileri sıfırlamak istiyorsunuz?\n\n"
                "EVET: Tüm fişleri sil (Stoklar geri alınır)\n"
                "HAYIR: Sadece aylık istatistikleri sıfırla\n"
                "İPTAL: İşlemi iptal et"
            )
            
            if onay is None:  # İptal
                return
            elif onay:  # Evet - Tüm fişleri sil
                onay2 = messagebox.askyesno(
                    "Kritik Uyarı!",
                    "⚠️ TÜM FİŞLER SİLİNECEK! ⚠️\n\n"
                    "Bu işlem geri alınamaz!\n"
                    "Stoklar geri alınacak, müşteri borçları düzeltilecek.\n\n"
                    "Devam etmek istediğinize emin misiniz?"
                )
                
                if not onay2:
                    return
                
                # Tüm fişleri sil ve stokları geri al
                for fis in self.fisler[:]:
                    try:
                        if fis.get('tip') != 'tahsilat' and 'urunler' in fis:
                            for urun_fis in fis['urunler']:
                                for u in self.urunler:
                                    if u.get('kod') == urun_fis['kod']:
                                        if fis.get('tip') == 'iade':
                                            u['stok'] = float(u.get('stok', 0)) - urun_fis['adet']
                                        else:
                                            u['stok'] = float(u.get('stok', 0)) + urun_fis['adet']
                                        break
                        
                        # Müşteri borç/alacak düzelt
                        musteri_kod = fis['musteri'].get('kod')
                        for m in self.musteriler:
                            if m.get('kod') == musteri_kod:
                                if fis.get('tip') == 'tahsilat':
                                    m['borc'] = float(m.get('borc', 0)) + fis.get('tutar', 0)
                                elif fis.get('tip') == 'iade':
                                    m['alacak'] = float(m.get('alacak', 0)) - fis.get('toplam', 0)
                                else:
                                    m['borc'] = float(m.get('borc', 0)) - fis.get('toplam', 0)
                                break
                    except Exception as e:
                        continue
                
                self.fisler = []
                self.fis_kaydet()
                self.urun_kaydet()
                self.musteri_kaydet()
                
                messagebox.showinfo("Başarılı", "Tüm fişler silindi, stoklar ve borçlar düzeltildi!")
                self.kar_analizi_ekrani()
            
            else:  # Hayır - Sadece istatistikleri sıfırla
                messagebox.showinfo("Bilgi", "Aylık istatistikler yeniden hesaplandı!")
                self.kar_analizi_ekrani()
        
        except Exception as e:
            messagebox.showerror("Hata", f"Sıfırlama hatası: {str(e)}")
    
    def fis_yukle(self):
        """Fişleri dosyadan yükle"""
        try:
            if os.path.exists(self.fis_dosya):
                with open(self.fis_dosya, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            messagebox.showerror("Hata", f"Fiş yükleme hatası: {str(e)}")
        return []
    
    def fis_kaydet(self):
        """Fişleri dosyaya kaydet - Hata korumalı"""
        try:
            # Yedek oluştur
            if os.path.exists(self.fis_dosya):
                import shutil
                shutil.copy(self.fis_dosya, self.fis_dosya + '.backup')
            
            with open(self.fis_dosya, 'w', encoding='utf-8') as f:
                json.dump(self.fisler, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Kritik Hata", f"Fiş kaydetme hatası: {str(e)}")
    
    def ayarlar_yukle(self):
        """Ayarları yükle - Hata korumalı"""
        try:
            ayarlar_dosya = getattr(self, 'ayarlar_dosya', 'ayarlar.json')
            if os.path.exists(ayarlar_dosya):
                with open(ayarlar_dosya, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        return data
        except Exception as e:
            print(f"Ayarlar yükleme hatası: {e}")
        
        return {'koyu_tema': False, 'otomatik_yedek': True, 'son_yedek': None}
    
    def ayarlar_kaydet(self):
        """Ayarları kaydet"""
        try:
            ayarlar_data = {
                'koyu_tema': self.koyu_tema,
                'otomatik_yedek': self.otomatik_yedek,
                'son_yedek': self.son_yedek
            }
            with open(self.ayarlar_dosya, 'w', encoding='utf-8') as f:
                json.dump(ayarlar_data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Hata", f"Ayarlar kaydedilemedi: {str(e)}")
    
    def tam_yedek_al(self, hedef_klasor=None):
        """Tüm verilerin tam yedeğini al"""
        try:
            # Hedef klasör belirtilmemişse varsayılan kullan
            if hedef_klasor is None:
                hedef_klasor = self.yedek_klasor
                # Yedek klasörü oluştur
                if not os.path.exists(hedef_klasor):
                    os.makedirs(hedef_klasor)
            
            # Tarih damgası
            tarih = datetime.now().strftime("%Y%m%d_%H%M%S")
            yedek_adi = f"Yedek_{tarih}"
            yedek_yolu = os.path.join(hedef_klasor, yedek_adi)
            os.makedirs(yedek_yolu)
            
            # Dosyaları kopyala
            import shutil
            dosyalar = [
                self.musteri_dosya,
                self.urun_dosya,
                self.fis_dosya,
                self.ayarlar_dosya
            ]
            
            kopyalanan = 0
            for dosya in dosyalar:
                if os.path.exists(dosya):
                    shutil.copy(dosya, os.path.join(yedek_yolu, dosya))
                    kopyalanan += 1
            
            # Yedek bilgisi kaydet
            yedek_bilgi = {
                'tarih': datetime.now().strftime("%d.%m.%Y %H:%M:%S"),
                'musteri_sayisi': len(self.musteriler),
                'urun_sayisi': len(self.urunler),
                'fis_sayisi': len(self.fisler),
                'dosya_sayisi': kopyalanan
            }
            
            with open(os.path.join(yedek_yolu, 'yedek_bilgi.json'), 'w', encoding='utf-8') as f:
                json.dump(yedek_bilgi, f, ensure_ascii=False, indent=2)
            
            # Son yedek tarihini güncelle
            self.son_yedek = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
            self.ayarlar_kaydet()
            
            messagebox.showinfo("Başarılı", 
                f"✅ Tam yedek alındı!\n\n"
                f"Konum: {yedek_yolu}\n"
                f"Müşteri: {len(self.musteriler)}\n"
                f"Ürün: {len(self.urunler)}\n"
                f"Fiş: {len(self.fisler)}\n"
                f"Dosya: {kopyalanan}")
            
            return yedek_yolu
        
        except Exception as e:
            messagebox.showerror("Hata", f"Yedekleme hatası: {str(e)}")
            return None
    
    def yedek_al_klasor_sec(self):
        """Klasör seçerek yedek al"""
        from tkinter import filedialog
        
        # Klasör seç
        hedef_klasor = filedialog.askdirectory(
            title="Yedek Klasörü Seçin",
            initialdir=os.path.expanduser("~")
        )
        
        if hedef_klasor:
            self.tam_yedek_al(hedef_klasor)
    
    def yedek_yukle_klasor_sec(self):
        """Klasörden yedek seçerek geri yükle"""
        from tkinter import filedialog
        
        # Yedek klasörü seç
        yedek_klasor = filedialog.askdirectory(
            title="Yedek Klasörü Seçin (Yedek_YYYYMMDD_HHMMSS formatında)",
            initialdir=os.path.expanduser("~")
        )
        
        if yedek_klasor:
            # Klasörde yedek_bilgi.json var mı kontrol et
            bilgi_dosya = os.path.join(yedek_klasor, 'yedek_bilgi.json')
            if os.path.exists(bilgi_dosya):
                self.yedek_geri_yukle(yedek_klasor)
            else:
                messagebox.showerror("Hata", 
                    "Seçilen klasör geçerli bir yedek klasörü değil!\n\n"
                    "Yedek klasöründe 'yedek_bilgi.json' dosyası olmalı.")

    
    def yedek_geri_yukle(self, yedek_yolu):
        """Yedekten geri yükle"""
        try:
            import shutil
            
            # Onay
            onay = messagebox.askyesno(
                "Geri Yükleme Onayı",
                "⚠️ DİKKAT! ⚠️\n\n"
                "Mevcut tüm veriler silinecek ve\n"
                "yedekten geri yüklenecek!\n\n"
                "Devam etmek istediğinize emin misiniz?"
            )
            
            if not onay:
                return False
            
            # Mevcut verileri yedekle (güvenlik)
            self.tam_yedek_al()
            
            # Dosyaları geri yükle
            dosyalar = [
                self.musteri_dosya,
                self.urun_dosya,
                self.fis_dosya,
                self.ayarlar_dosya
            ]
            
            yuklenen = 0
            for dosya in dosyalar:
                yedek_dosya = os.path.join(yedek_yolu, dosya)
                if os.path.exists(yedek_dosya):
                    shutil.copy(yedek_dosya, dosya)
                    yuklenen += 1
            
            # Verileri yeniden yükle
            self.musteriler = self.musteri_yukle()
            self.urunler = self.urun_yukle()
            self.fisler = self.fis_yukle()
            self.ayarlar = self.ayarlar_yukle()
            
            messagebox.showinfo("Başarılı", 
                f"✅ Yedek geri yüklendi!\n\n"
                f"{yuklenen} dosya geri yüklendi.\n"
                f"Program yeniden başlatılıyor...")
            
            # Programı yeniden başlat
            self.root.destroy()
            os.execl(sys.executable, sys.executable, *sys.argv)
            
            return True
        
        except Exception as e:
            messagebox.showerror("Hata", f"Geri yükleme hatası: {str(e)}")
            return False
    
    def otomatik_yedek_kontrol(self):
        """Otomatik yedek kontrolü - Haftada bir"""
        try:
            if not self.son_yedek:
                # İlk yedek
                self.tam_yedek_al()
                return
            
            # Son yedek tarihini kontrol et
            son_yedek_tarih = datetime.strptime(self.son_yedek, "%d.%m.%Y %H:%M:%S")
            simdi = datetime.now()
            fark = simdi - son_yedek_tarih
            
            # 7 günden fazla geçmişse yedek al
            if fark.days >= 7:
                onay = messagebox.askyesno(
                    "Otomatik Yedekleme",
                    f"Son yedek: {self.son_yedek}\n"
                    f"({fark.days} gün önce)\n\n"
                    "Otomatik yedek almak ister misiniz?"
                )
                
                if onay:
                    self.tam_yedek_al()
        except:
            pass
    
    def ayarlar_ekrani(self):
        """Ayarlar ve Yedekleme Ekranı"""
        try:
            self.icerik_temizle()
        except:
            return
        
        # Başlık
        baslik_frame = tk.Frame(self.icerik_cerceve, bg=self.colors['white'], height=60)
        baslik_frame.pack(side=tk.TOP, fill=tk.X, padx=20, pady=10)
        baslik_frame.pack_propagate(False)
        
        tk.Label(baslik_frame, text="⚙️ Ayarlar ve Yedekleme", 
                font=('Segoe UI', 20, 'bold'), bg=self.colors['white'],
                fg=self.colors['primary']).pack(side=tk.LEFT, pady=10)
        
        # Ana içerik
        main_frame = tk.Frame(self.icerik_cerceve, bg=self.colors['light'])
        main_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Sol panel - Ayarlar
        sol_panel = tk.Frame(main_frame, bg=self.colors['white'], relief=tk.FLAT, bd=0)
        sol_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        tk.Label(sol_panel, text="🎨 Görünüm Ayarları", 
                font=('Segoe UI', 16, 'bold'), bg=self.colors['white'],
                fg=self.colors['primary']).pack(pady=15)
        
        # Koyu tema
        tema_frame = tk.Frame(sol_panel, bg=self.colors['white'])
        tema_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tema_var = tk.BooleanVar(value=self.koyu_tema)
        tk.Checkbutton(tema_frame, text="🌙 Koyu Tema", variable=tema_var,
                      font=('Segoe UI', 12), bg=self.colors['white'],
                      command=lambda: self.tema_degistir(tema_var.get())).pack(anchor='w')
        tk.Label(tema_frame, text="Programı koyu temada kullan (Yeniden başlatma gerekir)",
                font=('Segoe UI', 9), bg=self.colors['white'],
                fg=self.colors['text']).pack(anchor='w', padx=25)
        
        ttk.Separator(sol_panel, orient='horizontal').pack(fill=tk.X, padx=20, pady=15)
        
        tk.Label(sol_panel, text="💾 Yedekleme Ayarları", 
                font=('Segoe UI', 16, 'bold'), bg=self.colors['white'],
                fg=self.colors['success']).pack(pady=15)
        
        # Otomatik yedek
        yedek_frame = tk.Frame(sol_panel, bg=self.colors['white'])
        yedek_frame.pack(fill=tk.X, padx=20, pady=10)
        
        yedek_var = tk.BooleanVar(value=self.otomatik_yedek)
        tk.Checkbutton(yedek_frame, text="📅 Otomatik Yedekleme (Haftada 1)",
                      variable=yedek_var, font=('Segoe UI', 12),
                      bg=self.colors['white'],
                      command=lambda: self.otomatik_yedek_ayarla(yedek_var.get())).pack(anchor='w')
        tk.Label(yedek_frame, text="Her hafta otomatik yedek alınır",
                font=('Segoe UI', 9), bg=self.colors['white'],
                fg=self.colors['text']).pack(anchor='w', padx=25)
        
        # Son yedek bilgisi
        if self.son_yedek:
            tk.Label(yedek_frame, text=f"Son yedek: {self.son_yedek}",
                    font=('Segoe UI', 10, 'bold'), bg=self.colors['white'],
                    fg=self.colors['success']).pack(anchor='w', padx=25, pady=5)
        
        # Sağ panel - Yedekleme İşlemleri
        sag_panel = tk.Frame(main_frame, bg=self.colors['white'], relief=tk.FLAT, bd=0)
        sag_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        tk.Label(sag_panel, text="💾 Yedekleme İşlemleri", 
                font=('Segoe UI', 16, 'bold'), bg=self.colors['white'],
                fg=self.colors['warning']).pack(pady=15)
        
        # Yedek al butonu (Varsayılan)
        btn_yedek_al = tk.Button(sag_panel, text="💾 Tam Yedek Al (Varsayılan Klasör)",
                                font=('Segoe UI', 11, 'bold'),
                                bg=self.colors['success'], fg=self.colors['white'],
                                relief=tk.FLAT, cursor='hand2',
                                padx=20, pady=12,
                                command=self.tam_yedek_al)
        btn_yedek_al.pack(pady=5, padx=20, fill=tk.X)
        
        # Yedek al butonu (Klasör seç)
        btn_yedek_al_sec = tk.Button(sag_panel, text="📁 Klasör Seçerek Yedek Al",
                                font=('Segoe UI', 11, 'bold'),
                                bg="#00897b", fg=self.colors['white'],
                                relief=tk.FLAT, cursor='hand2',
                                padx=20, pady=12,
                                command=self.yedek_al_klasor_sec)
        btn_yedek_al_sec.pack(pady=5, padx=20, fill=tk.X)
        
        tk.Label(sag_panel, text="Tüm verilerin yedeğini al\n(Müşteriler, Ürünler, Fişler, Ayarlar)",
                font=('Segoe UI', 9), bg=self.colors['white'],
                fg=self.colors['text']).pack(pady=5)
        
        ttk.Separator(sag_panel, orient='horizontal').pack(fill=tk.X, padx=20, pady=15)
        
        # Yedek listesi
        tk.Label(sag_panel, text="📂 Mevcut Yedekler", 
                font=('Segoe UI', 14, 'bold'), bg=self.colors['white'],
                fg=self.colors['info']).pack(pady=10)
        
        # Yedek listesi frame
        yedek_list_frame = tk.Frame(sag_panel, bg=self.colors['white'])
        yedek_list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        scrollbar = ttk.Scrollbar(yedek_list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        yedek_listbox = tk.Listbox(yedek_list_frame, font=('Segoe UI', 10),
                                   yscrollcommand=scrollbar.set, height=10)
        yedek_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=yedek_listbox.yview)
        
        # Yedekleri listele
        try:
            if os.path.exists(self.yedek_klasor):
                yedekler = sorted(os.listdir(self.yedek_klasor), reverse=True)
                for yedek in yedekler:
                    yedek_yolu = os.path.join(self.yedek_klasor, yedek)
                    if os.path.isdir(yedek_yolu):
                        # Yedek bilgisini oku
                        bilgi_dosya = os.path.join(yedek_yolu, 'yedek_bilgi.json')
                        if os.path.exists(bilgi_dosya):
                            with open(bilgi_dosya, 'r', encoding='utf-8') as f:
                                bilgi = json.load(f)
                                yedek_listbox.insert(tk.END, 
                                    f"{bilgi['tarih']} - M:{bilgi['musteri_sayisi']} Ü:{bilgi['urun_sayisi']} F:{bilgi['fis_sayisi']}")
                        else:
                            yedek_listbox.insert(tk.END, yedek)
        except:
            yedek_listbox.insert(tk.END, "Henüz yedek yok")
        
        # Geri yükle butonu
        def geri_yukle_secili():
            secim = yedek_listbox.curselection()
            if not secim:
                messagebox.showwarning("Uyarı", "Lütfen bir yedek seçin!")
                return
            
            yedek_adi = yedekler[secim[0]]
            yedek_yolu = os.path.join(self.yedek_klasor, yedek_adi)
            self.yedek_geri_yukle(yedek_yolu)
        
        btn_geri_yukle = tk.Button(sag_panel, text="↩️ Seçili Yedeği Geri Yükle",
                                  font=('Segoe UI', 11, 'bold'),
                                  bg=self.colors['warning'], fg=self.colors['white'],
                                  relief=tk.FLAT, cursor='hand2',
                                  padx=15, pady=10,
                                  command=geri_yukle_secili)
        btn_geri_yukle.pack(pady=5, padx=20, fill=tk.X)
        
        # Klasörden yedek seç butonu
        btn_klasor_sec = tk.Button(sag_panel, text="📂 Klasörden Yedek Seç",
                                  font=('Segoe UI', 11, 'bold'),
                                  bg="#f57c00", fg=self.colors['white'],
                                  relief=tk.FLAT, cursor='hand2',
                                  padx=15, pady=10,
                                  command=self.yedek_yukle_klasor_sec)
        btn_klasor_sec.pack(pady=5, padx=20, fill=tk.X)
    
    def tema_degistir(self, koyu):
        """Temayı değiştir"""
        self.koyu_tema = koyu
        self.ayarlar_kaydet()
        
        onay = messagebox.askyesno(
            "Tema Değişikliği",
            "Tema değişikliği için program yeniden başlatılmalı.\n\n"
            "Şimdi yeniden başlatmak ister misiniz?"
        )
        
        if onay:
            self.root.destroy()
            os.execl(sys.executable, sys.executable, *sys.argv)
    
    def otomatik_yedek_ayarla(self, aktif):
        """Otomatik yedeklemeyi aç/kapat"""
        self.otomatik_yedek = aktif
        self.ayarlar_kaydet()
        messagebox.showinfo("Başarılı", 
            f"Otomatik yedekleme {'açıldı' if aktif else 'kapatıldı'}!")
    
    def satis_ekrani(self):
        """Bilgi fişi ekranı"""
        self.icerik_temizle()
        self.secili_musteri = None
        self.fis_urunler = []
        
        # Üst panel - Müşteri seçimi
        ust_panel = tk.Frame(self.icerik_cerceve, bg="white")
        ust_panel.pack(side=tk.TOP, fill=tk.X, padx=10, pady=10)
        
        tk.Label(ust_panel, text="Müşteri:", font=('Arial', 11, 'bold'), bg="white").pack(side=tk.LEFT, padx=5)
        
        self.musteri_label = tk.Label(ust_panel, text="Müşteri seçilmedi", 
                                      font=('Arial', 11), bg="#ffebee", 
                                      fg="#c62828", padx=10, pady=5, relief=tk.RIDGE)
        self.musteri_label.pack(side=tk.LEFT, padx=5)
        
        btn_musteri_sec = tk.Button(ust_panel, text="👤 Müşteri Seç", font=('Arial', 10),
                                    bg="#2196F3", fg="white", width=15, height=2,
                                    command=self.musteri_sec_dialog)
        btn_musteri_sec.pack(side=tk.LEFT, padx=10)
        
        btn_urun_ekle = tk.Button(ust_panel, text="+ Ürün Ekle", font=('Arial', 10, 'bold'),
                                 bg="#4CAF50", fg="white", width=15, height=2,
                                 command=self.fis_urun_ekle_dialog)
        btn_urun_ekle.pack(side=tk.LEFT, padx=5)
        
        btn_fis_olustur = tk.Button(ust_panel, text="📄 Fiş Oluştur", font=('Arial', 10, 'bold'),
                                    bg="#ff9800", fg="white", width=15, height=2,
                                    command=self.fis_olustur)
        btn_fis_olustur.pack(side=tk.RIGHT, padx=5)
        
        # Orta panel - Ürün listesi
        orta_panel = tk.Frame(self.icerik_cerceve, bg="white")
        orta_panel.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Treeview
        scrollbar = ttk.Scrollbar(orta_panel)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        kolonlar = ('Stok Adı', 'Miktar', 'Birim', 'Birim Fiyat', 'Tutar')
        self.fis_tree = ttk.Treeview(orta_panel, columns=kolonlar, show='headings',
                                     yscrollcommand=scrollbar.set, height=12)
        
        self.fis_tree.heading('Stok Adı', text='Stok Adı', anchor='w')
        self.fis_tree.heading('Miktar', text='Miktar', anchor='center')
        self.fis_tree.heading('Birim', text='Birim', anchor='center')
        self.fis_tree.heading('Birim Fiyat', text='Birim Fiyat', anchor='e')
        self.fis_tree.heading('Tutar', text='Tutar', anchor='e')
        
        self.fis_tree.column('Stok Adı', width=280, anchor='w', stretch=False)
        self.fis_tree.column('Miktar', width=80, anchor='center', stretch=False)
        self.fis_tree.column('Birim', width=80, anchor='center', stretch=False)
        self.fis_tree.column('Birim Fiyat', width=120, anchor='e', stretch=False)
        self.fis_tree.column('Tutar', width=120, anchor='e', stretch=False)
        
        scrollbar.config(command=self.fis_tree.yview)
        self.fis_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Çift tıklama ile silme
        self.fis_tree.bind('<Double-1>', self.fis_urun_sil)
        
        # Alt panel - Toplam
        alt_panel = tk.Frame(self.icerik_cerceve, bg="white", height=100)
        alt_panel.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=10)
        alt_panel.pack_propagate(False)
        
        # Toplam bilgileri
        toplam_frame = tk.Frame(alt_panel, bg="white")
        toplam_frame.pack(side=tk.RIGHT, padx=20)
        
        self.genel_toplam_label = tk.Label(toplam_frame, text="Genel Toplam: 0.00 TL",
                                           font=('Arial', 14, 'bold'), bg="white")
        self.genel_toplam_label.pack(anchor=tk.E, pady=2)
        
        self.onceki_bakiye_label = tk.Label(toplam_frame, text="Önceki Bakiye: 0.00 TL",
                                            font=('Arial', 12), bg="white")
        self.onceki_bakiye_label.pack(anchor=tk.E, pady=2)
        
        self.son_bakiye_label = tk.Label(toplam_frame, text="Son Bakiye: 0.00 TL",
                                         font=('Arial', 14, 'bold'), bg="white", fg="#c62828")
        self.son_bakiye_label.pack(anchor=tk.E, pady=2)
    
    def musteri_sec_dialog(self):
        """Müşteri seçme dialogu"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Müşteri Seç")
        dialog.geometry("600x500")
        dialog.transient(self.root)
        dialog.grab_set()
        
        arama_frame = tk.Frame(dialog)
        arama_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=10)
        
        tk.Label(arama_frame, text="Ara:", font=('Arial', 10)).pack(side=tk.LEFT, padx=5)
        arama_entry = tk.Entry(arama_frame, font=('Arial', 11), width=40)
        arama_entry.pack(side=tk.LEFT, padx=5)
        
        list_frame = tk.Frame(dialog)
        list_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        musteri_listbox = tk.Listbox(list_frame, font=('Arial', 11), 
                                     yscrollcommand=scrollbar.set)
        musteri_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=musteri_listbox.yview)
        
        def listele(filtre=""):
            musteri_listbox.delete(0, tk.END)
            for m in self.musteriler:
                ad_soyad = f"{m.get('ad', '')} {m.get('soyad', '')} - {m.get('dukkan', '')} ({m.get('kod', '')})"
                if filtre.lower() in ad_soyad.lower():
                    musteri_listbox.insert(tk.END, ad_soyad)
        
        listele()
        arama_entry.bind('<KeyRelease>', lambda e: listele(arama_entry.get()))
        
        def sec():
            secim = musteri_listbox.curselection()
            if not secim:
                messagebox.showwarning("Uyarı", "Lütfen bir müşteri seçin!")
                return
            
            secili_text = musteri_listbox.get(secim[0])
            kod = secili_text.split('(')[-1].split(')')[0]
            
            for m in self.musteriler:
                if m.get('kod') == kod:
                    self.secili_musteri = m
                    ad_soyad = f"{m.get('ad', '')} {m.get('soyad', '')} - {m.get('dukkan', '')}"
                    self.musteri_label.config(text=ad_soyad, bg="#c8e6c9", fg="#2e7d32")
                    
                    onceki_bakiye = float(m.get('borc', 0)) - float(m.get('alacak', 0))
                    self.onceki_bakiye_label.config(text=f"Önceki Bakiye: {onceki_bakiye:.2f} TL")
                    self.fis_toplam_guncelle()
                    break
            
            dialog.destroy()
        
        btn_sec = tk.Button(dialog, text="Seç", font=('Arial', 11, 'bold'),
                           bg="#4CAF50", fg="white", width=15, command=sec)
        btn_sec.pack(side=tk.BOTTOM, pady=10)
        
        musteri_listbox.bind('<Double-1>', lambda e: sec())
    
    def fis_urun_ekle_dialog(self):
        """Ürün ekleme dialogu - Checkbox ile çoklu seçim"""
        if not self.secili_musteri:
            messagebox.showwarning("Uyarı", "Önce müşteri seçmelisiniz!")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Ürün Ekle")
        dialog.geometry("750x600")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Arama
        arama_frame = tk.Frame(dialog)
        arama_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=10)
        
        tk.Label(arama_frame, text="Ara:", font=('Arial', 10)).pack(side=tk.LEFT, padx=5)
        arama_entry = tk.Entry(arama_frame, font=('Arial', 11), width=40)
        arama_entry.pack(side=tk.LEFT, padx=5)
        
        # Canvas ve scrollbar için frame
        main_frame = tk.Frame(dialog)
        main_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        canvas = tk.Canvas(main_frame, bg="white")
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="white")
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Ürün listesi için değişkenler
        urun_vars = {}
        adet_entries = {}
        
        def listele(filtre=""):
            # Temizle
            for widget in scrollable_frame.winfo_children():
                widget.destroy()
            
            urun_vars.clear()
            adet_entries.clear()
            
            # Başlık
            baslik_frame = tk.Frame(scrollable_frame, bg="#e0e0e0", height=30)
            baslik_frame.pack(fill=tk.X, padx=5, pady=2)
            
            tk.Label(baslik_frame, text="Seç", bg="#e0e0e0", font=('Arial', 9, 'bold'), width=5).pack(side=tk.LEFT, padx=2)
            tk.Label(baslik_frame, text="Ürün Adı", bg="#e0e0e0", font=('Arial', 9, 'bold'), width=30, anchor='w').pack(side=tk.LEFT, padx=2)
            tk.Label(baslik_frame, text="Stok", bg="#e0e0e0", font=('Arial', 9, 'bold'), width=8).pack(side=tk.LEFT, padx=2)
            tk.Label(baslik_frame, text="Fiyat", bg="#e0e0e0", font=('Arial', 9, 'bold'), width=10).pack(side=tk.LEFT, padx=2)
            tk.Label(baslik_frame, text="Adet", bg="#e0e0e0", font=('Arial', 9, 'bold'), width=15).pack(side=tk.LEFT, padx=2)
            
            # Ürünleri listele
            for u in self.urunler:
                urun_text = f"{u.get('ad', '')} {u.get('kod', '')}".lower()
                if filtre.lower() in urun_text:
                    urun_frame = tk.Frame(scrollable_frame, bg="white", relief=tk.RIDGE, bd=1)
                    urun_frame.pack(fill=tk.X, padx=5, pady=2)
                    
                    # Checkbox
                    var = tk.BooleanVar()
                    urun_vars[u.get('kod')] = var
                    chk = tk.Checkbutton(urun_frame, variable=var, bg="white")
                    chk.pack(side=tk.LEFT, padx=5)
                    
                    # Ürün adı
                    tk.Label(urun_frame, text=u.get('ad', ''), bg="white", 
                            font=('Arial', 9), width=30, anchor='w').pack(side=tk.LEFT, padx=2)
                    
                    # Stok
                    stok_text = f"{u.get('stok', 0):.0f}"
                    stok_color = "#f44336" if float(u.get('stok', 0)) == 0 else "#4CAF50"
                    tk.Label(urun_frame, text=stok_text, bg="white", fg=stok_color,
                            font=('Arial', 9, 'bold'), width=8).pack(side=tk.LEFT, padx=2)
                    
                    # Fiyat
                    tk.Label(urun_frame, text=f"{u.get('satis_fiyat', 0):.2f} ₺", bg="white",
                            font=('Arial', 9), width=10).pack(side=tk.LEFT, padx=2)
                    
                    # Adet kontrolleri
                    adet_frame = tk.Frame(urun_frame, bg="white")
                    adet_frame.pack(side=tk.LEFT, padx=5)
                    
                    # Eksi butonu
                    btn_eksi = tk.Button(adet_frame, text="-", font=('Arial', 10, 'bold'),
                                        width=2, bg="#f44336", fg="white",
                                        command=lambda kod=u.get('kod'): adet_azalt(kod))
                    btn_eksi.pack(side=tk.LEFT, padx=2)
                    
                    # Adet entry
                    adet_entry = tk.Entry(adet_frame, font=('Arial', 10), width=5, justify='center')
                    adet_entry.insert(0, "1")
                    adet_entry.pack(side=tk.LEFT, padx=2)
                    adet_entries[u.get('kod')] = adet_entry
                    
                    # Artı butonu
                    btn_arti = tk.Button(adet_frame, text="+", font=('Arial', 10, 'bold'),
                                        width=2, bg="#4CAF50", fg="white",
                                        command=lambda kod=u.get('kod'): adet_artir(kod))
                    btn_arti.pack(side=tk.LEFT, padx=2)
        
        def adet_artir(kod):
            entry = adet_entries.get(kod)
            if entry:
                try:
                    adet = int(entry.get())
                    entry.delete(0, tk.END)
                    entry.insert(0, str(adet + 1))
                except:
                    entry.delete(0, tk.END)
                    entry.insert(0, "1")
        
        def adet_azalt(kod):
            entry = adet_entries.get(kod)
            if entry:
                try:
                    adet = int(entry.get())
                    if adet > 1:
                        entry.delete(0, tk.END)
                        entry.insert(0, str(adet - 1))
                except:
                    entry.delete(0, tk.END)
                    entry.insert(0, "1")
        
        listele()
        arama_entry.bind('<KeyRelease>', lambda e: listele(arama_entry.get()))
        
        # Alt buton
        def ekle_secililer():
            eklenen = 0
            for u in self.urunler:
                kod = u.get('kod')
                if kod in urun_vars and urun_vars[kod].get():
                    try:
                        adet = float(adet_entries[kod].get())
                        if adet <= 0:
                            continue
                        
                        # Stok kontrolü
                        if float(u.get('stok', 0)) < adet:
                            messagebox.showwarning("Uyarı", 
                                f"{u.get('ad', '')} için yetersiz stok! Mevcut: {u.get('stok', 0)}")
                            continue
                        
                        self.fis_urunler.append({
                            'urun': u,
                            'adet': adet
                        })
                        eklenen += 1
                    except:
                        continue
            
            if eklenen > 0:
                self.fis_urun_listele()
                self.fis_toplam_guncelle()
                dialog.destroy()
                messagebox.showinfo("Başarılı", f"{eklenen} ürün eklendi!")
            else:
                messagebox.showwarning("Uyarı", "Lütfen en az bir ürün seçin!")
        
        btn_frame = tk.Frame(dialog)
        btn_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=10)
        
        btn_ekle = tk.Button(btn_frame, text="Seçilenleri Ekle", font=('Arial', 11, 'bold'),
                            bg="#4CAF50", fg="white", width=20, height=2, command=ekle_secililer)
        btn_ekle.pack(side=tk.RIGHT, padx=5)
    
    def fis_urun_listele(self):
        """Fişteki ürünleri listele"""
        for item in self.fis_tree.get_children():
            self.fis_tree.delete(item)
        
        for i, fu in enumerate(self.fis_urunler):
            urun = fu['urun']
            adet = fu['adet']
            fiyat = float(urun.get('satis_fiyat', 0))
            tutar = adet * fiyat
            
            self.fis_tree.insert('', tk.END, iid=str(i), values=(
                urun.get('ad', ''),
                f"{adet:.0f}",
                urun.get('birim', 'PAKET'),
                f"{fiyat:.2f} TL",
                f"{tutar:.2f} TL"
            ))
    
    def fis_urun_sil(self, event):
        """Fişteki ürünü sil"""
        secili = self.fis_tree.selection()
        if not secili:
            return
        
        onay = messagebox.askyesno("Onay", "Bu ürünü fiş listesinden çıkarmak istiyor musunuz?")
        if onay:
            index = int(secili[0])
            self.fis_urunler.pop(index)
            self.fis_urun_listele()
            self.fis_toplam_guncelle()
    
    def fis_toplam_guncelle(self):
        """Fiş toplamını güncelle"""
        toplam = sum(fu['adet'] * float(fu['urun'].get('satis_fiyat', 0)) for fu in self.fis_urunler)
        self.genel_toplam_label.config(text=f"Genel Toplam: {toplam:.2f} TL")
        
        if self.secili_musteri:
            onceki_bakiye = float(self.secili_musteri.get('borc', 0)) - float(self.secili_musteri.get('alacak', 0))
            son_bakiye = onceki_bakiye + toplam
            self.son_bakiye_label.config(text=f"Son Bakiye: {son_bakiye:.2f} TL")
    
    def fis_olustur(self):
        """Fiş oluştur ve kaydet"""
        if not self.secili_musteri:
            messagebox.showwarning("Uyarı", "Lütfen müşteri seçin!")
            return
        
        if not self.fis_urunler:
            messagebox.showwarning("Uyarı", "Lütfen en az bir ürün ekleyin!")
            return
        
        fis_no = f"HSY{len(self.fisler) + 1:05d}"
        tarih = datetime.now().strftime("%d.%m.%Y %H:%M")
        
        toplam = sum(fu['adet'] * float(fu['urun'].get('satis_fiyat', 0)) for fu in self.fis_urunler)
        
        yeni_fis = {
            'fis_no': fis_no,
            'tarih': tarih,
            'musteri': self.secili_musteri,
            'urunler': [
                {
                    'ad': fu['urun'].get('ad', ''),
                    'kod': fu['urun'].get('kod', ''),
                    'adet': fu['adet'],
                    'birim': fu['urun'].get('birim', 'PAKET'),
                    'fiyat': float(fu['urun'].get('satis_fiyat', 0)),
                    'tutar': fu['adet'] * float(fu['urun'].get('satis_fiyat', 0))
                }
                for fu in self.fis_urunler
            ],
            'toplam': toplam
        }
        
        for fu in self.fis_urunler:
            for u in self.urunler:
                if u.get('kod') == fu['urun'].get('kod'):
                    u['stok'] = float(u.get('stok', 0)) - fu['adet']
                    break
        
        for m in self.musteriler:
            if m.get('kod') == self.secili_musteri.get('kod'):
                m['borc'] = float(m.get('borc', 0)) + toplam
                break
        
        self.fisler.append(yeni_fis)
        self.fis_kaydet()
        self.urun_kaydet()
        self.musteri_kaydet()
        
        self.fis_onizleme_goster(yeni_fis)
        
        self.secili_musteri = None
        self.fis_urunler = []
        self.satis_ekrani()
    
    def fis_onizleme_goster(self, fis):
        """Fiş önizleme penceresi - Resimdeki gibi format"""
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Fiş - {fis['fis_no']}")
        dialog.geometry("900x850")
        dialog.transient(self.root)
        
        # Ana frame
        main_frame = tk.Frame(dialog, bg="white", padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        musteri = fis['musteri']
        
        # Üst kısım - Başlık ve tarih
        ust_frame = tk.Frame(main_frame, bg="white")
        ust_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Müşteri dükkan adı
        dukkan_adi = musteri.get('dukkan', 'MÜŞTERİ').upper()
        tk.Label(ust_frame, text=dukkan_adi, 
                font=('Arial', 14, 'bold'), bg="white").pack(side=tk.LEFT)
        
        tarih_frame = tk.Frame(ust_frame, bg="white")
        tarih_frame.pack(side=tk.RIGHT)
        tk.Label(tarih_frame, text=fis['tarih'].split()[0], 
                font=('Arial', 11), bg="white").pack()
        tk.Label(tarih_frame, text=fis['fis_no'], 
                font=('Arial', 11, 'bold'), bg="white").pack()
        
        # Müşteri adresi
        musteri_adres = musteri.get('adres', '').upper() or "ADRES BİLGİSİ YOK"
        tk.Label(main_frame, text=musteri_adres, 
                font=('Arial', 10), bg="white").pack(anchor='w')
        
        # Şehir bilgisi
        sehir_frame = tk.Frame(main_frame, bg="white")
        sehir_frame.pack(fill=tk.X, pady=(5, 10))
        
        tk.Label(sehir_frame, text=musteri.get('il', 'PAMUKKALE'), 
                font=('Arial', 10), bg="white").pack(side=tk.LEFT)
        tk.Label(sehir_frame, text=musteri.get('ilce', 'DENİZLİ'), 
                font=('Arial', 10), bg="white").pack(side=tk.LEFT, padx=(100, 0))
        
        # Müşteri bilgisi
        tk.Label(main_frame, text=f"V. Dairesi {musteri.get('ad', '')} {musteri.get('soyad', '')}", 
                font=('Arial', 10), bg="white").pack(anchor='w', pady=(5, 10))
        
        # Ayırıcı çizgi
        ttk.Separator(main_frame, orient='horizontal').pack(fill=tk.X, pady=5)
        
        # Treeview ile ürün tablosu - mükemmel hizalama
        tree_frame = tk.Frame(main_frame, bg="white")
        tree_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        kolonlar = ('Stok Adı', 'Miktar', 'Birim', 'Birim Fiyat', 'Tutar')
        urun_tree = ttk.Treeview(tree_frame, columns=kolonlar, show='headings', height=10)
        
        urun_tree.heading('Stok Adı', text='Stok Adı', anchor='w')
        urun_tree.heading('Miktar', text='Miktar', anchor='center')
        urun_tree.heading('Birim', text='Birim', anchor='center')
        urun_tree.heading('Birim Fiyat', text='Birim Fiyat', anchor='e')
        urun_tree.heading('Tutar', text='Tutar', anchor='e')
        
        urun_tree.column('Stok Adı', width=280, anchor='w', stretch=False)
        urun_tree.column('Miktar', width=80, anchor='center', stretch=False)
        urun_tree.column('Birim', width=80, anchor='center', stretch=False)
        urun_tree.column('Birim Fiyat', width=120, anchor='e', stretch=False)
        urun_tree.column('Tutar', width=120, anchor='e', stretch=False)
        
        urun_tree.pack(fill=tk.BOTH, expand=True)
        
        # Ürünleri ekle
        for u in fis['urunler']:
            urun_tree.insert('', tk.END, values=(
                u['ad'],
                f"{u['adet']:.0f}",
                u['birim'],
                f"{u['fiyat']:.2f} TL",
                f"{u['tutar']:.2f} TL"
            ))
        
        # Ayırıcı çizgi
        ttk.Separator(main_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
        # Alt kısım - Toplam bilgileri (sağda)
        onceki_bakiye = float(musteri.get('borc', 0)) - float(musteri.get('alacak', 0)) - fis['toplam']
        son_bakiye = float(musteri.get('borc', 0)) - float(musteri.get('alacak', 0))
        
        alt_frame = tk.Frame(main_frame, bg="white")
        alt_frame.pack(fill=tk.X)
        
        # Sağa yasla
        toplam_frame = tk.Frame(alt_frame, bg="white")
        toplam_frame.pack(side=tk.RIGHT, padx=20)
        
        # Genel Toplam
        genel_frame = tk.Frame(toplam_frame, bg="white")
        genel_frame.pack(fill=tk.X, pady=3)
        tk.Label(genel_frame, text="Genel Toplam:", font=('Arial', 12, 'bold'), 
                bg="white", width=18, anchor='e').pack(side=tk.LEFT, padx=5)
        tk.Label(genel_frame, text=f"{fis['toplam']:.2f}", font=('Arial', 12, 'bold'), 
                bg="white", width=10, anchor='e').pack(side=tk.LEFT)
        tk.Label(genel_frame, text="TL", font=('Arial', 12, 'bold'), 
                bg="white").pack(side=tk.LEFT, padx=2)
        
        # Önceki Bakiye
        onceki_frame = tk.Frame(toplam_frame, bg="white")
        onceki_frame.pack(fill=tk.X, pady=3)
        tk.Label(onceki_frame, text="Önceki Bakiye:", font=('Arial', 11), 
                bg="white", width=18, anchor='e').pack(side=tk.LEFT, padx=5)
        tk.Label(onceki_frame, text=f"{onceki_bakiye:.2f}", font=('Arial', 11), 
                bg="white", width=10, anchor='e').pack(side=tk.LEFT)
        tk.Label(onceki_frame, text="TL", font=('Arial', 11), 
                bg="white").pack(side=tk.LEFT, padx=2)
        
        # Son Bakiye
        son_frame = tk.Frame(toplam_frame, bg="white")
        son_frame.pack(fill=tk.X, pady=3)
        tk.Label(son_frame, text="Son Bakiye:", font=('Arial', 12, 'bold'), 
                bg="white", width=18, anchor='e').pack(side=tk.LEFT, padx=5)
        tk.Label(son_frame, text=f"{son_bakiye:.2f}", font=('Arial', 12, 'bold'), 
                bg="white", fg="#c62828", width=10, anchor='e').pack(side=tk.LEFT)
        tk.Label(son_frame, text="TL", font=('Arial', 12, 'bold'), 
                bg="white", fg="#c62828").pack(side=tk.LEFT, padx=2)
        
        # Kapat butonu
        btn_frame = tk.Frame(dialog, bg="white")
        btn_frame.pack(fill=tk.X, padx=20, pady=10)
        
        btn_kapat = tk.Button(btn_frame, text="Kapat", font=('Arial', 11, 'bold'),
                             bg="#2196F3", fg="white", width=15, height=2, command=dialog.destroy)
        btn_kapat.pack()
    
    def fisler_ekrani(self):
        """Fişler ekranı - Gelişmiş filtreleme ile"""
        self.icerik_temizle()
        
        # Üst panel - Başlık
        baslik_panel = tk.Frame(self.icerik_cerceve, bg="white")
        baslik_panel.pack(side=tk.TOP, fill=tk.X, padx=10, pady=5)
        
        tk.Label(baslik_panel, text="📋 Fişler - Gelişmiş Filtreleme", 
                font=('Arial', 14, 'bold'), bg="white").pack(side=tk.LEFT, padx=10)
        
        # Filtre paneli - 2 satır
        filtre_panel = tk.Frame(self.icerik_cerceve, bg="#f5f5f5", relief=tk.RIDGE, bd=2)
        filtre_panel.pack(side=tk.TOP, fill=tk.X, padx=10, pady=5)
        
        # 1. Satır - Tarih ve Müşteri
        satir1 = tk.Frame(filtre_panel, bg="#f5f5f5")
        satir1.pack(side=tk.TOP, fill=tk.X, padx=10, pady=5)
        
        # Tarih Başlangıç
        tk.Label(satir1, text="Başlangıç:", font=('Arial', 9, 'bold'), 
                bg="#f5f5f5").pack(side=tk.LEFT, padx=5)
        baslangic_entry = tk.Entry(satir1, font=('Arial', 9), width=12)
        baslangic_entry.pack(side=tk.LEFT, padx=2)
        
        # Tarih Bitiş
        tk.Label(satir1, text="Bitiş:", font=('Arial', 9, 'bold'), 
                bg="#f5f5f5").pack(side=tk.LEFT, padx=5)
        bitis_entry = tk.Entry(satir1, font=('Arial', 9), width=12)
        bitis_entry.pack(side=tk.LEFT, padx=2)
        
        # Hızlı tarih butonları
        btn_bugun = tk.Button(satir1, text="Bugün", font=('Arial', 8),
                             bg="#4CAF50", fg="white", width=6,
                             command=lambda: [baslangic_entry.delete(0, tk.END),
                                            baslangic_entry.insert(0, datetime.now().strftime("%d.%m.%Y")),
                                            bitis_entry.delete(0, tk.END),
                                            bitis_entry.insert(0, datetime.now().strftime("%d.%m.%Y"))])
        btn_bugun.pack(side=tk.LEFT, padx=2)
        
        btn_bu_ay = tk.Button(satir1, text="Bu Ay", font=('Arial', 8),
                             bg="#2196F3", fg="white", width=6,
                             command=lambda: [baslangic_entry.delete(0, tk.END),
                                            baslangic_entry.insert(0, datetime.now().strftime("01.%m.%Y")),
                                            bitis_entry.delete(0, tk.END),
                                            bitis_entry.insert(0, datetime.now().strftime("%d.%m.%Y"))])
        btn_bu_ay.pack(side=tk.LEFT, padx=2)
        
        # Müşteri seçimi
        tk.Label(satir1, text="Müşteri:", font=('Arial', 9, 'bold'), 
                bg="#f5f5f5").pack(side=tk.LEFT, padx=(20, 5))
        
        self.secili_musteri_filtre = None
        musteri_filtre_label = tk.Label(satir1, text="Tüm Müşteriler", 
                                        font=('Arial', 9), bg="white", 
                                        relief=tk.RIDGE, padx=5, pady=2)
        musteri_filtre_label.pack(side=tk.LEFT, padx=2)
        
        def musteri_filtre_sec():
            dialog = tk.Toplevel(self.root)
            dialog.title("Müşteri Seç")
            dialog.geometry("500x400")
            dialog.transient(self.root)
            dialog.grab_set()
            
            arama_frame = tk.Frame(dialog)
            arama_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=10)
            
            tk.Label(arama_frame, text="Ara:", font=('Arial', 10)).pack(side=tk.LEFT, padx=5)
            arama_entry = tk.Entry(arama_frame, font=('Arial', 10), width=30)
            arama_entry.pack(side=tk.LEFT, padx=5)
            
            list_frame = tk.Frame(dialog)
            list_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=5)
            
            scrollbar = ttk.Scrollbar(list_frame)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            musteri_listbox = tk.Listbox(list_frame, font=('Arial', 10), 
                                         yscrollcommand=scrollbar.set)
            musteri_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.config(command=musteri_listbox.yview)
            
            def listele(filtre=""):
                musteri_listbox.delete(0, tk.END)
                for m in self.musteriler:
                    ad_soyad = f"{m.get('ad', '')} {m.get('soyad', '')} - {m.get('dukkan', '')} ({m.get('kod', '')})"
                    if filtre.lower() in ad_soyad.lower():
                        musteri_listbox.insert(tk.END, ad_soyad)
            
            listele()
            arama_entry.bind('<KeyRelease>', lambda e: listele(arama_entry.get()))
            
            def sec():
                secim = musteri_listbox.curselection()
                if not secim:
                    messagebox.showwarning("Uyarı", "Lütfen bir müşteri seçin!")
                    return
                
                secili_text = musteri_listbox.get(secim[0])
                kod = secili_text.split('(')[-1].split(')')[0]
                
                for m in self.musteriler:
                    if m.get('kod') == kod:
                        self.secili_musteri_filtre = m
                        ad_soyad = f"{m.get('ad', '')} {m.get('soyad', '')}"
                        musteri_filtre_label.config(text=ad_soyad, bg="#c8e6c9")
                        break
                
                dialog.destroy()
            
            btn_sec = tk.Button(dialog, text="Seç", font=('Arial', 10, 'bold'),
                               bg="#4CAF50", fg="white", width=12, command=sec)
            btn_sec.pack(side=tk.BOTTOM, pady=10)
            
            musteri_listbox.bind('<Double-1>', lambda e: sec())
        
        btn_musteri_sec = tk.Button(satir1, text="👤 Seç", font=('Arial', 8),
                                    bg="#9c27b0", fg="white", width=6,
                                    command=musteri_filtre_sec)
        btn_musteri_sec.pack(side=tk.LEFT, padx=2)
        
        btn_musteri_temizle = tk.Button(satir1, text="✕", font=('Arial', 8),
                                        bg="#f44336", fg="white", width=3,
                                        command=lambda: [setattr(self, 'secili_musteri_filtre', None),
                                                       musteri_filtre_label.config(text="Tüm Müşteriler", bg="white")])
        btn_musteri_temizle.pack(side=tk.LEFT, padx=2)
        
        # 2. Satır - Fiş No, Tip ve Arama
        satir2 = tk.Frame(filtre_panel, bg="#f5f5f5")
        satir2.pack(side=tk.TOP, fill=tk.X, padx=10, pady=5)
        
        # Fiş No
        tk.Label(satir2, text="Fiş No:", font=('Arial', 9, 'bold'), 
                bg="#f5f5f5").pack(side=tk.LEFT, padx=5)
        fis_no_entry = tk.Entry(satir2, font=('Arial', 9), width=15)
        fis_no_entry.pack(side=tk.LEFT, padx=2)
        
        # Tip filtreleri
        tk.Label(satir2, text="Tip:", font=('Arial', 9, 'bold'), 
                bg="#f5f5f5").pack(side=tk.LEFT, padx=(20, 5))
        
        tip_var = tk.StringVar(value="tumu")
        tk.Radiobutton(satir2, text="Tümü", variable=tip_var, value="tumu",
                      font=('Arial', 8), bg="#f5f5f5").pack(side=tk.LEFT, padx=2)
        tk.Radiobutton(satir2, text="Satış", variable=tip_var, value="satis",
                      font=('Arial', 8), bg="#f5f5f5").pack(side=tk.LEFT, padx=2)
        tk.Radiobutton(satir2, text="İade", variable=tip_var, value="iade",
                      font=('Arial', 8), bg="#f5f5f5").pack(side=tk.LEFT, padx=2)
        tk.Radiobutton(satir2, text="Tahsilat", variable=tip_var, value="tahsilat",
                      font=('Arial', 8), bg="#f5f5f5").pack(side=tk.LEFT, padx=2)
        
        # Arama ve Temizle butonları
        btn_ara = tk.Button(satir2, text="🔍 Ara", font=('Arial', 9, 'bold'),
                           bg="#ff9800", fg="white", width=10, height=1,
                           command=lambda: fis_listele())
        btn_ara.pack(side=tk.LEFT, padx=(20, 5))
        
        btn_temizle = tk.Button(satir2, text="🔄 Temizle", font=('Arial', 9),
                               bg="#607d8b", fg="white", width=10, height=1,
                               command=lambda: [baslangic_entry.delete(0, tk.END),
                                              bitis_entry.delete(0, tk.END),
                                              fis_no_entry.delete(0, tk.END),
                                              tip_var.set("tumu"),
                                              setattr(self, 'secili_musteri_filtre', None),
                                              musteri_filtre_label.config(text="Tüm Müşteriler", bg="white"),
                                              fis_listele()])
        btn_temizle.pack(side=tk.LEFT, padx=2)
        
        # Sağ taraf - İşlem butonları
        btn_sil = tk.Button(satir2, text="🗑️ Sil", font=('Arial', 9),
                           bg="#f44336", fg="white", width=8, height=1,
                           command=lambda: fis_sil())
        btn_sil.pack(side=tk.RIGHT, padx=5)
        
        # Liste frame - Treeview ile
        liste_frame = tk.Frame(self.icerik_cerceve, bg="white")
        liste_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Treeview oluştur
        kolonlar = ('Müşteri', 'Tarih', 'Fiş No', 'Toplam')
        fis_tree = ttk.Treeview(liste_frame, columns=kolonlar, show='tree headings', height=15, selectmode='extended')
        
        # Kolonları ayarla
        fis_tree.column('#0', width=50, anchor='center', stretch=False)  # Checkbox için
        fis_tree.column('Müşteri', width=350, anchor='w', stretch=True)
        fis_tree.column('Tarih', width=150, anchor='center', stretch=False)
        fis_tree.column('Fiş No', width=150, anchor='center', stretch=False)
        fis_tree.column('Toplam', width=120, anchor='e', stretch=False)
        
        # Başlıkları ayarla
        fis_tree.heading('#0', text='☐', anchor='center')
        fis_tree.heading('Müşteri', text='Müşteri', anchor='w')
        fis_tree.heading('Tarih', text='Tarih', anchor='center')
        fis_tree.heading('Fiş No', text='Fiş No', anchor='center')
        fis_tree.heading('Toplam', text='Toplam', anchor='e')
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(liste_frame, orient="vertical", command=fis_tree.yview)
        fis_tree.configure(yscrollcommand=scrollbar.set)
        
        fis_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Çift tıklama ile detay göster
        fis_tree.bind('<Double-1>', lambda e: fis_detay_goster())
        
        # Fiş listesi için değişkenler
        fis_data_dict = {}  # item_id -> fis mapping
        
        # Alt panel - İstatistikler ve Toplu İşlemler
        alt_panel = tk.Frame(self.icerik_cerceve, bg="white")
        alt_panel.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=10)
        
        # Sol taraf - İstatistikler
        toplam_label = tk.Label(alt_panel, text="Toplam Fiş Sayısı: 0",
                               font=('Arial', 12, 'bold'), bg="white")
        toplam_label.pack(side=tk.LEFT, padx=20)
        
        satis_label = tk.Label(alt_panel, text="Toplam: 0.00 TL",
                              font=('Arial', 12, 'bold'), bg="white", fg="#2e7d32")
        satis_label.pack(side=tk.LEFT, padx=20)
        
        # Sağ taraf - Toplu işlem butonları
        toplu_frame = tk.Frame(alt_panel, bg="white")
        toplu_frame.pack(side=tk.RIGHT, padx=20)
        
        def tumu_sec():
            for item in fis_tree.get_children():
                fis_tree.selection_add(item)
        
        def secimi_kaldir():
            fis_tree.selection_remove(*fis_tree.selection())
        
        btn_tumu_sec = tk.Button(toplu_frame, text="☑️ Tümünü Seç", font=('Arial', 9),
                                bg="#2196F3", fg="white", width=12,
                                command=tumu_sec)
        btn_tumu_sec.pack(side=tk.LEFT, padx=5)
        
        btn_secimi_kaldir = tk.Button(toplu_frame, text="☐ Seçimi Kaldır", font=('Arial', 9),
                                      bg="#607d8b", fg="white", width=12,
                                      command=secimi_kaldir)
        btn_secimi_kaldir.pack(side=tk.LEFT, padx=5)
        
        btn_yazdir = tk.Button(toplu_frame, text="🖨️ Seçilenleri Yazdır", font=('Arial', 10, 'bold'),
                              bg="#4CAF50", fg="white", width=18, height=2,
                              command=lambda: toplu_yazdir())
        btn_yazdir.pack(side=tk.LEFT, padx=5)
        
        def fis_listele():
            """Fişleri filtrele ve listele - Treeview ile"""
            # Eski listeyi temizle
            for item in fis_tree.get_children():
                fis_tree.delete(item)
            
            fis_data_dict.clear()
            
            # Filtreleri al
            baslangic = baslangic_entry.get().strip()
            bitis = bitis_entry.get().strip()
            fis_no_filtre = fis_no_entry.get().strip().upper()
            tip_filtre = tip_var.get()
            
            # Filtreleme
            filtrelenmis = self.fisler
            
            # Tarih aralığı filtresi
            if baslangic and bitis:
                try:
                    bas_tarih = datetime.strptime(baslangic, "%d.%m.%Y")
                    bit_tarih = datetime.strptime(bitis, "%d.%m.%Y")
                    filtrelenmis = [f for f in filtrelenmis 
                                   if bas_tarih <= datetime.strptime(f['tarih'].split()[0], "%d.%m.%Y") <= bit_tarih]
                except:
                    pass
            elif baslangic:
                filtrelenmis = [f for f in filtrelenmis if f['tarih'].startswith(baslangic)]
            elif bitis:
                filtrelenmis = [f for f in filtrelenmis if f['tarih'].startswith(bitis)]
            
            # Müşteri filtresi
            if self.secili_musteri_filtre:
                musteri_kod = self.secili_musteri_filtre.get('kod')
                filtrelenmis = [f for f in filtrelenmis if f['musteri'].get('kod') == musteri_kod]
            
            # Fiş No filtresi
            if fis_no_filtre:
                filtrelenmis = [f for f in filtrelenmis if fis_no_filtre in f['fis_no'].upper()]
            
            # Tip filtresi
            if tip_filtre != "tumu":
                filtrelenmis = [f for f in filtrelenmis if f.get('tip', 'satis') == tip_filtre]
            
            # Treeview'e ekle
            for fis in filtrelenmis:
                musteri = fis['musteri']
                musteri_ad = f"{musteri.get('ad', '')} {musteri.get('soyad', '')} - {musteri.get('dukkan', '')}"
                
                # Tip etiketi
                tip_text = " (İADE)" if fis.get('tip') == 'iade' else " (TAH)" if fis.get('tip') == 'tahsilat' else ""
                fis_no_text = fis['fis_no'] + tip_text
                
                # Toplam
                if fis.get('tip') == 'tahsilat':
                    toplam_text = f"{fis.get('tutar', 0):.2f} TL"
                else:
                    toplam_text = f"{fis.get('toplam', 0):.2f} TL"
                
                # Treeview'e ekle
                item_id = fis_tree.insert('', 'end', text='☐', 
                                         values=(musteri_ad, fis['tarih'], fis_no_text, toplam_text))
                fis_data_dict[item_id] = fis
            
            # İstatistikleri güncelle
            toplam_satis = sum(f.get('toplam', f.get('tutar', 0)) for f in filtrelenmis)
            toplam_label.config(text=f"Toplam Fiş Sayısı: {len(filtrelenmis)}")
            satis_label.config(text=f"Toplam: {toplam_satis:.2f} TL")
        
        def fis_detay_goster():
            """Seçili fişin detayını göster"""
            secili = fis_tree.selection()
            if secili:
                item_id = secili[0]
                fis = fis_data_dict.get(item_id)
                if fis:
                    self.fis_onizleme_goster(fis)
        
        def toplu_yazdir():
            """Seçili fişleri toplu yazdır - Treeview ile"""
            # Seçili fişleri bul
            secili_items = fis_tree.selection()
            secili_fisler = [fis_data_dict[item_id] for item_id in secili_items if item_id in fis_data_dict]
            
            if not secili_fisler:
                messagebox.showwarning("Uyarı", "Lütfen yazdırmak için en az bir fiş seçin!")
                return
            
            # Toplu yazdırma penceresi
            yazdir_dialog = tk.Toplevel(self.root)
            yazdir_dialog.title(f"Toplu Yazdırma - {len(secili_fisler)} Fiş")
            yazdir_dialog.geometry("950x900")
            yazdir_dialog.transient(self.root)
            
            # Canvas ve scrollbar
            main_canvas = tk.Canvas(yazdir_dialog, bg="white")
            scrollbar = ttk.Scrollbar(yazdir_dialog, orient="vertical", command=main_canvas.yview)
            scrollable_frame = tk.Frame(main_canvas, bg="white")
            
            scrollable_frame.bind("<Configure>", lambda e: main_canvas.configure(scrollregion=main_canvas.bbox("all")))
            main_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            main_canvas.configure(yscrollcommand=scrollbar.set)
            
            main_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            # Her fiş için önizleme oluştur - Resimdeki gibi
            for idx, fis in enumerate(secili_fisler):
                # Fiş frame
                fis_frame = tk.Frame(scrollable_frame, bg="white", relief=tk.SOLID, bd=2, padx=15, pady=15)
                fis_frame.pack(fill=tk.X, padx=20, pady=15)
                
                musteri = fis['musteri']
                
                # Üst kısım - Dükkan adı ve Tarih
                ust_frame = tk.Frame(fis_frame, bg="white")
                ust_frame.pack(fill=tk.X, pady=(0, 5))
                
                dukkan_adi = musteri.get('dukkan', 'MÜŞTERİ').upper()
                tk.Label(ust_frame, text=dukkan_adi, font=('Arial', 14, 'bold'), 
                        bg="white").pack(side=tk.LEFT)
                
                # Tarih ve Fiş No - Sağda
                tarih_frame = tk.Frame(ust_frame, bg="white")
                tarih_frame.pack(side=tk.RIGHT)
                
                tk.Label(tarih_frame, text=fis['tarih'], font=('Arial', 10), 
                        bg="white").pack(anchor='e')
                tk.Label(tarih_frame, text=fis['fis_no'], font=('Arial', 10, 'bold'), 
                        bg="white", fg="#c62828").pack(anchor='e')
                
                # Adres
                adres = musteri.get('adres', '').upper() or "ADRES BİLGİSİ YOK"
                tk.Label(fis_frame, text=adres, font=('Arial', 9), 
                        bg="white").pack(anchor='w', pady=2)
                
                # Ayırıcı çizgi
                ttk.Separator(fis_frame, orient='horizontal').pack(fill=tk.X, pady=10)
                
                # Ürünler tablosu (sadece satış ve iade için)
                if fis.get('tip') != 'tahsilat':
                    # Tablo başlıkları
                    baslik_frame = tk.Frame(fis_frame, bg="white")
                    baslik_frame.pack(fill=tk.X, pady=(5, 2))
                    
                    tk.Label(baslik_frame, text="Stok Adı", font=('Arial', 9, 'bold'), 
                            bg="white", width=30, anchor='w').pack(side=tk.LEFT, padx=2)
                    tk.Label(baslik_frame, text="Miktar", font=('Arial', 9, 'bold'), 
                            bg="white", width=10, anchor='center').pack(side=tk.LEFT, padx=2)
                    tk.Label(baslik_frame, text="Birim", font=('Arial', 9, 'bold'), 
                            bg="white", width=10, anchor='center').pack(side=tk.LEFT, padx=2)
                    tk.Label(baslik_frame, text="Birim Fiyat", font=('Arial', 9, 'bold'), 
                            bg="white", width=12, anchor='e').pack(side=tk.LEFT, padx=2)
                    
                    # Ürün satırları
                    for u in fis['urunler']:
                        urun_frame = tk.Frame(fis_frame, bg="white", relief=tk.SOLID, bd=1)
                        urun_frame.pack(fill=tk.X, pady=1)
                        
                        tk.Label(urun_frame, text=u['ad'], font=('Arial', 9), 
                                bg="white", width=30, anchor='w').pack(side=tk.LEFT, padx=2)
                        tk.Label(urun_frame, text=f"{u['adet']:.0f}", font=('Arial', 9), 
                                bg="white", width=10, anchor='center').pack(side=tk.LEFT, padx=2)
                        tk.Label(urun_frame, text=u['birim'], font=('Arial', 9), 
                                bg="white", width=10, anchor='center').pack(side=tk.LEFT, padx=2)
                        tk.Label(urun_frame, text=f"{u['fiyat']:.2f} TL", font=('Arial', 9), 
                                bg="white", width=12, anchor='e').pack(side=tk.LEFT, padx=2)
                    
                    # Ayırıcı çizgi
                    ttk.Separator(fis_frame, orient='horizontal').pack(fill=tk.X, pady=10)
                    
                    # Toplam
                    toplam_frame = tk.Frame(fis_frame, bg="white")
                    toplam_frame.pack(fill=tk.X, pady=5)
                    
                    tk.Label(toplam_frame, text=f"Toplam: {fis['toplam']:.2f} TL",
                            font=('Arial', 11, 'bold'), bg="white", fg="#c62828").pack(side=tk.RIGHT)
                else:
                    # Tahsilat bilgisi
                    tahsilat_frame = tk.Frame(fis_frame, bg="white")
                    tahsilat_frame.pack(fill=tk.X, padx=10, pady=5)
                    
                    tk.Label(tahsilat_frame, text=f"Tahsilat: {fis.get('tutar', 0):.2f} TL",
                            font=('Arial', 11, 'bold'), bg="white", fg="#2e7d32").pack(side=tk.LEFT)
                    tk.Label(tahsilat_frame, text=f"Ödeme: {fis.get('odeme_tipi', 'Nakit')}",
                            font=('Arial', 10), bg="white").pack(side=tk.RIGHT)
                
                # Ayırıcı çizgi (son fiş hariç)
                if idx < len(secili_fisler) - 1:
                    ttk.Separator(scrollable_frame, orient='horizontal').pack(fill=tk.X, padx=10, pady=10)
            
            # Alt butonlar
            btn_frame = tk.Frame(yazdir_dialog, bg="white")
            btn_frame.pack(fill=tk.X, padx=10, pady=10)
            
            tk.Label(btn_frame, text=f"Toplam {len(secili_fisler)} fiş seçildi",
                    font=('Arial', 11, 'bold'), bg="white").pack(side=tk.LEFT, padx=10)
            
            btn_kapat = tk.Button(btn_frame, text="Kapat", font=('Arial', 10, 'bold'),
                                 bg="#f44336", fg="white", width=12, command=yazdir_dialog.destroy)
            btn_kapat.pack(side=tk.RIGHT, padx=5)
            
            btn_yazdir_gercek = tk.Button(btn_frame, text="🖨️ Yazdır", font=('Arial', 10, 'bold'),
                                         bg="#4CAF50", fg="white", width=12,
                                         command=lambda: messagebox.showinfo("Yazdırma", 
                                             f"{len(secili_fisler)} fiş yazdırılıyor...\n(Yazıcı bağlantısı gerekli)"))
            btn_yazdir_gercek.pack(side=tk.RIGHT, padx=5)
        
        def fis_sil():
            """Seçili fişleri sil - Treeview ile"""
            # Seçili fişleri bul
            secili_items = fis_tree.selection()
            silinecek_fisler = [fis_data_dict[item_id] for item_id in secili_items if item_id in fis_data_dict]
            
            if not silinecek_fisler:
                messagebox.showwarning("Uyarı", "Lütfen silmek için en az bir fiş seçin!")
                return
            
            # Onay
            onay = messagebox.askyesno("Onay", 
                f"{len(silinecek_fisler)} fiş silinecek!\n\n"
                "Bu fişleri silmek istediğinize emin misiniz?\n"
                "Not: Stoklar ve müşteri borçları geri alınacaktır.")
            
            if not onay:
                return
            
            # Fişleri sil
            for silinecek_fis in silinecek_fisler:
                # Stokları geri al (sadece satış ve iade için)
                if silinecek_fis.get('tip') != 'tahsilat' and 'urunler' in silinecek_fis:
                    for urun_fis in silinecek_fis['urunler']:
                        for u in self.urunler:
                            if u.get('kod') == urun_fis['kod']:
                                if silinecek_fis.get('tip') == 'iade':
                                    u['stok'] = float(u.get('stok', 0)) - urun_fis['adet']
                                else:
                                    u['stok'] = float(u.get('stok', 0)) + urun_fis['adet']
                                break
                
                # Müşteri borç/alacak düzelt
                musteri_kod = silinecek_fis['musteri'].get('kod')
                for m in self.musteriler:
                    if m.get('kod') == musteri_kod:
                        if silinecek_fis.get('tip') == 'tahsilat':
                            m['borc'] = float(m.get('borc', 0)) + silinecek_fis.get('tutar', 0)
                        elif silinecek_fis.get('tip') == 'iade':
                            m['alacak'] = float(m.get('alacak', 0)) - silinecek_fis.get('toplam', 0)
                        else:
                            m['borc'] = float(m.get('borc', 0)) - silinecek_fis.get('toplam', 0)
                        break
                
                # Fişi listeden sil
                self.fisler.remove(silinecek_fis)
            
            # Kaydet
            self.fis_kaydet()
            self.urun_kaydet()
            self.musteri_kaydet()
            
            # Listeyi güncelle
            fis_listele()
            messagebox.showinfo("Başarılı", f"{len(silinecek_fisler)} fiş silindi!")
        
        # İlk yükleme
        fis_listele()
    
    def iade_ekrani(self):
        """İade sayfası ekranı"""
        self.icerik_temizle()
        self.secili_musteri_iade = None
        self.iade_urunler = []
        
        # Üst panel - Müşteri seçimi
        ust_panel = tk.Frame(self.icerik_cerceve, bg="white")
        ust_panel.pack(side=tk.TOP, fill=tk.X, padx=10, pady=10)
        
        tk.Label(ust_panel, text="Müşteri:", font=('Arial', 11, 'bold'), bg="white").pack(side=tk.LEFT, padx=5)
        
        self.musteri_label_iade = tk.Label(ust_panel, text="Müşteri seçilmedi", 
                                          font=('Arial', 11), bg="#ffebee", 
                                          fg="#c62828", padx=10, pady=5, relief=tk.RIDGE)
        self.musteri_label_iade.pack(side=tk.LEFT, padx=5)
        
        btn_musteri_sec = tk.Button(ust_panel, text="👤 Müşteri Seç", font=('Arial', 10),
                                    bg="#2196F3", fg="white", width=15, height=2,
                                    command=self.iade_musteri_sec)
        btn_musteri_sec.pack(side=tk.LEFT, padx=10)
        
        btn_urun_ekle = tk.Button(ust_panel, text="+ İade Ürün Ekle", font=('Arial', 10, 'bold'),
                                 bg="#ff9800", fg="white", width=15, height=2,
                                 command=self.iade_urun_ekle_dialog)
        btn_urun_ekle.pack(side=tk.LEFT, padx=5)
        
        btn_iade_kaydet = tk.Button(ust_panel, text="💾 İade Kaydet", font=('Arial', 10, 'bold'),
                                    bg="#4CAF50", fg="white", width=15, height=2,
                                    command=self.iade_kaydet)
        btn_iade_kaydet.pack(side=tk.RIGHT, padx=5)
        
        # Orta panel - Ürün listesi
        orta_panel = tk.Frame(self.icerik_cerceve, bg="white")
        orta_panel.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        scrollbar = ttk.Scrollbar(orta_panel)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        kolonlar = ('Ürün Adı', 'Miktar', 'Birim', 'Birim Fiyat', 'Tutar')
        self.iade_tree = ttk.Treeview(orta_panel, columns=kolonlar, show='headings',
                                     yscrollcommand=scrollbar.set, height=12)
        
        self.iade_tree.heading('Ürün Adı', text='Ürün Adı', anchor='w')
        self.iade_tree.heading('Miktar', text='Miktar', anchor='center')
        self.iade_tree.heading('Birim', text='Birim', anchor='center')
        self.iade_tree.heading('Birim Fiyat', text='Birim Fiyat', anchor='e')
        self.iade_tree.heading('Tutar', text='Tutar', anchor='e')
        
        self.iade_tree.column('Ürün Adı', width=280, anchor='w', stretch=False)
        self.iade_tree.column('Miktar', width=80, anchor='center', stretch=False)
        self.iade_tree.column('Birim', width=80, anchor='center', stretch=False)
        self.iade_tree.column('Birim Fiyat', width=120, anchor='e', stretch=False)
        self.iade_tree.column('Tutar', width=120, anchor='e', stretch=False)
        
        scrollbar.config(command=self.iade_tree.yview)
        self.iade_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Çift tıklama ile silme
        self.iade_tree.bind('<Double-1>', self.iade_urun_sil)
        
        # Alt panel - Toplam
        alt_panel = tk.Frame(self.icerik_cerceve, bg="white", height=80)
        alt_panel.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=10)
        alt_panel.pack_propagate(False)
        
        toplam_frame = tk.Frame(alt_panel, bg="white")
        toplam_frame.pack(side=tk.RIGHT, padx=20)
        
        self.iade_toplam_label = tk.Label(toplam_frame, text="İade Toplamı: 0.00 TL",
                                         font=('Arial', 14, 'bold'), bg="white", fg="#ff9800")
        self.iade_toplam_label.pack(anchor=tk.E, pady=2)
    
    def iade_musteri_sec(self):
        """İade için müşteri seç"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Müşteri Seç")
        dialog.geometry("600x500")
        dialog.transient(self.root)
        dialog.grab_set()
        
        arama_frame = tk.Frame(dialog)
        arama_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=10)
        
        tk.Label(arama_frame, text="Ara:", font=('Arial', 10)).pack(side=tk.LEFT, padx=5)
        arama_entry = tk.Entry(arama_frame, font=('Arial', 11), width=40)
        arama_entry.pack(side=tk.LEFT, padx=5)
        
        list_frame = tk.Frame(dialog)
        list_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        musteri_listbox = tk.Listbox(list_frame, font=('Arial', 11), 
                                     yscrollcommand=scrollbar.set)
        musteri_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=musteri_listbox.yview)
        
        def listele(filtre=""):
            musteri_listbox.delete(0, tk.END)
            for m in self.musteriler:
                ad_soyad = f"{m.get('ad', '')} {m.get('soyad', '')} - {m.get('dukkan', '')} ({m.get('kod', '')})"
                if filtre.lower() in ad_soyad.lower():
                    musteri_listbox.insert(tk.END, ad_soyad)
        
        listele()
        arama_entry.bind('<KeyRelease>', lambda e: listele(arama_entry.get()))
        
        def sec():
            secim = musteri_listbox.curselection()
            if not secim:
                messagebox.showwarning("Uyarı", "Lütfen bir müşteri seçin!")
                return
            
            secili_text = musteri_listbox.get(secim[0])
            kod = secili_text.split('(')[-1].split(')')[0]
            
            for m in self.musteriler:
                if m.get('kod') == kod:
                    self.secili_musteri_iade = m
                    ad_soyad = f"{m.get('ad', '')} {m.get('soyad', '')} - {m.get('dukkan', '')}"
                    self.musteri_label_iade.config(text=ad_soyad, bg="#c8e6c9", fg="#2e7d32")
                    break
            
            dialog.destroy()
        
        btn_sec = tk.Button(dialog, text="Seç", font=('Arial', 11, 'bold'),
                           bg="#4CAF50", fg="white", width=15, command=sec)
        btn_sec.pack(side=tk.BOTTOM, pady=10)
        
        musteri_listbox.bind('<Double-1>', lambda e: sec())
    
    def iade_urun_ekle_dialog(self):
        """İade ürün ekleme - Checkbox ile çoklu seçim"""
        if not self.secili_musteri_iade:
            messagebox.showwarning("Uyarı", "Önce müşteri seçmelisiniz!")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("İade Ürün Ekle")
        dialog.geometry("750x600")
        dialog.transient(self.root)
        dialog.grab_set()
        
        arama_frame = tk.Frame(dialog)
        arama_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=10)
        
        tk.Label(arama_frame, text="Ara:", font=('Arial', 10)).pack(side=tk.LEFT, padx=5)
        arama_entry = tk.Entry(arama_frame, font=('Arial', 11), width=40)
        arama_entry.pack(side=tk.LEFT, padx=5)
        
        main_frame = tk.Frame(dialog)
        main_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        canvas = tk.Canvas(main_frame, bg="white")
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="white")
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        urun_vars = {}
        adet_entries = {}
        
        def listele(filtre=""):
            for widget in scrollable_frame.winfo_children():
                widget.destroy()
            
            urun_vars.clear()
            adet_entries.clear()
            
            for u in self.urunler:
                urun_text = f"{u.get('ad', '')} {u.get('kod', '')}".lower()
                if filtre.lower() in urun_text:
                    urun_frame = tk.Frame(scrollable_frame, bg="white", relief=tk.RIDGE, bd=1)
                    urun_frame.pack(fill=tk.X, padx=5, pady=2)
                    
                    var = tk.BooleanVar()
                    urun_vars[u.get('kod')] = var
                    tk.Checkbutton(urun_frame, variable=var, bg="white").pack(side=tk.LEFT, padx=5)
                    
                    tk.Label(urun_frame, text=u.get('ad', ''), bg="white", 
                            font=('Arial', 9), width=30, anchor='w').pack(side=tk.LEFT, padx=2)
                    
                    tk.Label(urun_frame, text=f"{u.get('satis_fiyat', 0):.2f} ₺", bg="white",
                            font=('Arial', 9), width=10).pack(side=tk.LEFT, padx=2)
                    
                    adet_frame = tk.Frame(urun_frame, bg="white")
                    adet_frame.pack(side=tk.LEFT, padx=5)
                    
                    tk.Button(adet_frame, text="-", font=('Arial', 10, 'bold'),
                             width=2, bg="#f44336", fg="white",
                             command=lambda kod=u.get('kod'): adet_azalt(kod)).pack(side=tk.LEFT, padx=2)
                    
                    adet_entry = tk.Entry(adet_frame, font=('Arial', 10), width=5, justify='center')
                    adet_entry.insert(0, "1")
                    adet_entry.pack(side=tk.LEFT, padx=2)
                    adet_entries[u.get('kod')] = adet_entry
                    
                    tk.Button(adet_frame, text="+", font=('Arial', 10, 'bold'),
                             width=2, bg="#4CAF50", fg="white",
                             command=lambda kod=u.get('kod'): adet_artir(kod)).pack(side=tk.LEFT, padx=2)
        
        def adet_artir(kod):
            entry = adet_entries.get(kod)
            if entry:
                try:
                    adet = int(entry.get())
                    entry.delete(0, tk.END)
                    entry.insert(0, str(adet + 1))
                except:
                    entry.delete(0, tk.END)
                    entry.insert(0, "1")
        
        def adet_azalt(kod):
            entry = adet_entries.get(kod)
            if entry:
                try:
                    adet = int(entry.get())
                    if adet > 1:
                        entry.delete(0, tk.END)
                        entry.insert(0, str(adet - 1))
                except:
                    entry.delete(0, tk.END)
                    entry.insert(0, "1")
        
        listele()
        arama_entry.bind('<KeyRelease>', lambda e: listele(arama_entry.get()))
        
        def ekle_secililer():
            eklenen = 0
            for u in self.urunler:
                kod = u.get('kod')
                if kod in urun_vars and urun_vars[kod].get():
                    try:
                        adet = float(adet_entries[kod].get())
                        if adet <= 0:
                            continue
                        
                        self.iade_urunler.append({'urun': u, 'adet': adet})
                        eklenen += 1
                    except:
                        continue
            
            if eklenen > 0:
                self.iade_urun_listele()
                self.iade_toplam_guncelle()
                dialog.destroy()
                messagebox.showinfo("Başarılı", f"{eklenen} ürün eklendi!")
            else:
                messagebox.showwarning("Uyarı", "Lütfen en az bir ürün seçin!")
        
        btn_frame = tk.Frame(dialog)
        btn_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=10)
        
        btn_ekle = tk.Button(btn_frame, text="Seçilenleri Ekle", font=('Arial', 11, 'bold'),
                            bg="#4CAF50", fg="white", width=20, height=2, command=ekle_secililer)
        btn_ekle.pack(side=tk.RIGHT, padx=5)
    
    def iade_urun_listele(self):
        for item in self.iade_tree.get_children():
            self.iade_tree.delete(item)
        
        for i, iu in enumerate(self.iade_urunler):
            urun = iu['urun']
            adet = iu['adet']
            fiyat = float(urun.get('satis_fiyat', 0))
            tutar = adet * fiyat
            
            self.iade_tree.insert('', tk.END, iid=str(i), values=(
                urun.get('ad', ''),
                f"{adet:.0f}",
                urun.get('birim', 'Adet'),
                f"{fiyat:.2f} TL",
                f"{tutar:.2f} TL"
            ))
    
    def iade_urun_sil(self, event):
        secili = self.iade_tree.selection()
        if not secili:
            return
        
        onay = messagebox.askyesno("Onay", "Bu ürünü listeden çıkarmak istiyor musunuz?")
        if onay:
            index = int(secili[0])
            self.iade_urunler.pop(index)
            self.iade_urun_listele()
            self.iade_toplam_guncelle()
    
    def iade_toplam_guncelle(self):
        toplam = sum(iu['adet'] * float(iu['urun'].get('satis_fiyat', 0)) for iu in self.iade_urunler)
        self.iade_toplam_label.config(text=f"İade Toplamı: {toplam:.2f} TL")
    
    def iade_kaydet(self):
        if not self.secili_musteri_iade:
            messagebox.showwarning("Uyarı", "Lütfen müşteri seçin!")
            return
        
        if not self.iade_urunler:
            messagebox.showwarning("Uyarı", "Lütfen en az bir ürün ekleyin!")
            return
        
        iade_no = f"IADE{len([f for f in self.fisler if f.get('tip') == 'iade']) + 1:05d}"
        tarih = datetime.now().strftime("%d.%m.%Y %H:%M")
        
        toplam = sum(iu['adet'] * float(iu['urun'].get('satis_fiyat', 0)) for iu in self.iade_urunler)
        
        yeni_iade = {
            'tip': 'iade',
            'fis_no': iade_no,
            'tarih': tarih,
            'musteri': self.secili_musteri_iade,
            'urunler': [
                {
                    'ad': iu['urun'].get('ad', ''),
                    'kod': iu['urun'].get('kod', ''),
                    'adet': iu['adet'],
                    'birim': iu['urun'].get('birim', 'Adet'),
                    'fiyat': float(iu['urun'].get('satis_fiyat', 0)),
                    'tutar': iu['adet'] * float(iu['urun'].get('satis_fiyat', 0))
                }
                for iu in self.iade_urunler
            ],
            'toplam': toplam
        }
        
        for iu in self.iade_urunler:
            for u in self.urunler:
                if u.get('kod') == iu['urun'].get('kod'):
                    u['stok'] = float(u.get('stok', 0)) + iu['adet']
                    break
        
        for m in self.musteriler:
            if m.get('kod') == self.secili_musteri_iade.get('kod'):
                # İade yapınca borçtan düş (200₺ borç - 200₺ iade = 0₺ borç)
                m['borc'] = float(m.get('borc', 0)) - toplam
                break
        
        self.fisler.append(yeni_iade)
        self.fis_kaydet()
        self.urun_kaydet()
        self.musteri_kaydet()
        
        messagebox.showinfo("Başarılı", f"İade kaydedildi!\nİade No: {iade_no}\nToplam: {toplam:.2f} TL")
        
        self.secili_musteri_iade = None
        self.iade_urunler = []
        self.iade_ekrani()
    
    def tahsilat_ekrani(self):
        """Kasa Tahsilat ekranı"""
        self.icerik_temizle()
        self.secili_musteri_tahsilat = None
        
        # Üst panel - Müşteri seçimi
        ust_panel = tk.Frame(self.icerik_cerceve, bg="white")
        ust_panel.pack(side=tk.TOP, fill=tk.X, padx=10, pady=10)
        
        tk.Label(ust_panel, text="Müşteri:", font=('Arial', 11, 'bold'), bg="white").pack(side=tk.LEFT, padx=5)
        
        self.musteri_label_tahsilat = tk.Label(ust_panel, text="Müşteri seçilmedi", 
                                               font=('Arial', 11), bg="#ffebee", 
                                               fg="#c62828", padx=10, pady=5, relief=tk.RIDGE)
        self.musteri_label_tahsilat.pack(side=tk.LEFT, padx=5)
        
        btn_musteri_sec = tk.Button(ust_panel, text="👤 Müşteri Seç", font=('Arial', 10),
                                    bg="#2196F3", fg="white", width=15, height=2,
                                    command=self.tahsilat_musteri_sec)
        btn_musteri_sec.pack(side=tk.LEFT, padx=10)
        
        # Orta panel - Müşteri bilgileri ve ödeme
        orta_panel = tk.Frame(self.icerik_cerceve, bg="white")
        orta_panel.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Sol taraf - Müşteri bilgileri
        sol_frame = tk.Frame(orta_panel, bg="white", relief=tk.RIDGE, bd=2)
        sol_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        tk.Label(sol_frame, text="Müşteri Bilgileri", font=('Arial', 14, 'bold'), 
                bg="white").pack(pady=10)
        
        self.musteri_bilgi_frame = tk.Frame(sol_frame, bg="white")
        self.musteri_bilgi_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Sağ taraf - Ödeme formu
        sag_frame = tk.Frame(orta_panel, bg="white", relief=tk.RIDGE, bd=2)
        sag_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
        
        tk.Label(sag_frame, text="Tahsilat İşlemi", font=('Arial', 14, 'bold'), 
                bg="white").pack(pady=10)
        
        form_frame = tk.Frame(sag_frame, bg="white")
        form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Ödeme tipi
        tk.Label(form_frame, text="Ödeme Tipi:", font=('Arial', 11, 'bold'), 
                bg="white").grid(row=0, column=0, sticky='w', pady=10)
        
        self.odeme_tipi = tk.StringVar(value="Nakit")
        odeme_frame = tk.Frame(form_frame, bg="white")
        odeme_frame.grid(row=0, column=1, sticky='w', pady=10)
        
        tk.Radiobutton(odeme_frame, text="💵 Nakit", variable=self.odeme_tipi, 
                      value="Nakit", font=('Arial', 10), bg="white").pack(side=tk.LEFT, padx=5)
        tk.Radiobutton(odeme_frame, text="💳 Kredi Kartı", variable=self.odeme_tipi, 
                      value="Kredi Kartı", font=('Arial', 10), bg="white").pack(side=tk.LEFT, padx=5)
        tk.Radiobutton(odeme_frame, text="🏦 Banka", variable=self.odeme_tipi, 
                      value="Banka", font=('Arial', 10), bg="white").pack(side=tk.LEFT, padx=5)
        
        # Tutar
        tk.Label(form_frame, text="Tahsilat Tutarı:", font=('Arial', 11, 'bold'), 
                bg="white").grid(row=1, column=0, sticky='w', pady=10)
        
        self.tahsilat_tutar_entry = tk.Entry(form_frame, font=('Arial', 12), width=20)
        self.tahsilat_tutar_entry.grid(row=1, column=1, sticky='w', pady=10)
        
        # Açıklama
        tk.Label(form_frame, text="Açıklama:", font=('Arial', 11, 'bold'), 
                bg="white").grid(row=2, column=0, sticky='nw', pady=10)
        
        self.tahsilat_aciklama = tk.Text(form_frame, font=('Arial', 10), width=30, height=4)
        self.tahsilat_aciklama.grid(row=2, column=1, sticky='w', pady=10)
        
        # Kaydet butonu
        btn_kaydet = tk.Button(form_frame, text="💾 Tahsilat Kaydet", font=('Arial', 12, 'bold'),
                              bg="#4CAF50", fg="white", width=20, height=2,
                              command=self.tahsilat_kaydet)
        btn_kaydet.grid(row=3, column=0, columnspan=2, pady=20)
    
    def tahsilat_musteri_sec(self):
        """Tahsilat için müşteri seç"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Müşteri Seç")
        dialog.geometry("600x500")
        dialog.transient(self.root)
        dialog.grab_set()
        
        arama_frame = tk.Frame(dialog)
        arama_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=10)
        
        tk.Label(arama_frame, text="Ara:", font=('Arial', 10)).pack(side=tk.LEFT, padx=5)
        arama_entry = tk.Entry(arama_frame, font=('Arial', 11), width=40)
        arama_entry.pack(side=tk.LEFT, padx=5)
        
        list_frame = tk.Frame(dialog)
        list_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        musteri_listbox = tk.Listbox(list_frame, font=('Arial', 11), 
                                     yscrollcommand=scrollbar.set)
        musteri_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=musteri_listbox.yview)
        
        def listele(filtre=""):
            musteri_listbox.delete(0, tk.END)
            for m in self.musteriler:
                ad_soyad = f"{m.get('ad', '')} {m.get('soyad', '')} - {m.get('dukkan', '')} ({m.get('kod', '')})"
                if filtre.lower() in ad_soyad.lower():
                    musteri_listbox.insert(tk.END, ad_soyad)
        
        listele()
        arama_entry.bind('<KeyRelease>', lambda e: listele(arama_entry.get()))
        
        def sec():
            secim = musteri_listbox.curselection()
            if not secim:
                messagebox.showwarning("Uyarı", "Lütfen bir müşteri seçin!")
                return
            
            secili_text = musteri_listbox.get(secim[0])
            kod = secili_text.split('(')[-1].split(')')[0]
            
            for m in self.musteriler:
                if m.get('kod') == kod:
                    self.secili_musteri_tahsilat = m
                    ad_soyad = f"{m.get('ad', '')} {m.get('soyad', '')} - {m.get('dukkan', '')}"
                    self.musteri_label_tahsilat.config(text=ad_soyad, bg="#c8e6c9", fg="#2e7d32")
                    self.tahsilat_musteri_bilgi_goster()
                    break
            
            dialog.destroy()
        
        btn_sec = tk.Button(dialog, text="Seç", font=('Arial', 11, 'bold'),
                           bg="#4CAF50", fg="white", width=15, command=sec)
        btn_sec.pack(side=tk.BOTTOM, pady=10)
        
        musteri_listbox.bind('<Double-1>', lambda e: sec())
    
    def tahsilat_musteri_bilgi_goster(self):
        """Seçili müşterinin bilgilerini göster"""
        for widget in self.musteri_bilgi_frame.winfo_children():
            widget.destroy()
        
        if not self.secili_musteri_tahsilat:
            return
        
        m = self.secili_musteri_tahsilat
        borc = float(m.get('borc', 0))
        alacak = float(m.get('alacak', 0))
        bakiye = borc - alacak
        
        bilgiler = [
            ("Müşteri Adı:", f"{m.get('ad', '')} {m.get('soyad', '')}"),
            ("Dükkan:", m.get('dukkan', '')),
            ("Telefon:", m.get('telefon', '')),
            ("Adres:", m.get('adres', '')),
            ("", ""),
            ("Borç:", f"{borc:.2f} TL"),
            ("Alacak:", f"{alacak:.2f} TL"),
            ("Bakiye:", f"{bakiye:.2f} TL")
        ]
        
        for i, (label, deger) in enumerate(bilgiler):
            if label == "":
                continue
            
            tk.Label(self.musteri_bilgi_frame, text=label, font=('Arial', 11, 'bold'), 
                    bg="white", anchor='w').grid(row=i, column=0, sticky='w', pady=5, padx=5)
            
            fg_color = "black"
            if label == "Bakiye:":
                fg_color = "#c62828" if bakiye > 0 else "#2e7d32"
                font_style = ('Arial', 14, 'bold')
            else:
                font_style = ('Arial', 11)
            
            tk.Label(self.musteri_bilgi_frame, text=deger, font=font_style, 
                    bg="white", fg=fg_color, anchor='w').grid(row=i, column=1, sticky='w', pady=5, padx=5)
    
    def tahsilat_kaydet(self):
        """Tahsilat kaydı oluştur"""
        if not self.secili_musteri_tahsilat:
            messagebox.showwarning("Uyarı", "Lütfen müşteri seçin!")
            return
        
        try:
            tutar = float(self.tahsilat_tutar_entry.get())
            if tutar <= 0:
                messagebox.showwarning("Uyarı", "Lütfen geçerli bir tutar girin!")
                return
        except:
            messagebox.showwarning("Uyarı", "Lütfen geçerli bir tutar girin!")
            return
        
        tahsilat_no = f"TAH{len([f for f in self.fisler if f.get('tip') == 'tahsilat']) + 1:05d}"
        tarih = datetime.now().strftime("%d.%m.%Y %H:%M")
        odeme_tipi = self.odeme_tipi.get()
        aciklama = self.tahsilat_aciklama.get('1.0', tk.END).strip()
        
        yeni_tahsilat = {
            'tip': 'tahsilat',
            'fis_no': tahsilat_no,
            'tarih': tarih,
            'musteri': self.secili_musteri_tahsilat,
            'tutar': tutar,
            'odeme_tipi': odeme_tipi,
            'aciklama': aciklama
        }
        
        for m in self.musteriler:
            if m.get('kod') == self.secili_musteri_tahsilat.get('kod'):
                m['borc'] = float(m.get('borc', 0)) - tutar
                break
        
        self.fisler.append(yeni_tahsilat)
        self.fis_kaydet()
        self.musteri_kaydet()
        
        messagebox.showinfo("Başarılı", 
            f"Tahsilat kaydedildi!\n"
            f"Tahsilat No: {tahsilat_no}\n"
            f"Tutar: {tutar:.2f} TL\n"
            f"Ödeme Tipi: {odeme_tipi}")
        
        self.secili_musteri_tahsilat = None
        self.tahsilat_ekrani()


if __name__ == "__main__":
    try:
        # EXE uyumluluğu için
        import sys
        import os
        
        # Çalışma dizinini ayarla (EXE için önemli)
        if getattr(sys, 'frozen', False):
            # EXE olarak çalışıyorsa
            application_path = os.path.dirname(sys.executable)
        else:
            # Python script olarak çalışıyorsa
            application_path = os.path.dirname(os.path.abspath(__file__))
        
        os.chdir(application_path)
        
        # Ana pencereyi oluştur
        root = tk.Tk()
        
        # Pencere ikonunu ayarla (varsa)
        try:
            if os.path.exists('icon.ico'):
                root.iconbitmap('icon.ico')
            
            # Görev çubuğu iconu için (PNG gerekli)
            if os.path.exists('invoice.png'):
                from PIL import Image, ImageTk
                icon_image = Image.open('invoice.png')
                icon_photo = ImageTk.PhotoImage(icon_image)
                root.iconphoto(True, icon_photo)
        except Exception as e:
            print(f"Icon yükleme hatası: {e}")
            pass
        
        # Uygulamayı başlat
        app = BilgiFisiGUI(root)
        
        # Kapatma olayını yakala
        def on_closing():
            try:
                if messagebox.askokcancel("Çıkış", "Programdan çıkmak istediğinize emin misiniz?"):
                    root.destroy()
            except:
                root.destroy()
        
        root.protocol("WM_DELETE_WINDOW", on_closing)
        
        # Ana döngüyü başlat
        root.mainloop()
    
    except Exception as e:
        # Kritik hata - Kullanıcıya göster
        try:
            import tkinter.messagebox as mb
            mb.showerror("Kritik Hata", 
                        f"Program başlatılamadı!\n\n"
                        f"Hata: {str(e)}\n\n"
                        f"Lütfen programı yönetici olarak çalıştırın.")
        except:
            print(f"KRITIK HATA: {str(e)}")
        
        import sys
        sys.exit(1)
