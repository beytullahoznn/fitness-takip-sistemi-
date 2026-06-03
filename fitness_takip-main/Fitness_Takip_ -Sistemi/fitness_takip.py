import tkinter as tk
from tkinter import messagebox, ttk, simpledialog
from database import FitnessDB
import sys

sys.dont_write_bytecode = True

class FitMasterUltimate:
    def __init__(self, root):
        self.root = root
        self.db = FitnessDB()
        self.root.title("🏋️ FitMaster Ultra | Fitness Tracking System")
        self.root.geometry("1400x850")
        self.root.configure(bg="#0f172a")
        self.aktif_user = None
        self.main_frame = None
        self.giris_ekrani()

    def temizle(self):
        for w in self.root.winfo_children(): 
            w.destroy()

    def giris_ekrani(self):
        self.temizle()
        self.root.geometry("500x650")
        
        container = tk.Frame(self.root, bg="#0f172a", padx=40, pady=40)
        container.place(relx=0.5, rely=0.5, anchor="center")
        
        # Header
        tk.Label(container, text="🏋️ FITMASTER", font=("Arial", 28, "bold"), bg="#0f172a", fg="#10b981").pack(pady=10)
        tk.Label(container, text="Fitness Tracking System", font=("Arial", 12), bg="#0f172a", fg="#94a3b8").pack(pady=(0, 30))
        
        # Login Form
        form_frame = tk.Frame(container, bg="#1e293b", padx=25, pady=25)
        form_frame.pack(fill="both")
        
        tk.Label(form_frame, text="Kullanıcı Adı", font=("Arial", 10, "bold"), bg="#1e293b", fg="white").pack(anchor="w", pady=(0, 5))
        self.u_ent = tk.Entry(form_frame, font=("Arial", 12), bg="#334155", fg="white", bd=1)
        self.u_ent.pack(fill="x", ipady=10, pady=(0, 15))
        self.u_ent.insert(0, "admin")
        
        tk.Label(form_frame, text="Şifre", font=("Arial", 10, "bold"), bg="#1e293b", fg="white").pack(anchor="w", pady=(0, 5))
        self.p_ent = tk.Entry(form_frame, font=("Arial", 12), bg="#334155", fg="white", bd=1, show="●")
        self.p_ent.pack(fill="x", ipady=10, pady=(0, 25))
        self.p_ent.insert(0, "1234")
        
        tk.Button(form_frame, text="GİRİŞ YAP", bg="#10b981", fg="white", font=("Arial", 11, "bold"), 
                 command=self.login, bd=0, padx=20, pady=12).pack(fill="x")
        
        # Demo Users
        tk.Label(container, text="Demo Hesaplar: admin (1234) veya Dença/Ata/Beyto/Cem/Furkan/Muhammed (1234)", 
                font=("Arial", 9), bg="#0f172a", fg="#64748b").pack(pady=(20, 0))

    def login(self):
        u, p = self.u_ent.get().capitalize(), self.p_ent.get()
        if u == "Admin" and p == "1234": 
            self.admin_dashboard()
        elif u in ["Dença", "Ata", "Beyto", "Cem", "Furkan", "Muhammed"] and p == "1234":
            self.aktif_user = u
            self.sporcu_paneli()
        else: 
            messagebox.showerror("Hata", "Kullanıcı adı veya şifre yanlış!")

    # --- ÖĞRENCİ PANELİ ---
    def sporcu_paneli(self):
        self.temizle()
        self.root.geometry("1400x850")
        self.root.configure(bg="#0f172a")
        
        # Sidebar
        sidebar = tk.Frame(self.root, bg="#1e293b", width=280, padx=0)
        sidebar.pack(side="left", fill="y")
        
        tk.Label(sidebar, text="🏋️ SPORCU PANELİ", font=("Arial", 12, "bold"), bg="#1e293b", fg="#10b981", padx=15).pack(pady=20)
        tk.Label(sidebar, text=f"Merhaba, {self.aktif_user}", font=("Arial", 10), bg="#1e293b", fg="white", padx=15).pack(anchor="w")
        
        tk.Frame(sidebar, bg="#334155", height=1).pack(fill="x", pady=10)
        
        self.nav_btn(sidebar, "📋 Dersler", self.sporcu_dersler)
        self.nav_btn(sidebar, "📊 İlerleme", self.sporcu_ilerleme)
        self.nav_btn(sidebar, "⏱️ Antrenman Geçmişi", self.antrenman_gecmisi_goruntule)
        self.nav_btn(sidebar, "🎯 Hedeflerim", self.hedefler_ekrani)
        self.nav_btn(sidebar, "🍽️ Beslenme Günlüğü", self.beslenme_ekrani)
        self.nav_btn(sidebar, "⚠️ Şikayet Et", self.sikayet_penceresi)
        
        tk.Frame(sidebar, bg="#334155", height=1).pack(fill="x", pady=10)
        
        tk.Button(sidebar, text="🚪 Çıkış", bg="#ef4444", fg="white", font=("Arial", 10, "bold"), 
                 command=self.giris_ekrani, bd=0, padx=15, pady=12, width=25).pack(fill="x", padx=10)
        
        # Main Content
        self.main_frame = tk.Frame(self.root, bg="#0f172a", padx=30, pady=20)
        self.main_frame.pack(side="right", fill="both", expand=True)
        
        # Show Dersler by default
        self.sporcu_dersler()

    def sporcu_dersler(self):
        self.temizle_main()
        
        title = tk.Label(self.main_frame, text="📚 MEVCUT DERSLER", font=("Arial", 16, "bold"), bg="#0f172a", fg="#10b981")
        title.pack(anchor="w", pady=(0, 20))
        
        # Canvas with scrollbar for grid layout
        canvas = tk.Canvas(self.main_frame, bg="#0f172a", highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="#0f172a")
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        dersler = self.db.tum_dersler()
        
        # Grid layout - 3 columns
        for idx, ders in enumerate(dersler):
            row = idx // 3
            col = idx % 3
            
            card = tk.Frame(scrollable_frame, bg="#1e293b", padx=20, pady=15, 
                          highlightthickness=1, highlightbackground="#334155", width=280, height=150)
            card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
            card.grid_propagate(False)
            
            header = tk.Frame(card, bg="#1e293b")
            header.pack(fill="x")
            
            tk.Label(header, text=ders[1], font=("Arial", 12, "bold"), bg="#1e293b", fg="#10b981", wraplength=240, justify="center").pack(side="top", pady=(0, 8))
            tk.Label(header, text=ders[6], font=("Arial", 11), bg="#1e293b", fg="#fbbf24").pack(side="top")
            
            info = tk.Label(card, text=f"👨‍🏫 {ders[2]}\n📅 {ders[3]}\n🕒 {ders[4]}\n👥 {ders[5]}/20", 
                          font=("Arial", 9), bg="#1e293b", fg="#94a3b8", justify="left")
            info.pack(anchor="w", pady=(8, 12), padx=5)
            
            btn = tk.Button(card, text="✅ KAYIT OL", bg="#10b981", fg="white", font=("Arial", 9, "bold"), 
                           command=lambda d=ders: self.kayit_yap(d[1]), bd=0)
            btn.pack(fill="x", padx=5, pady=(5, 0))
        
        # Configure grid columns to be equal width
        for i in range(3):
            scrollable_frame.grid_columnconfigure(i, weight=1)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def kayit_yap(self, ders_adi):
        self.db.derse_kayit_et(self.aktif_user, ders_adi, kalori_yakilan=150)
        messagebox.showinfo("✅ Başarılı", f"{ders_adi} dersine başarıyla kayıt oldunuz!\n\n(+150 kalori yakıldı)")
        self.sporcu_dersler()

    def sporcu_ilerleme(self):
        self.temizle_main()
        
        sporcu = self.db.sporcu_bilgisi_al(self.aktif_user)
        if not sporcu:
            tk.Label(self.main_frame, text="Sporcu bilgisi bulunamadı", bg="#0f172a", fg="white").pack()
            return
        
        # Title
        tk.Label(self.main_frame, text="📊 KILO İLERLEMESİ", font=("Arial", 16, "bold"), bg="#0f172a", fg="#10b981").pack(anchor="w", pady=(0, 20))
        
        # Stats Cards
        stats_frame = tk.Frame(self.main_frame, bg="#0f172a")
        stats_frame.pack(fill="x", pady=(0, 20))
        
        self.stat_card_large(stats_frame, "Mevcut Kilo", f"{sporcu[3]:.1f} kg", "#3b82f6")
        self.stat_card_large(stats_frame, "Hedef Kilo", f"{sporcu[5]:.1f} kg", "#10b981")
        self.stat_card_large(stats_frame, "Kalan", f"{sporcu[3] - sporcu[5]:.1f} kg", "#f59e0b")
        
        # Weight History
        kilo_verisi = self.db.kilo_takibi_getir(self.aktif_user)
        
        tk.Label(self.main_frame, text="📈 Kilo Geçmişi (Son 30 Gün)", font=("Arial", 12, "bold"), bg="#0f172a", fg="white").pack(anchor="w", pady=(20, 10))
        
        if kilo_verisi:
            tree = ttk.Treeview(self.main_frame, columns=("kilo", "tarih"), show="headings", height=12)
            tree.heading("kilo", text="KİLO (kg)")
            tree.heading("tarih", text="TARİH")
            tree.column("kilo", width=150)
            tree.column("tarih", width=200)
            
            for k in reversed(kilo_verisi):
                tree.insert("", "end", values=(f"{k[0]:.1f}", k[1]))
            
            tree.pack(fill="both", expand=True)
        else:
            tk.Label(self.main_frame, text="Henüz kilo takibi yapılmamış", bg="#0f172a", fg="#94a3b8").pack(pady=20)
        
        # Update Weight Button
        tk.Button(self.main_frame, text="⬆️ Kilo Güncelle", bg="#3b82f6", fg="white", font=("Arial", 10, "bold"), 
                 command=self.kilo_guncelle_dialog, bd=0, padx=20, pady=10).pack(pady=(20, 0))

    def kilo_guncelle_dialog(self):
        # Modern Kilo Güncelleme Penceresi
        kilo_win = tk.Toplevel(self.root)
        kilo_win.title("⬆️ Kilo Güncelleme")
        kilo_win.geometry("450x300")
        kilo_win.configure(bg="#0f172a")
        kilo_win.resizable(False, False)
        kilo_win.grab_set()
        
        # Header
        header = tk.Frame(kilo_win, bg="#1e293b", padx=20, pady=15)
        header.pack(fill="x")
        tk.Label(header, text="Kilonuzu Güncelleyin", font=("Arial", 14, "bold"), bg="#1e293b", fg="#10b981").pack(anchor="w")
        tk.Label(header, text="Bugünün kilonuzu ölçüp girin", font=("Arial", 9), bg="#1e293b", fg="#94a3b8").pack(anchor="w", pady=(5, 0))
        
        # Form
        form = tk.Frame(kilo_win, bg="#0f172a", padx=20, pady=20)
        form.pack(fill="both", expand=True)
        
        tk.Label(form, text="Yeni Kilonuz (kg)", font=("Arial", 11, "bold"), bg="#0f172a", fg="white").pack(anchor="w", pady=(0, 8))
        kilo_ent = tk.Entry(form, font=("Arial", 13), bg="#334155", fg="white", bd=1, justify="center")
        kilo_ent.pack(fill="x", ipady=10, pady=(0, 20))
        kilo_ent.focus()
        
        # Display current weight
        sporcu = self.db.sporcu_bilgisi_al(self.aktif_user)
        if sporcu:
            tk.Label(form, text=f"Şu anki kilonuz: {sporcu[3]:.1f} kg | Hedef: {sporcu[5]:.1f} kg", 
                    font=("Arial", 9), bg="#0f172a", fg="#94a3b8").pack(anchor="w", pady=(10, 20))
        
        # Buttons
        btn_frame = tk.Frame(form, bg="#0f172a")
        btn_frame.pack(fill="x")
        
        def guncelle():
            try:
                yeni_kilo = float(kilo_ent.get())
                if yeni_kilo < 30 or yeni_kilo > 200:
                    messagebox.showwarning("Uyarı", "Lütfen 30-200 kg arasında bir değer girin!")
                    return
                self.db.kilo_guncelle(self.aktif_user, yeni_kilo)
                messagebox.showinfo("✅ Başarılı", f"Kilonuz {yeni_kilo:.1f} kg olarak güncellendi!")
                kilo_win.destroy()
                self.sporcu_ilerleme()
            except ValueError:
                messagebox.showerror("Hata", "Lütfen geçerli bir sayı girin!")
        
        tk.Button(btn_frame, text="✅ KAYDET", bg="#10b981", fg="white", font=("Arial", 10, "bold"), 
                 command=guncelle, bd=0, padx=20, pady=10).pack(side="left", padx=(0, 10))
        tk.Button(btn_frame, text="❌ İPTAL", bg="#ef4444", fg="white", font=("Arial", 10, "bold"), 
                 command=kilo_win.destroy, bd=0, padx=20, pady=10).pack(side="left")

    def antrenman_gecmisi_goruntule(self):
        self.temizle_main()
        
        tk.Label(self.main_frame, text="⏱️ ANTRENMAN GEÇMİŞİ", font=("Arial", 16, "bold"), bg="#0f172a", fg="#10b981").pack(anchor="w", pady=(0, 20))
        
        # Statistics
        toplam, toplam_kalori = self.db.antrenman_istatistikleri(self.aktif_user)
        
        stats = tk.Frame(self.main_frame, bg="#0f172a")
        stats.pack(fill="x", pady=(0, 20))
        
        self.stat_card_large(stats, "Toplam Antrenmanlar", str(toplam), "#3b82f6")
        self.stat_card_large(stats, "Toplam Kalori Yakılan", f"{toplam_kalori} kcal", "#ef4444")
        
        # History
        tk.Label(self.main_frame, text="Antrenman Kaydı (Son 30 Gün)", font=("Arial", 12, "bold"), bg="#0f172a", fg="white").pack(anchor="w", pady=(10, 10))
        
        gecmis = self.db.antrenman_gecmisi(self.aktif_user)
        
        if gecmis:
            tree = ttk.Treeview(self.main_frame, columns=("ders", "tarih", "kalori"), show="headings", height=15)
            tree.heading("ders", text="DERS ADI")
            tree.heading("tarih", text="TARİH & SAATİ")
            tree.heading("kalori", text="KALORI")
            tree.column("ders", width=250)
            tree.column("tarih", width=250)
            tree.column("kalori", width=150)
            
            for g in gecmis:
                tree.insert("", "end", values=(g[2], g[3], f"{g[4]} kcal"))
            
            tree.pack(fill="both", expand=True)
        else:
            tk.Label(self.main_frame, text="Henüz antrenman geçmişi yok", bg="#0f172a", fg="#94a3b8").pack(pady=30)

    def hedefler_ekrani(self):
        self.temizle_main()
        
        tk.Label(self.main_frame, text="🎯 HEDEFLER", font=("Arial", 16, "bold"), bg="#0f172a", fg="#10b981").pack(anchor="w", pady=(0, 20))
        
        # Add Goal Button
        btn_frame = tk.Frame(self.main_frame, bg="#0f172a")
        btn_frame.pack(fill="x", pady=(0, 20))
        tk.Button(btn_frame, text="➕ YENİ HEDEF EKLE", bg="#10b981", fg="white", font=("Arial", 10, "bold"), 
                 command=self.hedef_ekle_dialog, bd=0, padx=20, pady=10).pack(side="left")
        
        hedefler = self.db.hedef_listesi(self.aktif_user)
        
        if hedefler:
            for h in hedefler:
                card = tk.Frame(self.main_frame, bg="#1e293b", padx=15, pady=12, highlightthickness=1, highlightbackground="#334155")
                card.pack(fill="x", pady=8)
                
                tk.Label(card, text=h[2], font=("Arial", 11, "bold"), bg="#1e293b", fg="#10b981").pack(anchor="w")
                tk.Label(card, text=f"Hedef Tarihi: {h[3]}", font=("Arial", 9), bg="#1e293b", fg="#94a3b8").pack(anchor="w", pady=(5, 10))
                
                # Progress Bar
                progress_val = h[4]
                progress_bar = ttk.Progressbar(card, length=400, mode='determinate', value=progress_val, maximum=100)
                progress_bar.pack(fill="x")
                tk.Label(card, text=f"{progress_val}% Tamamlandı", font=("Arial", 9), bg="#1e293b", fg="#fbbf24").pack(anchor="w", pady=(5, 0))
                
                # Update Button
                tk.Button(card, text="🔄 Güncelle", bg="#3b82f6", fg="white", font=("Arial", 8), 
                         command=lambda hid=h[0]: self.hedef_guncelle_dialog(hid), bd=0).pack(pady=(10, 0))
        else:
            tk.Label(self.main_frame, text="Henüz hedef belirlenmemiş. Yeni bir hedef ekleyin!", bg="#0f172a", fg="#94a3b8").pack(pady=30)

    def hedef_ekle_dialog(self):
        # Modern Hedef Ekleme Penceresi
        hedef_win = tk.Toplevel(self.root)
        hedef_win.title("🎯 Yeni Hedef Ekleme")
        hedef_win.geometry("500x400")
        hedef_win.configure(bg="#0f172a")
        hedef_win.resizable(False, False)
        hedef_win.grab_set()
        
        # Header
        header = tk.Frame(hedef_win, bg="#1e293b", padx=20, pady=15)
        header.pack(fill="x")
        tk.Label(header, text="Yeni Hedef Belirleyin", font=("Arial", 14, "bold"), bg="#1e293b", fg="#10b981").pack(anchor="w")
        tk.Label(header, text="Ulaşmak istediğiniz hedefi tanımlayın", font=("Arial", 9), bg="#1e293b", fg="#94a3b8").pack(anchor="w", pady=(5, 0))
        
        # Form
        form = tk.Frame(hedef_win, bg="#0f172a", padx=20, pady=20)
        form.pack(fill="both", expand=True)
        
        # Başlık
        tk.Label(form, text="Hedef Başlığı", font=("Arial", 10, "bold"), bg="#0f172a", fg="white").pack(anchor="w", pady=(0, 5))
        baslik_ent = tk.Entry(form, font=("Arial", 10), bg="#334155", fg="white", bd=1)
        baslik_ent.pack(fill="x", ipady=8, pady=(0, 15))
        baslik_ent.focus()
        
        # Tarih
        tk.Label(form, text="Hedef Tarihi (GG/AA/YYYY)", font=("Arial", 10, "bold"), bg="#0f172a", fg="white").pack(anchor="w", pady=(0, 5))
        tarih_ent = tk.Entry(form, font=("Arial", 10), bg="#334155", fg="white", bd=1)
        tarih_ent.pack(fill="x", ipady=8, pady=(0, 20))
        
        # Buttons
        btn_frame = tk.Frame(form, bg="#0f172a")
        btn_frame.pack(fill="x")
        
        def ekle():
            baslik = baslik_ent.get().strip()
            tarih = tarih_ent.get().strip()
            
            if not baslik or not tarih:
                messagebox.showwarning("Uyarı", "Lütfen tüm alanları doldurunuz!")
                return
            
            self.db.hedef_ekle(self.aktif_user, baslik, tarih)
            messagebox.showinfo("✅ Başarılı", "Hedef başarıyla eklendi!")
            hedef_win.destroy()
            self.hedefler_ekrani()
        
        tk.Button(btn_frame, text="✅ EKLE", bg="#10b981", fg="white", font=("Arial", 10, "bold"), 
                 command=ekle, bd=0, padx=20, pady=10).pack(side="left", padx=(0, 10))
        tk.Button(btn_frame, text="❌ İPTAL", bg="#ef4444", fg="white", font=("Arial", 10, "bold"), 
                 command=hedef_win.destroy, bd=0, padx=20, pady=10).pack(side="left")

    def hedef_guncelle_dialog(self, hedef_id):
        # Modern Hedef İlerleme Güncelleme Penceresi
        guncelle_win = tk.Toplevel(self.root)
        guncelle_win.title("🔄 İlerleme Güncelle")
        guncelle_win.geometry("450x350")
        guncelle_win.configure(bg="#0f172a")
        guncelle_win.resizable(False, False)
        guncelle_win.grab_set()
        
        # Header
        header = tk.Frame(guncelle_win, bg="#1e293b", padx=20, pady=15)
        header.pack(fill="x")
        tk.Label(header, text="İlerleme Güncelleyin", font=("Arial", 14, "bold"), bg="#1e293b", fg="#10b981").pack(anchor="w")
        tk.Label(header, text="Hedefinize ne kadar ilerlediğinizi belirtiniz", font=("Arial", 9), bg="#1e293b", fg="#94a3b8").pack(anchor="w", pady=(5, 0))
        
        # Form
        form = tk.Frame(guncelle_win, bg="#0f172a", padx=20, pady=20)
        form.pack(fill="both", expand=True)
        
        tk.Label(form, text="İlerleme Yüzdesi (%)", font=("Arial", 11, "bold"), bg="#0f172a", fg="white").pack(anchor="w", pady=(0, 10))
        
        # Slider
        ilerleme_var = tk.IntVar(value=0)
        slider = tk.Scale(form, from_=0, to=100, orient="horizontal", bg="#334155", fg="white", 
                         troughcolor="#1e293b", length=300, variable=ilerleme_var, highlightthickness=0)
        slider.pack(fill="x", pady=(0, 15))
        
        # Percentage display
        perce_label = tk.Label(form, text="0%", font=("Arial", 20, "bold"), bg="#0f172a", fg="#10b981")
        perce_label.pack(pady=(10, 20))
        
        def update_label(value):
            perce_label.config(text=f"{ilerleme_var.get()}%")
        
        slider.config(command=lambda v: update_label(v))
        
        # Buttons
        btn_frame = tk.Frame(form, bg="#0f172a")
        btn_frame.pack(fill="x", pady=(10, 0))
        
        def guncelle():
            ilerleme = ilerleme_var.get()
            self.db.hedef_guncelle(hedef_id, ilerleme)
            messagebox.showinfo("✅ Başarılı", f"Hedef %{ilerleme} olarak güncellendi!")
            guncelle_win.destroy()
            self.hedefler_ekrani()
        
        tk.Button(btn_frame, text="✅ KAYDET", bg="#10b981", fg="white", font=("Arial", 10, "bold"), 
                 command=guncelle, bd=0, padx=20, pady=10).pack(side="left", padx=(0, 10))
        tk.Button(btn_frame, text="❌ İPTAL", bg="#ef4444", fg="white", font=("Arial", 10, "bold"), 
                 command=guncelle_win.destroy, bd=0, padx=20, pady=10).pack(side="left")

    def beslenme_ekrani(self):
        self.temizle_main()
        
        tk.Label(self.main_frame, text="🍽️ BESLENME GÜNLÜĞÜ", font=("Arial", 16, "bold"), bg="#0f172a", fg="#10b981").pack(anchor="w", pady=(0, 20))
        
        # Add Meal Button
        btn_frame = tk.Frame(self.main_frame, bg="#0f172a")
        btn_frame.pack(fill="x", pady=(0, 20))
        tk.Button(btn_frame, text="➕ YENİ ÖĞÜNÜMİ EKLE", bg="#10b981", fg="white", font=("Arial", 10, "bold"), 
                 command=self.ogunu_ekle_dialog, bd=0, padx=20, pady=10).pack(side="left")
        
        # Daily Meals
        ogunler = self.db.gunluk_beslenme(self.aktif_user)
        toplam_kalori = sum([o[3] for o in ogunler])
        
        stat = tk.Frame(self.main_frame, bg="#0f172a")
        stat.pack(fill="x", pady=(0, 20))
        self.stat_card_large(stat, "Bugünün Toplam Kalori", f"{toplam_kalori} kcal", "#10b981")
        
        if ogunler:
            tk.Label(self.main_frame, text="Bugünün Öğünleri", font=("Arial", 12, "bold"), bg="#0f172a", fg="white").pack(anchor="w", pady=(10, 10))
            
            tree = ttk.Treeview(self.main_frame, columns=("meal", "kalori", "saat"), show="headings", height=12)
            tree.heading("meal", text="ÖĞÜN")
            tree.heading("kalori", text="KALORİ")
            tree.heading("saat", text="SAATİ")
            tree.column("meal", width=200)
            tree.column("kalori", width=150)
            tree.column("saat", width=200)
            
            for o in ogunler:
                tree.insert("", "end", values=(o[2], f"{o[3]} kcal", o[4]))
            
            tree.pack(fill="both", expand=True)
        else:
            tk.Label(self.main_frame, text="Bugün henüz öğün kaydı yapılmamış", bg="#0f172a", fg="#94a3b8").pack(pady=30)

    def ogunu_ekle_dialog(self):
        ogunu = simpledialog.askstring("Öğün Ekle", "Öğün adı (Kahvaltı, Öğle, Akşam, vb):")
        if ogunu:
            kalori = simpledialog.askinteger("Kalori", f"{ogunu} için kaloriyi girin:", minvalue=0, maxvalue=2000)
            if kalori is not None:
                self.db.beslenme_ekle(self.aktif_user, ogunu, kalori)
                messagebox.showinfo("✅ Başarılı", f"{ogunu} ({kalori} kcal) kaydedildi!")
                self.beslenme_ekrani()

    def sikayet_penceresi(self):
        # Modern Şikayet Penceresi
        sikayet_win = tk.Toplevel(self.root)
        sikayet_win.title("⚠️ Şikayet Sistemi")
        sikayet_win.geometry("600x400")
        sikayet_win.configure(bg="#0f172a")
        sikayet_win.resizable(False, False)
        sikayet_win.grab_set()
        
        # Header
        header = tk.Frame(sikayet_win, bg="#1e293b", padx=20, pady=15)
        header.pack(fill="x")
        tk.Label(header, text="Şikayetinizi Paylaşın", font=("Arial", 14, "bold"), bg="#1e293b", fg="#10b981").pack(anchor="w")
        tk.Label(header, text="Lütfen detaylı şekilde anlatan bir şikayet yazınız. Admin tarafından incelenecektir.", font=("Arial", 9), bg="#1e293b", fg="#94a3b8").pack(anchor="w", pady=(5, 0))
        
        # Form Container
        form = tk.Frame(sikayet_win, bg="#0f172a", padx=20, pady=20)
        form.pack(fill="both", expand=True)
        
        tk.Label(form, text="Şikayet Metni", font=("Arial", 10, "bold"), bg="#0f172a", fg="white").pack(anchor="w", pady=(0, 8))
        
        # Text Area
        text_frame = tk.Frame(form, bg="#0f172a")
        text_frame.pack(fill="both", expand=True, pady=(0, 15))
        
        text_area = tk.Text(text_frame, font=("Arial", 10), bg="#334155", fg="white", bd=1, wrap="word", padx=10, pady=10)
        text_area.pack(side="left", fill="both", expand=True)
        
        scrollbar = ttk.Scrollbar(text_frame, command=text_area.yview)
        scrollbar.pack(side="right", fill="y")
        text_area.configure(yscrollcommand=scrollbar.set)
        
        # Buttons
        btn_frame = tk.Frame(form, bg="#0f172a")
        btn_frame.pack(fill="x", pady=(10, 0))
        
        def gonder():
            mesaj = text_area.get("1.0", "end-1c").strip()
            if not mesaj:
                messagebox.showwarning("Uyarı", "Lütfen şikayet metni yazınız!")
                return
            
            self.db.sikayet_ekle(self.aktif_user, mesaj)
            messagebox.showinfo("✅ Başarılı", "Şikayetiniz sisteme kaydedildi!\nAdmin tarafından incelenecektir.")
            sikayet_win.destroy()
        
        tk.Button(btn_frame, text="✅ GÖN DER", bg="#10b981", fg="white", font=("Arial", 10, "bold"), 
                 command=gonder, bd=0, padx=20, pady=10).pack(side="left", padx=(0, 10))
        tk.Button(btn_frame, text="❌ İPTAL", bg="#ef4444", fg="white", font=("Arial", 10, "bold"), 
                 command=sikayet_win.destroy, bd=0, padx=20, pady=10).pack(side="left")

    # --- ADMIN DASHBOARD ---
    def admin_dashboard(self):
        self.temizle()
        self.root.geometry("1400x850")
        self.root.configure(bg="#0f172a")
        
        # Sidebar
        sidebar = tk.Frame(self.root, bg="#1e293b", width=280, padx=0)
        sidebar.pack(side="left", fill="y")
        
        tk.Label(sidebar, text="⚙️ ADMIN PANELİ", font=("Arial", 12, "bold"), bg="#1e293b", fg="#10b981", padx=15).pack(pady=20)
        
        tk.Frame(sidebar, bg="#334155", height=1).pack(fill="x", pady=10)
        
        self.nav_btn(sidebar, "📊 Dashboard", self.admin_ozet)
        self.nav_btn(sidebar, "👥 Sporcular", self.admin_sporcular)
        self.nav_btn(sidebar, "📚 Dersler", self.admin_dersler)
        self.nav_btn(sidebar, "📢 Şikayetler", self.admin_sikayetler)
        self.nav_btn(sidebar, "➕ Veri Ekle", self.admin_ekleme)
        
        tk.Frame(sidebar, bg="#334155", height=1).pack(fill="x", pady=10)
        
        tk.Button(sidebar, text="🚪 Çıkış", bg="#ef4444", fg="white", font=("Arial", 10, "bold"), 
                 command=self.giris_ekrani, bd=0, padx=15, pady=12, width=25).pack(fill="x", padx=10)
        
        # Main Content
        self.main_frame = tk.Frame(self.root, bg="#0f172a", padx=30, pady=20)
        self.main_frame.pack(side="right", fill="both", expand=True)
        
        # Show Dashboard by default
        self.admin_ozet()

    def admin_ozet(self):
        self.temizle_main()
        
        tk.Label(self.main_frame, text="📊 DASHBOARD ÖZETI", font=("Arial", 16, "bold"), bg="#0f172a", fg="#10b981").pack(anchor="w", pady=(0, 20))
        
        # Statistics
        s, d, sk, k = self.db.dashboard_ozet()
        
        stats = tk.Frame(self.main_frame, bg="#0f172a")
        stats.pack(fill="x", pady=(0, 30))
        
        self.stat_card_large(stats, "Toplam Sporcular", str(s), "#3b82f6")
        self.stat_card_large(stats, "Toplam Dersler", str(d), "#10b981")
        self.stat_card_large(stats, "Açık Şikayetler", str(sk), "#ef4444")
        self.stat_card_large(stats, "Yapılan Antrenmanlar", str(k), "#f59e0b")
        
        # Training Summary
        tk.Label(self.main_frame, text="Antrenman Takip", font=("Arial", 12, "bold"), bg="#0f172a", fg="white").pack(anchor="w", pady=(10, 10))
        
        tree = ttk.Treeview(self.main_frame, columns=("sporcu", "toplam", "kalori"), show="headings", height=15)
        tree.heading("sporcu", text="SPORCU ADI")
        tree.heading("toplam", text="ANTRENMAN SAYISI")
        tree.heading("kalori", text="TOPLAM KALORİ")
        tree.column("sporcu", width=200)
        tree.column("toplam", width=200)
        tree.column("kalori", width=200)
        
        self.db.cursor.execute("SELECT ad FROM sporcular")
        for ad_tuple in self.db.cursor.fetchall():
            ad = ad_tuple[0]
            toplam, kalori = self.db.antrenman_istatistikleri(ad)
            tree.insert("", "end", values=(ad, toplam, f"{kalori} kcal"))
        
        tree.pack(fill="both", expand=True)

    def admin_sporcular(self):
        self.temizle_main()
        
        tk.Label(self.main_frame, text="👥 SPORCU YÖNETİMİ", font=("Arial", 16, "bold"), bg="#0f172a", fg="#10b981").pack(anchor="w", pady=(0, 20))
        
        tree = ttk.Treeview(self.main_frame, columns=("ad", "yas", "kilo", "boy", "hedef"), show="headings", height=18)
        tree.heading("ad", text="AD")
        tree.heading("yas", text="YAŞ")
        tree.heading("kilo", text="KİLO")
        tree.heading("boy", text="BOY")
        tree.heading("hedef", text="HEDEF KİLO")
        tree.column("ad", width=150)
        tree.column("yas", width=80)
        tree.column("kilo", width=100)
        tree.column("boy", width=100)
        tree.column("hedef", width=120)
        
        self.db.cursor.execute("SELECT ad, yas, kilo, boy, hedef_kilo FROM sporcular")
        for s in self.db.cursor.fetchall():
            tree.insert("", "end", values=(s[0], s[1], f"{s[2]:.1f}", f"{s[3]:.2f}", f"{s[4]:.1f}"))
        
        tree.pack(fill="both", expand=True)

    def admin_dersler(self):
        self.temizle_main()
        
        tk.Label(self.main_frame, text="📚 DERS YÖNETİMİ", font=("Arial", 16, "bold"), bg="#0f172a", fg="#10b981").pack(anchor="w", pady=(0, 20))
        
        # Add Button
        tk.Button(self.main_frame, text="➕ YENİ DERS EKLE", bg="#10b981", fg="white", font=("Arial", 10, "bold"), 
                 command=self.ders_ekle_dialog, bd=0, padx=20, pady=10).pack(anchor="w", pady=(0, 15))
        
        tree = ttk.Treeview(self.main_frame, columns=("ad", "hoca", "gun", "saat", "kapasite", "puan", "sil"), show="headings", height=16)
        tree.heading("ad", text="DERS ADI")
        tree.heading("hoca", text="HOCA")
        tree.heading("gun", text="GÜN")
        tree.heading("saat", text="SAAT")
        tree.heading("kapasite", text="KAPASİTE")
        tree.heading("puan", text="PUAN")
        tree.heading("sil", text="İŞLEM")
        tree.column("ad", width=150)
        tree.column("hoca", width=120)
        tree.column("gun", width=100)
        tree.column("saat", width=100)
        tree.column("kapasite", width=100)
        tree.column("puan", width=100)
        tree.column("sil", width=80)
        
        dersler = self.db.tum_dersler()
        for d in dersler:
            tree.insert("", "end", values=(d[1], d[2], d[3], d[4], f"{d[5]}/20", d[6], "❌ SİL"))
        
        def on_tree_click(event):
            item = tree.selection()[0]
            col = tree.identify_column(event.x)
            if col == '#7':
                ders_id = dersler[tree.index(item)][0]
                if messagebox.askyesno("Onay", "Dersi silmek istediğinize emin misiniz?"):
                    self.db.ders_sil(ders_id)
                    self.admin_dersler()
        
        tree.bind("<Button-1>", on_tree_click)
        tree.pack(fill="both", expand=True)

    def ders_ekle_dialog(self):
        # Modern Ders Ekleme Penceresi
        ders_win = tk.Toplevel(self.root)
        ders_win.title("➕ Yeni Ders Ekleme")
        ders_win.geometry("500x500")
        ders_win.configure(bg="#0f172a")
        ders_win.resizable(False, False)
        ders_win.grab_set()
        
        # Header
        header = tk.Frame(ders_win, bg="#1e293b", padx=20, pady=15)
        header.pack(fill="x")
        tk.Label(header, text="Yeni Ders Ekle", font=("Arial", 14, "bold"), bg="#1e293b", fg="#10b981").pack(anchor="w")
        tk.Label(header, text="Sisteme yeni bir ders eklemek için bilgileri doldurunuz", font=("Arial", 9), bg="#1e293b", fg="#94a3b8").pack(anchor="w", pady=(5, 0))
        
        # Form
        form = tk.Frame(ders_win, bg="#0f172a", padx=20, pady=20)
        form.pack(fill="both", expand=True)
        
        # Ders Adı
        tk.Label(form, text="Ders Adı", font=("Arial", 10, "bold"), bg="#0f172a", fg="white").pack(anchor="w", pady=(0, 5))
        ad_ent = tk.Entry(form, font=("Arial", 10), bg="#334155", fg="white", bd=1)
        ad_ent.pack(fill="x", ipady=8, pady=(0, 15))
        
        # Hoca Adı
        tk.Label(form, text="Hoca Adı", font=("Arial", 10, "bold"), bg="#0f172a", fg="white").pack(anchor="w", pady=(0, 5))
        hoca_ent = tk.Entry(form, font=("Arial", 10), bg="#334155", fg="white", bd=1)
        hoca_ent.pack(fill="x", ipady=8, pady=(0, 15))
        
        # Gün
        tk.Label(form, text="Gün (Pazartesi, Salı, vb)", font=("Arial", 10, "bold"), bg="#0f172a", fg="white").pack(anchor="w", pady=(0, 5))
        gun_ent = tk.Entry(form, font=("Arial", 10), bg="#334155", fg="white", bd=1)
        gun_ent.pack(fill="x", ipady=8, pady=(0, 15))
        
        # Saat
        tk.Label(form, text="Saat (HH:MM)", font=("Arial", 10, "bold"), bg="#0f172a", fg="white").pack(anchor="w", pady=(0, 5))
        saat_ent = tk.Entry(form, font=("Arial", 10), bg="#334155", fg="white", bd=1)
        saat_ent.pack(fill="x", ipady=8, pady=(0, 20))
        
        # Buttons
        btn_frame = tk.Frame(form, bg="#0f172a")
        btn_frame.pack(fill="x")
        
        def ekle():
            ad = ad_ent.get().strip()
            hoca = hoca_ent.get().strip()
            gun = gun_ent.get().strip()
            saat = saat_ent.get().strip()
            
            if not all([ad, hoca, gun, saat]):
                messagebox.showwarning("Uyarı", "Lütfen tüm alanları doldurunuz!")
                return
            
            self.db.ders_ekle(ad, hoca, gun, saat)
            messagebox.showinfo("✅ Başarılı", f"{ad} dersi başarıyla eklendi!")
            ders_win.destroy()
            self.admin_dersler()
        
        tk.Button(btn_frame, text="✅ EKLE", bg="#10b981", fg="white", font=("Arial", 10, "bold"), 
                 command=ekle, bd=0, padx=20, pady=10).pack(side="left", padx=(0, 10))
        tk.Button(btn_frame, text="❌ İPTAL", bg="#ef4444", fg="white", font=("Arial", 10, "bold"), 
                 command=ders_win.destroy, bd=0, padx=20, pady=10).pack(side="left")

    def admin_sikayetler(self):
        self.temizle_main()
        
        title_frame = tk.Frame(self.main_frame, bg="#0f172a")
        title_frame.pack(fill="x", pady=(0, 15))
        
        tk.Label(title_frame, text="📢 ŞİKAYET YÖNETİMİ", font=("Arial", 16, "bold"), bg="#0f172a", fg="#10b981").pack(side="left", anchor="w")
        tk.Button(title_frame, text="🔄 YENİLE", bg="#3b82f6", fg="white", font=("Arial", 9, "bold"), 
                 command=self.admin_sikayetler, bd=0, padx=15, pady=8).pack(side="right")
        
        sikayetler = self.db.tum_sikayetler()
        
        if not sikayetler:
            tk.Label(self.main_frame, text="Şikayet bulunmamaktadır", bg="#0f172a", fg="#94a3b8", font=("Arial", 11)).pack(pady=50)
            return
        
        canvas = tk.Canvas(self.main_frame, bg="#0f172a", highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.main_frame, orient="vertical", command=canvas.yview)
        scrollable = tk.Frame(canvas, bg="#0f172a")
        
        scrollable.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        for sk in sikayetler:
            card = tk.Frame(scrollable, bg="#1e293b", padx=15, pady=12, highlightthickness=1, highlightbackground="#334155")
            card.pack(fill="x", pady=8)
            
            header = tk.Frame(card, bg="#1e293b")
            header.pack(fill="x")
            tk.Label(header, text=f"👤 {sk[1]}", font=("Arial", 10, "bold"), bg="#1e293b", fg="#10b981").pack(side="left")
            tk.Label(header, text=f"Durum: {sk[5]}", font=("Arial", 9, "bold"), bg="#1e293b", 
                    fg="#10b981" if sk[5] == "Kapalı" else "#ef4444").pack(side="right")
            
            tk.Label(card, text=f"📝 Şikayet: {sk[2]}", bg="#1e293b", fg="white", wraplength=700, justify="left").pack(anchor="w", pady=(8, 8))
            tk.Label(card, text=f"💬 Cevap: {sk[3]}", bg="#1e293b", fg="#94a3b8", wraplength=700, justify="left").pack(anchor="w", pady=(0, 8))
            tk.Label(card, text=f"📅 {sk[4]}", font=("Arial", 8), bg="#1e293b", fg="#64748b").pack(anchor="w", pady=(0, 10))
            
            if sk[5] == "Açık":
                tk.Button(card, text="✏️ CEVAPLA", bg="#3b82f6", fg="white", font=("Arial", 9, "bold"), 
                         command=lambda sid=sk[0]: self.cevapla_aksiyon(sid), bd=0, padx=15, pady=8).pack(anchor="e")
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def cevapla_aksiyon(self, sid):
        # Modern Cevap Penceresi
        cevap_win = tk.Toplevel(self.root)
        cevap_win.title("✏️ Şikayet Cevaplama")
        cevap_win.geometry("600x400")
        cevap_win.configure(bg="#0f172a")
        cevap_win.resizable(False, False)
        cevap_win.grab_set()
        
        # Header
        header = tk.Frame(cevap_win, bg="#1e293b", padx=20, pady=15)
        header.pack(fill="x")
        tk.Label(header, text="Şikayet Cevapı Yazın", font=("Arial", 14, "bold"), bg="#1e293b", fg="#10b981").pack(anchor="w")
        tk.Label(header, text="Lütfen bu şikayete detaylı bir cevap yazınız", font=("Arial", 9), bg="#1e293b", fg="#94a3b8").pack(anchor="w", pady=(5, 0))
        
        # Form Container
        form = tk.Frame(cevap_win, bg="#0f172a", padx=20, pady=20)
        form.pack(fill="both", expand=True)
        
        tk.Label(form, text="Cevap Metni", font=("Arial", 10, "bold"), bg="#0f172a", fg="white").pack(anchor="w", pady=(0, 8))
        
        # Text Area
        text_frame = tk.Frame(form, bg="#0f172a")
        text_frame.pack(fill="both", expand=True, pady=(0, 15))
        
        text_area = tk.Text(text_frame, font=("Arial", 10), bg="#334155", fg="white", bd=1, wrap="word", padx=10, pady=10)
        text_area.pack(side="left", fill="both", expand=True)
        
        scrollbar = ttk.Scrollbar(text_frame, command=text_area.yview)
        scrollbar.pack(side="right", fill="y")
        text_area.configure(yscrollcommand=scrollbar.set)
        
        # Buttons
        btn_frame = tk.Frame(form, bg="#0f172a")
        btn_frame.pack(fill="x", pady=(10, 0))
        
        def gonder():
            cevap_metni = text_area.get("1.0", "end-1c").strip()
            if not cevap_metni:
                messagebox.showwarning("Uyarı", "Lütfen cevap yazınız!")
                return
            
            self.db.sikayeti_cevapla(sid, cevap_metni)
            messagebox.showinfo("✅ Başarılı", "Cevap başarıyla kaydedildi!")
            cevap_win.destroy()
            self.admin_sikayetler()
        
        tk.Button(btn_frame, text="✅ GÖNDER", bg="#10b981", fg="white", font=("Arial", 10, "bold"), 
                 command=gonder, bd=0, padx=20, pady=10).pack(side="left", padx=(0, 10))
        tk.Button(btn_frame, text="❌ İPTAL", bg="#ef4444", fg="white", font=("Arial", 10, "bold"), 
                 command=cevap_win.destroy, bd=0, padx=20, pady=10).pack(side="left")

    def admin_ekleme(self):
        self.temizle_main()
        
        tk.Label(self.main_frame, text="➕ VERİ EKLE", font=("Arial", 16, "bold"), bg="#0f172a", fg="#10b981").pack(anchor="w", pady=(0, 20))
        
        # Add Student Form
        form = tk.Frame(self.main_frame, bg="#1e293b", padx=20, pady=15, highlightthickness=1, highlightbackground="#334155")
        form.pack(fill="x", pady=(0, 20))
        
        tk.Label(form, text="YENİ SPORCU EKLE", font=("Arial", 12, "bold"), bg="#1e293b", fg="#10b981").pack(anchor="w", pady=(0, 15))
        
        tk.Label(form, text="Ad", font=("Arial", 9), bg="#1e293b", fg="white").pack(anchor="w", pady=(0, 2))
        ad_ent = tk.Entry(form, font=("Arial", 10), bg="#334155", fg="white")
        ad_ent.pack(fill="x", ipady=6, pady=(0, 10))
        
        tk.Label(form, text="Yaş", font=("Arial", 9), bg="#1e293b", fg="white").pack(anchor="w", pady=(0, 2))
        yas_ent = tk.Entry(form, font=("Arial", 10), bg="#334155", fg="white")
        yas_ent.pack(fill="x", ipady=6, pady=(0, 10))
        
        tk.Label(form, text="Kilo (kg)", font=("Arial", 9), bg="#1e293b", fg="white").pack(anchor="w", pady=(0, 2))
        kilo_ent = tk.Entry(form, font=("Arial", 10), bg="#334155", fg="white")
        kilo_ent.pack(fill="x", ipady=6, pady=(0, 10))
        
        tk.Label(form, text="Boy (m)", font=("Arial", 9), bg="#1e293b", fg="white").pack(anchor="w", pady=(0, 2))
        boy_ent = tk.Entry(form, font=("Arial", 10), bg="#334155", fg="white")
        boy_ent.pack(fill="x", ipady=6, pady=(0, 10))
        
        tk.Label(form, text="Hedef Kilo (kg)", font=("Arial", 9), bg="#1e293b", fg="white").pack(anchor="w", pady=(0, 2))
        hedef_ent = tk.Entry(form, font=("Arial", 10), bg="#334155", fg="white")
        hedef_ent.pack(fill="x", ipady=6, pady=(0, 15))
        
        def ekle():
            try:
                ad = ad_ent.get()
                yas = int(yas_ent.get())
                kilo = float(kilo_ent.get())
                boy = float(boy_ent.get())
                hedef = float(hedef_ent.get())
                
                if self.db.ogrenci_ekle(ad, yas, kilo, boy, hedef):
                    messagebox.showinfo("✅ Başarılı", f"{ad} başarıyla eklendi!")
                    ad_ent.delete(0, "end")
                    yas_ent.delete(0, "end")
                    kilo_ent.delete(0, "end")
                    boy_ent.delete(0, "end")
                    hedef_ent.delete(0, "end")
                else:
                    messagebox.showerror("Hata", "Bu isimde sporcu zaten var!")
            except ValueError:
                messagebox.showerror("Hata", "Lütfen geçerli sayı girin!")
        
        tk.Button(form, text="✅ EKLE", bg="#10b981", fg="white", font=("Arial", 10, "bold"), 
                 command=ekle, bd=0, padx=20, pady=10).pack(fill="x")

    # --- HELPER METHODS ---
    def stat_card_large(self, parent, title, value, color):
        card = tk.Frame(parent, bg="#1e293b", padx=20, pady=15, highlightthickness=1, highlightbackground="#334155")
        card.pack(side="left", expand=True, fill="both", padx=8)
        
        tk.Label(card, text=title, font=("Arial", 9), bg="#1e293b", fg="#94a3b8").pack()
        tk.Label(card, text=value, font=("Arial", 18, "bold"), bg="#1e293b", fg=color).pack(pady=(5, 0))

    def nav_btn(self, parent, text, command):
        tk.Button(parent, text=text, bg="#1e293b", fg="white", bd=0, anchor="w", 
                 font=("Arial", 10), padx=20, pady=12, command=command,
                 activebackground="#334155", activeforeground="#10b981").pack(fill="x", padx=10, pady=3)

    def temizle_main(self):
        if self.main_frame:
            for w in self.main_frame.winfo_children():
                w.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = FitMasterUltimate(root)
    root.mainloop()