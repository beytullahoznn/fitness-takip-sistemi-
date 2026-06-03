# pyright: reportMissingParameterType=false, reportMissingTypeStubs=false
# pyright: reportUnknownMemberType=false, reportUnknownArgumentType=false
# pyright: reportUnknownVariableType=false, reportUnknownParameterType=false
# pyright: reportUnknownLambdaType=false, reportAttributeAccessIssue=false
# pyright: reportArgumentType=false, reportGeneralTypeIssues=false
# pyright: reportOptionalMemberAccess=false, reportPossiblyUnboundVariable=false
# pyright: reportMissingModuleSource=false, reportMissingImports=false

import tkinter as tk
from tkinter import messagebox, ttk, simpledialog, filedialog
from tkinter import font as tkfont
import sys
import os
import json
import csv
from datetime import datetime, timedelta

try:
    import matplotlib
    matplotlib.use("TkAgg")
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    has_mpl = True
except Exception:
    has_mpl = False

HAS_MPL = has_mpl

try:
    from database import FitnessDB
except Exception as _e:
    FitnessDB = None
    _DB_IMPORT_ERR = str(_e)

sys.dont_write_bytecode = True


# ============================================================
# TEMA
# ============================================================
class Theme:
    # Yüzey katmanları
    BG         = "#070b18"
    SURFACE    = "#131c33"
    SURFACE_2  = "#1a2440"
    DIVIDER    = "#1f2a46"
    INPUT_BG   = "#0a1124"
    INPUT_BORD = "#293551"
    INPUT_FOCUS= "#22c55e"

    # Marka
    ACCENT     = "#22c55e"
    ACCENT_HOV = "#16a34a"
    ACCENT_SOFT= "#0d3a1f"
    ACCENT_GLOW= "#34d399"

    # Semantik
    INFO       = "#38bdf8"
    INFO_SOFT  = "#0f2a47"
    WARN       = "#fbbf24"
    WARN_SOFT  = "#3a2a10"
    DANGER     = "#f87171"
    DANGER_SOFT= "#3a1515"

    # Tipografi
    TEXT       = "#f1f5f9"
    TEXT_MUTED = "#94a3b8"
    TEXT_DIM   = "#64748b"

    # Sidebar
    SIDE_BG    = "#050912"
    SIDE_ITEM  = "#050912"
    SIDE_HOVER = "#131c33"
    SIDE_ACTIVE= "#0d3a1f"

    FAMILY     = "Segoe UI"


# ============================================================
# UYGULAMA KONFİG (JSON, kullanıcı bazlı)
# ============================================================
CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fit_config.json")

def load_config():
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def save_config(data):
    try:
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


# ============================================================
# YARDIMCI FONKSİYONLAR
# ============================================================
def ders_kategorisi(ders_adi):
    """Ders adından basit heuristic ile kategori çıkar."""
    n = (ders_adi or "").lower()
    if "yoga" in n or "flex" in n or "esne" in n or "stretch" in n:
        return ("Esneme", "#a855f7")
    if "hiit" in n or "cardio" in n or "kardiyo" in n or "circuit" in n:
        return ("Kardiyo", "#ef4444")
    if "core" in n or "abs" in n or "karin" in n:
        return ("Core", "#f59e0b")
    if any(k in n for k in ["upper", "lower", "full body", "strength", "güç", "güc", "body"]):
        return ("Güç", "#22c55e")
    return ("Antrenman", "#38bdf8")


def bmi_degerlendirme(kilo, boy_m):
    if not boy_m or boy_m <= 0:
        return None, "—", "#64748b"
    bmi = kilo / (boy_m * boy_m)
    if bmi < 18.5:
        return bmi, "Zayıf", "#38bdf8"
    if bmi < 25:
        return bmi, "Normal", "#22c55e"
    if bmi < 30:
        return bmi, "Kilolu", "#f59e0b"
    return bmi, "Obez", "#ef4444"


def parse_tarih(tarih_str):
    """'GG/AA/YYYY' veya 'GG/AA/YYYY SS:DD' -> date."""
    if not tarih_str:
        return None
    try:
        base = tarih_str[:10]
        return datetime.strptime(base, "%d/%m/%Y").date()
    except Exception:
        return None


# ============================================================
# UYGULAMA
# ============================================================
class FitMasterUltimate:
    def __init__(self, root):
        self.root = root

        # Veritabanı yükleme — hata varsa anlamlı mesaj
        if FitnessDB is None:
            messagebox.showerror(
                "Veritabanı Hatası",
                f"Veritabanı yüklenemedi:\n{_DB_IMPORT_ERR}\n\nUygulama kapatılacak.",
            )
            root.destroy()
            return
        try:
            self.db = FitnessDB()
            # Migration: sporcular tablosuna sifre kolonu ekle (varsa hata verir, yutulur)
            try:
                self.db.cursor.execute("ALTER TABLE sporcular ADD COLUMN sifre TEXT DEFAULT '1234'")
                self.db.conn.commit()
            except Exception:
                pass
        except Exception as e:
            messagebox.showerror(
                "Veritabanı Hatası",
                f"Veritabanı başlatılamadı:\n{e}",
            )
            root.destroy()
            return

        self.config = load_config()

        self.root.title("FitMaster  |  Fitness Takip Sistemi")
        self.root.geometry("1440x880")
        self.root.configure(bg=Theme.BG)
        self.root.minsize(1100, 720)

        self.aktif_user = None
        self.main_frame = None
        self._nav_buttons = {}
        self._active_nav = None
        self._auth_mode = "login"   # "login" or "register"
        self._show_pwd = False

        self._setup_fonts()
        self._setup_ttk_styles()
        self.giris_ekrani()

    # --------------------------------------------------------
    # Stil kurulumu
    # --------------------------------------------------------
    def _setup_fonts(self):
        self.f_title   = tkfont.Font(family=Theme.FAMILY, size=18, weight="bold")
        self.f_h2      = tkfont.Font(family=Theme.FAMILY, size=14, weight="bold")
        self.f_h3      = tkfont.Font(family=Theme.FAMILY, size=11, weight="bold")
        self.f_body    = tkfont.Font(family=Theme.FAMILY, size=10)
        self.f_body_b  = tkfont.Font(family=Theme.FAMILY, size=10, weight="bold")
        self.f_small   = tkfont.Font(family=Theme.FAMILY, size=9)
        self.f_micro   = tkfont.Font(family=Theme.FAMILY, size=8)
        self.f_stat    = tkfont.Font(family=Theme.FAMILY, size=22, weight="bold")

    def _setup_ttk_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Fit.Treeview",
            background=Theme.SURFACE, fieldbackground=Theme.SURFACE,
            foreground=Theme.TEXT, rowheight=34, borderwidth=0,
            font=(Theme.FAMILY, 10),
        )
        style.configure(
            "Fit.Treeview.Heading",
            background=Theme.SURFACE_2, foreground=Theme.ACCENT,
            relief="flat", borderwidth=0,
            font=(Theme.FAMILY, 9, "bold"), padding=(10, 10),
        )
        style.map("Fit.Treeview.Heading", background=[("active", Theme.SURFACE_2)])
        style.map("Fit.Treeview",
                  background=[("selected", Theme.ACCENT_SOFT)],
                  foreground=[("selected", Theme.TEXT)])
        style.layout("Fit.Treeview", [("Fit.Treeview.treearea", {"sticky": "nswe"})])

        style.configure(
            "Fit.Horizontal.TProgressbar",
            troughcolor=Theme.INPUT_BG, background=Theme.ACCENT,
            bordercolor=Theme.INPUT_BG, lightcolor=Theme.ACCENT,
            darkcolor=Theme.ACCENT, thickness=10,
        )
        style.configure(
            "Fit.Vertical.TScrollbar",
            background=Theme.SURFACE_2, troughcolor=Theme.BG,
            bordercolor=Theme.BG, arrowcolor=Theme.TEXT_MUTED,
            gripcount=0, relief="flat",
        )
        style.map("Fit.Vertical.TScrollbar", background=[("active", Theme.DIVIDER)])

        style.configure(
            "Fit.TCombobox",
            fieldbackground=Theme.INPUT_BG, background=Theme.SURFACE_2,
            foreground=Theme.TEXT, arrowcolor=Theme.ACCENT,
            borderwidth=0, relief="flat",
        )

    # --------------------------------------------------------
    # UI yardımcıları
    # --------------------------------------------------------
    def _card(self, parent, padx=22, pady=18, bg=None, accent=None):
        """Premium kart: ince üst shadow + opsiyonel accent çizgi + cam yüzey."""
        bg = bg or Theme.SURFACE
        # Dış shadow frame (hafif elevation hissi)
        shadow = tk.Frame(parent, bg=Theme.DIVIDER)
        inner_holder = tk.Frame(shadow, bg=bg)
        inner_holder.pack(fill="both", expand=True, padx=0, pady=(0, 1))

        if accent:
            tk.Frame(inner_holder, bg=accent, height=2).pack(fill="x")

        inner = tk.Frame(inner_holder, bg=bg, padx=padx, pady=pady)
        inner.pack(fill="both", expand=True)
        shadow.inner = inner
        return shadow

    def _primary_button(self, parent, text, command, width=None):
        btn = tk.Button(
            parent, text=f"  {text}  ", command=command,
            bg=Theme.ACCENT, fg="#062b14",
            activebackground=Theme.ACCENT_HOV, activeforeground="#062b14",
            font=(Theme.FAMILY, 10, "bold"), bd=0, relief="flat",
            padx=22, pady=12, cursor="hand2",
        )
        if width: btn.configure(width=width)
        self._bind_hover(btn, Theme.ACCENT, Theme.ACCENT_GLOW)
        return btn

    def _secondary_button(self, parent, text, command):
        btn = tk.Button(
            parent, text=text, command=command,
            bg=Theme.SURFACE_2, fg=Theme.TEXT,
            activebackground=Theme.DIVIDER, activeforeground=Theme.ACCENT,
            font=self.f_body_b, bd=0, relief="flat",
            padx=20, pady=10, cursor="hand2",
        )
        self._bind_hover(btn, Theme.SURFACE_2, Theme.DIVIDER)
        return btn

    def _info_button(self, parent, text, command):
        btn = tk.Button(
            parent, text=text, command=command,
            bg=Theme.INFO, fg="#03223a",
            activebackground="#0ea5e9", activeforeground="#03223a",
            font=self.f_body_b, bd=0, relief="flat",
            padx=18, pady=9, cursor="hand2",
        )
        self._bind_hover(btn, Theme.INFO, "#0ea5e9")
        return btn

    def _ghost_button(self, parent, text, command):
        btn = tk.Button(
            parent, text=text, command=command,
            bg=Theme.BG, fg=Theme.TEXT_MUTED,
            activebackground=Theme.SURFACE, activeforeground=Theme.ACCENT,
            font=self.f_small, bd=0, relief="flat",
            padx=14, pady=8, cursor="hand2",
        )
        self._bind_hover(btn, Theme.BG, Theme.SURFACE)
        return btn

    def _bind_hover(self, widget, base, hover):
        widget.bind("<Enter>", lambda e: widget.configure(bg=hover))
        widget.bind("<Leave>", lambda e: widget.configure(bg=base))

    def _entry(self, parent, show=None):
        wrap = tk.Frame(parent, bg=Theme.INPUT_BORD, highlightthickness=0)
        ent = tk.Entry(
            wrap, font=self.f_body, bg=Theme.INPUT_BG, fg=Theme.TEXT,
            insertbackground=Theme.ACCENT, relief="flat", bd=0,
            show=show if show else "",
        )
        ent.pack(fill="both", expand=True, padx=1, pady=1, ipady=10, ipadx=10)
        ent.bind("<FocusIn>",  lambda e: wrap.configure(bg=Theme.INPUT_FOCUS))
        ent.bind("<FocusOut>", lambda e: wrap.configure(bg=Theme.INPUT_BORD))
        ent.wrap = wrap
        return ent

    def _section_title(self, parent, title, subtitle=None, emoji=""):
        pbg = parent.cget("bg")
        wrap = tk.Frame(parent, bg=pbg)
        wrap.pack(fill="x", pady=(0, 24))

        # Üst küçük etiket (ACCENT renkli)
        top_tag = tk.Frame(wrap, bg=pbg)
        top_tag.pack(fill="x", anchor="w", pady=(0, 8))
        tk.Label(top_tag, text="●", font=(Theme.FAMILY, 8),
                 bg=pbg, fg=Theme.ACCENT).pack(side="left", padx=(0, 6))
        if emoji:
            tk.Label(top_tag, text=f"FITMASTER  /  {emoji}",
                     font=(Theme.FAMILY, 7, "bold"),
                     bg=pbg, fg=Theme.TEXT_DIM).pack(side="left")
        else:
            tk.Label(top_tag, text="FITMASTER",
                     font=(Theme.FAMILY, 7, "bold"),
                     bg=pbg, fg=Theme.TEXT_DIM).pack(side="left")

        row = tk.Frame(wrap, bg=pbg)
        row.pack(fill="x")

        left = tk.Frame(row, bg=pbg)
        left.pack(side="left", anchor="w")

        tbox = tk.Frame(left, bg=pbg)
        tbox.pack(side="left", anchor="w")
        # Büyük başlık
        tk.Label(tbox, text=title,
                 font=tkfont.Font(family=Theme.FAMILY, size=24, weight="bold"),
                 fg=Theme.TEXT, bg=pbg).pack(anchor="w")
        if subtitle:
            tk.Label(tbox, text=subtitle,
                     font=self.f_body, fg=Theme.TEXT_MUTED, bg=pbg).pack(anchor="w", pady=(4, 0))

        # Alt ince accent çizgi
        tk.Frame(wrap, bg=Theme.DIVIDER, height=1).pack(fill="x", pady=(16, 0))
        return wrap

    def _bind_mousewheel(self, canvas):
        """Canvas'a mouse tekerleği scroll desteği ekler."""
        def _on_wheel(e):
            delta = -1 if (getattr(e, "delta", 0) > 0 or getattr(e, "num", 0) == 4) else 1
            canvas.yview_scroll(delta, "units")
        def _bind(_):
            canvas.bind_all("<MouseWheel>", _on_wheel)
            canvas.bind_all("<Button-4>", _on_wheel)
            canvas.bind_all("<Button-5>", _on_wheel)
        def _unbind(_):
            canvas.unbind_all("<MouseWheel>")
            canvas.unbind_all("<Button-4>")
            canvas.unbind_all("<Button-5>")
        canvas.bind("<Enter>", _bind)
        canvas.bind("<Leave>", _unbind)

    def temizle(self):
        for w in self.root.winfo_children():
            w.destroy()
        self._nav_buttons = {}
        self._active_nav = None

    def temizle_main(self):
        if self.main_frame:
            for w in self.main_frame.winfo_children():
                w.destroy()

    # ========================================================
    # GİRİŞ / KAYIT
    # ========================================================
    def giris_ekrani(self):
        self.temizle()
        self._auth_mode = "login"
        self.root.geometry("540x820")
        self._build_auth_screen()

    def kayit_ekrani(self):
        self.temizle()
        self._auth_mode = "register"
        self.root.geometry("540x820")
        self._build_auth_screen()

    def _build_auth_screen(self):
        outer = tk.Frame(self.root, bg=Theme.BG)
        outer.place(relx=0.5, rely=0.5, anchor="center")

        brand = tk.Frame(outer, bg=Theme.BG)
        brand.pack(pady=(0, 24))

        logo_row = tk.Frame(brand, bg=Theme.BG)
        logo_row.pack()
        tk.Label(logo_row, text="  F  ",
                 font=(Theme.FAMILY, 28, "bold"),
                 bg=Theme.ACCENT, fg="#062b14",
                 padx=6, pady=2).pack(side="left")
        tk.Label(logo_row, text="  FITMASTER",
                 font=(Theme.FAMILY, 26, "bold"),
                 bg=Theme.BG, fg=Theme.TEXT).pack(side="left")

        tk.Label(brand, text="ÇALIŞ     ·     TAKİP ET     ·     DÖNÜŞ",
                 font=(Theme.FAMILY, 8, "bold"),
                 bg=Theme.BG, fg=Theme.ACCENT).pack(pady=(12, 0))

        # Tab switcher
        tabs = tk.Frame(outer, bg=Theme.BG)
        tabs.pack(pady=(0, 16))
        def _tab(label, mode):
            active = (self._auth_mode == mode)
            b = tk.Button(
                tabs, text=label,
                bg=Theme.BG,
                fg=Theme.ACCENT if active else Theme.TEXT_MUTED,
                activebackground=Theme.BG, activeforeground=Theme.ACCENT,
                font=self.f_body_b, bd=0, relief="flat",
                padx=18, pady=8, cursor="hand2",
                command=(self.giris_ekrani if mode == "login" else self.kayit_ekrani),
            )
            b.pack(side="left", padx=6)
            if active:
                tk.Frame(tabs, bg=Theme.ACCENT, height=2, width=60).pack(side="left") if False else None
            return b
        _tab("Giriş Yap", "login")
        _tab("Kayıt Ol",  "register")

        card = self._card(outer, padx=36, pady=30)
        card.pack()
        body = card.inner

        if self._auth_mode == "login":
            self._build_login_form(body)
        else:
            self._build_register_form(body)

        tk.Label(
            outer,
            text="Demo:  admin / 1234   •   Dença · Ata · Beyto · Cem · Furkan · Muhammed  /  1234",
            font=self.f_small, bg=Theme.BG, fg=Theme.TEXT_DIM,
        ).pack(pady=(20, 0))

        self.root.bind("<Return>", lambda e: (self.login() if self._auth_mode == "login" else self.kayit_yap_form()))

    def _build_login_form(self, body):
        tk.Label(body, text="Tekrar hoş geldin",
                 font=self.f_h2, bg=Theme.SURFACE, fg=Theme.TEXT).pack(anchor="w")
        tk.Label(body, text="Fitness yolculuğuna devam etmek için giriş yap",
                 font=self.f_small, bg=Theme.SURFACE, fg=Theme.TEXT_MUTED).pack(anchor="w", pady=(4, 22))

        tk.Label(body, text="KULLANICI ADI", font=self.f_micro,
                 bg=Theme.SURFACE, fg=Theme.TEXT_MUTED).pack(anchor="w", pady=(0, 6))
        self.u_ent = self._entry(body)
        self.u_ent.wrap.pack(fill="x", pady=(0, 16))
        remembered = self.config.get("remember_user", "")
        self.u_ent.insert(0, remembered or "admin")

        # Password + show/hide
        tk.Label(body, text="ŞİFRE", font=self.f_micro,
                 bg=Theme.SURFACE, fg=Theme.TEXT_MUTED).pack(anchor="w", pady=(0, 6))
        pwd_row = tk.Frame(body, bg=Theme.SURFACE)
        pwd_row.pack(fill="x", pady=(0, 14))
        self.p_ent = self._entry(pwd_row, show="●" if not self._show_pwd else None)
        self.p_ent.wrap.pack(side="left", fill="x", expand=True)
        self.p_ent.insert(0, "1234")

        def toggle_pwd():
            self._show_pwd = not self._show_pwd
            self.p_ent.configure(show="" if self._show_pwd else "●")
            eye_btn.configure(text="🙈" if self._show_pwd else "👁")
        eye_btn = tk.Button(
            pwd_row, text="👁", command=toggle_pwd,
            bg=Theme.SURFACE_2, fg=Theme.TEXT,
            activebackground=Theme.DIVIDER, activeforeground=Theme.ACCENT,
            font=self.f_body_b, bd=0, relief="flat",
            padx=12, pady=8, cursor="hand2",
        )
        eye_btn.pack(side="left", padx=(8, 0))
        self._bind_hover(eye_btn, Theme.SURFACE_2, Theme.DIVIDER)

        # Remember me checkbox
        self._remember_var = tk.IntVar(value=1 if remembered else 0)
        rem = tk.Checkbutton(
            body, text="  Beni Hatırla",
            variable=self._remember_var,
            bg=Theme.SURFACE, fg=Theme.TEXT_MUTED,
            activebackground=Theme.SURFACE, activeforeground=Theme.ACCENT,
            selectcolor=Theme.INPUT_BG,
            font=self.f_small, bd=0, cursor="hand2",
        )
        rem.pack(anchor="w", pady=(0, 20))

        self._primary_button(body, "GİRİŞ YAP", self.login).pack(fill="x")

    def _build_register_form(self, body):
        tk.Label(body, text="Hesap Oluştur",
                 font=self.f_h2, bg=Theme.SURFACE, fg=Theme.TEXT).pack(anchor="w")
        tk.Label(body, text="FitMaster topluluğuna katıl",
                 font=self.f_small, bg=Theme.SURFACE, fg=Theme.TEXT_MUTED).pack(anchor="w", pady=(4, 18))

        def field(label, show=None):
            tk.Label(body, text=label, font=self.f_micro,
                     bg=Theme.SURFACE, fg=Theme.TEXT_MUTED).pack(anchor="w", pady=(0, 6))
            ent = self._entry(body, show=show)
            ent.wrap.pack(fill="x", pady=(0, 10))
            return ent

        self.r_ad    = field("AD")
        row = tk.Frame(body, bg=Theme.SURFACE)
        row.pack(fill="x", pady=(0, 10))
        col1 = tk.Frame(row, bg=Theme.SURFACE)
        col1.pack(side="left", fill="x", expand=True, padx=(0, 5))
        col2 = tk.Frame(row, bg=Theme.SURFACE)
        col2.pack(side="left", fill="x", expand=True, padx=(5, 0))

        tk.Label(col1, text="YAŞ", font=self.f_micro,
                 bg=Theme.SURFACE, fg=Theme.TEXT_MUTED).pack(anchor="w", pady=(0, 6))
        self.r_yas = self._entry(col1)
        self.r_yas.wrap.pack(fill="x")

        tk.Label(col2, text="BOY (M)", font=self.f_micro,
                 bg=Theme.SURFACE, fg=Theme.TEXT_MUTED).pack(anchor="w", pady=(0, 6))
        self.r_boy = self._entry(col2)
        self.r_boy.wrap.pack(fill="x")

        row2 = tk.Frame(body, bg=Theme.SURFACE)
        row2.pack(fill="x", pady=(10, 10))
        col3 = tk.Frame(row2, bg=Theme.SURFACE)
        col3.pack(side="left", fill="x", expand=True, padx=(0, 5))
        col4 = tk.Frame(row2, bg=Theme.SURFACE)
        col4.pack(side="left", fill="x", expand=True, padx=(5, 0))
        tk.Label(col3, text="KİLO (KG)", font=self.f_micro,
                 bg=Theme.SURFACE, fg=Theme.TEXT_MUTED).pack(anchor="w", pady=(0, 6))
        self.r_kilo = self._entry(col3)
        self.r_kilo.wrap.pack(fill="x")
        tk.Label(col4, text="HEDEF KİLO", font=self.f_micro,
                 bg=Theme.SURFACE, fg=Theme.TEXT_MUTED).pack(anchor="w", pady=(0, 6))
        self.r_hedef = self._entry(col4)
        self.r_hedef.wrap.pack(fill="x")

        self.r_sifre = field("ŞİFRE", show="●")

        self._primary_button(body, "KAYIT OL", self.kayit_yap_form).pack(fill="x", pady=(8, 0))

    def kayit_yap_form(self):
        try:
            ad    = self.r_ad.get().strip().capitalize()
            yas   = int(self.r_yas.get())
            kilo  = float(self.r_kilo.get())
            boy   = float(self.r_boy.get())
            hedef = float(self.r_hedef.get())
            sifre = self.r_sifre.get().strip()
            if not ad or not sifre:
                messagebox.showwarning("Uyarı", "Lütfen ad ve şifre alanlarını doldur.")
                return
            if self.db.ogrenci_ekle(ad, yas, kilo, boy, hedef):
                try:
                    self.db.cursor.execute("UPDATE sporcular SET sifre=? WHERE ad=?", (sifre, ad))
                    self.db.conn.commit()
                except Exception:
                    pass
                messagebox.showinfo("Başarılı", f"Hoş geldin {ad}! Artık giriş yapabilirsin.")
                self.giris_ekrani()
            else:
                messagebox.showerror("Hata", "Bu isimde sporcu zaten var.")
        except ValueError:
            messagebox.showerror("Hata", "Lütfen sayısal alanlara geçerli sayı gir!")

    def login(self):
        u_raw = self.u_ent.get().strip()
        p = self.p_ent.get()
        u = u_raw.capitalize()

        # Remember me
        if getattr(self, "_remember_var", None) is not None and self._remember_var.get():
            self.config["remember_user"] = u_raw
        else:
            self.config.pop("remember_user", None)
        save_config(self.config)

        if u == "Admin" and p == "1234":
            self.admin_dashboard()
            return

        # DB'den kontrol et (sifre kolonu varsa)
        try:
            row = self.db.cursor.execute("SELECT ad, sifre FROM sporcular WHERE ad=?", (u,)).fetchone()
        except Exception:
            row = None
            if self.db.sporcu_bilgisi_al(u):
                row = (u, "1234")

        if row:
            db_pwd = row[1] if len(row) > 1 and row[1] else "1234"
            if p == db_pwd:
                self.aktif_user = u
                self.sporcu_paneli()
                self._welcome_popup()
                return

        messagebox.showerror("Hata", "Kullanıcı adı veya şifre yanlış!")

    # --------------------------------------------------------
    # Karşılama pop-up (streak + motivasyon)
    # --------------------------------------------------------
    def _welcome_popup(self):
        streak = self._streak_gun_sayisi(self.aktif_user)
        toplam, _ = self.db.antrenman_istatistikleri(self.aktif_user)

        tips = [
            "Bugün küçük bir adım, yarın büyük bir zafer.",
            "Suyu içmeyi unutma — her saat başı bir bardak.",
            "Güçlü olmak bir yaşam tarzıdır.",
            "Antrenmana 10 dk bile olsa başla; gerisi gelir.",
            "Dinlenme de antrenmanın bir parçasıdır.",
        ]
        import random as _r
        tip = _r.choice(tips)

        win = self._modal(f"Hoş geldin {self.aktif_user}", 480, 360)
        head = tk.Frame(win, bg=Theme.SURFACE)
        head.pack(fill="x")
        inner = tk.Frame(head, bg=Theme.SURFACE, padx=28, pady=22)
        inner.pack(fill="x")
        tk.Label(inner, text=f"👋  Hoş geldin, {self.aktif_user}!",
                 font=self.f_h2, bg=Theme.SURFACE, fg=Theme.TEXT).pack(anchor="w")
        tk.Label(inner, text="Bugün de harika bir antrenman günü olsun.",
                 font=self.f_small, bg=Theme.SURFACE, fg=Theme.TEXT_MUTED).pack(anchor="w", pady=(4, 0))
        tk.Frame(win, bg=Theme.DIVIDER, height=1).pack(fill="x")

        body = tk.Frame(win, bg=Theme.BG, padx=28, pady=20)
        body.pack(fill="both", expand=True)

        stats_row = tk.Frame(body, bg=Theme.BG)
        stats_row.pack(fill="x", pady=(0, 14))
        for title, value, color in (
            ("Seri (gün)", str(streak), Theme.ACCENT),
            ("Toplam antrenman", str(toplam), Theme.INFO),
        ):
            mini = tk.Frame(stats_row, bg=Theme.SURFACE,
                            highlightthickness=1, highlightbackground=Theme.DIVIDER)
            mini.pack(side="left", fill="both", expand=True, padx=6)
            pad = tk.Frame(mini, bg=Theme.SURFACE, padx=16, pady=12)
            pad.pack(fill="both", expand=True)
            tk.Label(pad, text=title.upper(), font=self.f_micro,
                     bg=Theme.SURFACE, fg=Theme.TEXT_MUTED).pack(anchor="w")
            tk.Label(pad, text=value, font=self.f_stat,
                     bg=Theme.SURFACE, fg=color).pack(anchor="w", pady=(6, 0))

        tip_card = self._card(body, padx=18, pady=16)
        tip_card.pack(fill="x", pady=(6, 10))
        tk.Label(tip_card.inner, text="💡  Günün ipucu", font=self.f_micro,
                 bg=Theme.SURFACE, fg=Theme.TEXT_MUTED).pack(anchor="w")
        tk.Label(tip_card.inner, text=tip, font=self.f_body,
                 bg=Theme.SURFACE, fg=Theme.TEXT, wraplength=380, justify="left").pack(anchor="w", pady=(6, 0))

        self._primary_button(body, "HAYDİ BAŞLAYALIM", win.destroy).pack(fill="x", pady=(10, 0))

    # ========================================================
    # SPORCU PANELİ
    # ========================================================
    def sporcu_paneli(self):
        self.temizle()
        self.root.unbind("<Return>")
        self.root.geometry("1440x880")
        self.root.configure(bg=Theme.BG)

        self._build_sidebar(role="athlete")

        self.main_frame = tk.Frame(self.root, bg=Theme.BG, padx=36, pady=28)
        self.main_frame.pack(side="right", fill="both", expand=True)

        self.sporcu_dersler()

    def _build_sidebar(self, role):
        sidebar = tk.Frame(self.root, bg=Theme.SIDE_BG, width=260)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        brand = tk.Frame(sidebar, bg=Theme.SIDE_BG)
        brand.pack(fill="x", pady=(28, 20), padx=22)

        # Logo rozeti + marka adı yan yana (premium hissi)
        logo_row = tk.Frame(brand, bg=Theme.SIDE_BG)
        logo_row.pack(anchor="w")
        tk.Label(logo_row, text="  F  ",
                 font=(Theme.FAMILY, 14, "bold"),
                 bg=Theme.ACCENT, fg="#062b14",
                 padx=4, pady=2).pack(side="left")
        tk.Label(logo_row, text="  FITMASTER",
                 font=(Theme.FAMILY, 13, "bold"),
                 bg=Theme.SIDE_BG, fg=Theme.TEXT).pack(side="left")

        tk.Label(brand, text="PREMIUM    ·    2026",
                 font=(Theme.FAMILY, 7, "bold"),
                 bg=Theme.SIDE_BG, fg=Theme.ACCENT).pack(anchor="w", pady=(8, 0))

        # Kullanıcı chip
        chip = tk.Frame(sidebar, bg=Theme.SURFACE)
        chip.pack(fill="x", padx=16, pady=(4, 18))
        inner = tk.Frame(chip, bg=Theme.SURFACE, padx=14, pady=12)
        inner.pack(fill="x")

        if role == "athlete":
            initial = (self.aktif_user or "?")[0].upper()
            tk.Label(inner, text=initial, width=3, height=1,
                     font=(Theme.FAMILY, 12, "bold"),
                     bg=Theme.ACCENT_SOFT, fg=Theme.ACCENT).pack(side="left", padx=(0, 10))
            info = tk.Frame(inner, bg=Theme.SURFACE)
            info.pack(side="left", fill="x", expand=True)
            tk.Label(info, text=self.aktif_user, font=self.f_body_b,
                     bg=Theme.SURFACE, fg=Theme.TEXT).pack(anchor="w")
            tk.Label(info, text="Sporcu · Aktif", font=self.f_micro,
                     bg=Theme.SURFACE, fg=Theme.ACCENT).pack(anchor="w")
        else:
            tk.Label(inner, text="⚙", font=(Theme.FAMILY, 16, "bold"),
                     bg=Theme.ACCENT_SOFT, fg=Theme.ACCENT, width=3).pack(side="left", padx=(0, 10))
            info = tk.Frame(inner, bg=Theme.SURFACE)
            info.pack(side="left", fill="x", expand=True)
            tk.Label(info, text="Yönetici", font=self.f_body_b,
                     bg=Theme.SURFACE, fg=Theme.TEXT).pack(anchor="w")
            tk.Label(info, text="Sistem · Çevrimiçi", font=self.f_micro,
                     bg=Theme.SURFACE, fg=Theme.ACCENT).pack(anchor="w")

        tk.Label(sidebar, text="MENÜ",
                 font=self.f_micro, bg=Theme.SIDE_BG, fg=Theme.TEXT_DIM).pack(anchor="w", padx=26, pady=(6, 6))

        if role == "athlete":
            items = [
                ("Dersler",             "🏋",  self.sporcu_dersler),
                ("İlerleme",            "📊",  self.sporcu_ilerleme),
                ("Antrenman Geçmişi",   "⏱",  self.antrenman_gecmisi_goruntule),
                ("Hedefler",            "🎯",  self.hedefler_ekrani),
                ("Beslenme",            "🍽",  self.beslenme_ekrani),
                ("Başarılar",           "🏆",  self.rozetler_ekrani),
                ("Şikayet",             "⚠",  self.sikayet_penceresi),
            ]
        else:
            items = [
                ("Panel",               "📊",  self.admin_ozet),
                ("Sporcular",           "👥",  self.admin_sporcular),
                ("Dersler",             "📚",  self.admin_dersler),
                ("Şikayetler",          "📢",  self.admin_sikayetler),
                ("Sporcu Ekle",         "➕",  self.admin_ekleme),
            ]

        for label, icon, cmd in items:
            self._nav_item(sidebar, label, icon, cmd)

        tk.Frame(sidebar, bg=Theme.SIDE_BG).pack(expand=True, fill="both")
        tk.Frame(sidebar, bg=Theme.DIVIDER, height=1).pack(fill="x", padx=16, pady=10)
        logout = tk.Button(
            sidebar, text="⎋   Çıkış",
            command=self.giris_ekrani,
            bg=Theme.SIDE_BG, fg=Theme.DANGER,
            activebackground=Theme.SIDE_HOVER, activeforeground=Theme.DANGER,
            font=self.f_body_b, bd=0, relief="flat", anchor="w",
            padx=22, pady=12, cursor="hand2",
        )
        logout.pack(fill="x", padx=10, pady=(0, 22))
        self._bind_hover(logout, Theme.SIDE_BG, Theme.SIDE_HOVER)

    def _nav_item(self, sidebar, label, icon, command):
        container = tk.Frame(sidebar, bg=Theme.SIDE_BG)
        container.pack(fill="x", padx=12, pady=2)

        # Sol accent bar (aktif durumda parlar)
        bar = tk.Frame(container, bg=Theme.SIDE_BG, width=3)
        bar.pack(side="left", fill="y")

        btn = tk.Button(
            container, text=f"   {icon}     {label}",
            bg=Theme.SIDE_ITEM, fg=Theme.TEXT_MUTED,
            activebackground=Theme.SIDE_HOVER, activeforeground=Theme.TEXT,
            font=self.f_body, bd=0, relief="flat", anchor="w",
            padx=16, pady=12, cursor="hand2",
        )
        btn.pack(side="left", fill="x", expand=True, padx=(2, 0))

        def wrapped():
            self._set_active_nav(label)
            command()
        btn.configure(command=wrapped)

        def on_enter(_):
            if self._active_nav != label:
                btn.configure(bg=Theme.SIDE_HOVER, fg=Theme.TEXT)
        def on_leave(_):
            if self._active_nav != label:
                btn.configure(bg=Theme.SIDE_ITEM, fg=Theme.TEXT_MUTED)
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        self._nav_buttons[label] = (btn, bar, container)

    def _set_active_nav(self, label):
        self._active_nav = label
        for name, entry in self._nav_buttons.items():
            if len(entry) == 3:
                btn, bar, container = entry
            else:
                btn, bar = entry
                container = None
            if name == label:
                # Aktif: accent glow background + parlak sol bar
                btn.configure(bg=Theme.SIDE_ACTIVE, fg=Theme.ACCENT_GLOW, font=self.f_body_b)
                bar.configure(bg=Theme.ACCENT_GLOW)
                if container is not None:
                    container.configure(bg=Theme.SIDE_ACTIVE)
            else:
                btn.configure(bg=Theme.SIDE_ITEM, fg=Theme.TEXT_MUTED, font=self.f_body)
                bar.configure(bg=Theme.SIDE_BG)
                if container is not None:
                    container.configure(bg=Theme.SIDE_BG)

    # --------------------------------------------------------
    # Dersler (sporcu) + ARAMA + FİLTRE
    # --------------------------------------------------------
    def sporcu_dersler(self):
        self.temizle_main()
        self._set_active_nav("Dersler")

        self._section_title(
            self.main_frame, "Mevcut Dersler",
            subtitle="Bir ders seç ve bugün kalori yakmaya başla",
            emoji="🏋",
        )

        # Arama + Filtre barı
        filter_bar = tk.Frame(self.main_frame, bg=Theme.BG)
        filter_bar.pack(fill="x", pady=(0, 16))

        tk.Label(filter_bar, text="🔍", font=(Theme.FAMILY, 14),
                 bg=Theme.BG, fg=Theme.TEXT_MUTED).pack(side="left", padx=(0, 8))
        self._ders_arama = self._entry(filter_bar)
        self._ders_arama.wrap.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self._ders_arama.bind("<KeyRelease>", lambda e: self._render_ders_cards())

        tk.Label(filter_bar, text="Kategori:", font=self.f_small,
                 bg=Theme.BG, fg=Theme.TEXT_MUTED).pack(side="left", padx=(6, 8))
        self._ders_kat = tk.StringVar(value="Tümü")
        kategori_combo = ttk.Combobox(
            filter_bar, textvariable=self._ders_kat,
            values=["Tümü", "Güç", "Kardiyo", "Esneme", "Core", "Antrenman"],
            state="readonly", width=14, style="Fit.TCombobox",
        )
        kategori_combo.pack(side="left")
        kategori_combo.bind("<<ComboboxSelected>>", lambda e: self._render_ders_cards())

        # Scroll alanı
        wrap = tk.Frame(self.main_frame, bg=Theme.BG)
        wrap.pack(fill="both", expand=True)
        self._ders_canvas = tk.Canvas(wrap, bg=Theme.BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(wrap, orient="vertical",
                                  command=self._ders_canvas.yview, style="Fit.Vertical.TScrollbar")
        self._ders_scroll_frame = tk.Frame(self._ders_canvas, bg=Theme.BG)
        self._ders_scroll_frame.bind("<Configure>",
            lambda e: self._ders_canvas.configure(scrollregion=self._ders_canvas.bbox("all")))
        self._ders_canvas.create_window((0, 0), window=self._ders_scroll_frame, anchor="nw")
        self._ders_canvas.configure(yscrollcommand=scrollbar.set)
        self._ders_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self._bind_mousewheel(self._ders_canvas)

        self._render_ders_cards()

    def _render_ders_cards(self):
        for w in self._ders_scroll_frame.winfo_children():
            w.destroy()

        arama = self._ders_arama.get().strip().lower()
        kategori = self._ders_kat.get()

        dersler = self.db.tum_dersler()
        filtered = []
        for d in dersler:
            ad = (d[1] or "")
            hoca = (d[2] or "")
            kat, _ = ders_kategorisi(ad)
            if arama and arama not in ad.lower() and arama not in hoca.lower():
                continue
            if kategori != "Tümü" and kat != kategori:
                continue
            filtered.append(d)

        if not filtered:
            tk.Label(self._ders_scroll_frame,
                     text="Arama kriterlerine uyan ders bulunamadı.",
                     font=self.f_body, bg=Theme.BG, fg=Theme.TEXT_MUTED).grid(row=0, column=0, padx=10, pady=30)
            return

        for idx, ders in enumerate(filtered):
            row, col = divmod(idx, 3)
            self._build_ders_kartı(self._ders_scroll_frame, ders, row, col)

        for i in range(3):
            self._ders_scroll_frame.grid_columnconfigure(i, weight=1)

    def _build_ders_kartı(self, parent, ders, row, col):
        kat_ad, kat_renk = ders_kategorisi(ders[1])
        card = tk.Frame(parent, bg=Theme.SURFACE,
                        highlightthickness=1, highlightbackground=Theme.DIVIDER,
                        width=320, height=220)
        card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        card.grid_propagate(False)

        pad = tk.Frame(card, bg=Theme.SURFACE, padx=20, pady=18)
        pad.pack(fill="both", expand=True)

        top = tk.Frame(pad, bg=Theme.SURFACE)
        top.pack(fill="x")
        tk.Label(top, text=f" {kat_ad.upper()} ", font=(Theme.FAMILY, 7, "bold"),
                 bg=kat_renk, fg="#051a0a" if kat_renk == Theme.ACCENT else "white",
                 padx=8, pady=3).pack(side="left")
        tk.Label(top, text=f"★ {ders[6]}", font=self.f_body_b,
                 bg=Theme.SURFACE, fg=Theme.WARN).pack(side="right")

        tk.Label(pad, text=ders[1], font=self.f_h2,
                 bg=Theme.SURFACE, fg=Theme.TEXT,
                 wraplength=270, justify="left", anchor="w").pack(anchor="w", pady=(12, 4), fill="x")

        info = tk.Frame(pad, bg=Theme.SURFACE)
        info.pack(fill="x", pady=(2, 10))

        def _info_row(p, icon, text):
            r = tk.Frame(p, bg=Theme.SURFACE)
            r.pack(fill="x", pady=1)
            tk.Label(r, text=icon, font=self.f_small,
                     bg=Theme.SURFACE, fg=Theme.ACCENT, width=2).pack(side="left")
            tk.Label(r, text=text, font=self.f_small,
                     bg=Theme.SURFACE, fg=Theme.TEXT_MUTED).pack(side="left")

        _info_row(info, "👤", ders[2])
        _info_row(info, "📅", f"{ders[3]}  ·  {ders[4]}")
        _info_row(info, "👥", f"{ders[5]}/20 kayıtlı")

        self._primary_button(pad, "KAYIT OL  →",
                             lambda d=ders: self.kayit_yap(d[1])).pack(fill="x", pady=(8, 0))

    def kayit_yap(self, ders_adi):
        self.db.derse_kayit_et(self.aktif_user, ders_adi, kalori_yakilan=150)
        messagebox.showinfo("Başarılı", f"“{ders_adi}” dersine kayıt oldun.\n\n+150 kcal yakıldı.")
        self.sporcu_dersler()

    # --------------------------------------------------------
    # İlerleme — BMI, grafik, özet, CSV
    # --------------------------------------------------------
    def sporcu_ilerleme(self):
        self.temizle_main()
        self._set_active_nav("İlerleme")

        sporcu = self.db.sporcu_bilgisi_al(self.aktif_user)
        if not sporcu:
            tk.Label(self.main_frame, text="Sporcu bilgisi bulunamadı.",
                     bg=Theme.BG, fg=Theme.TEXT).pack()
            return

        self._section_title(
            self.main_frame, "Kilo İlerlemesi",
            subtitle="Hedef kilona olan yolculuğunu takip et",
            emoji="📊",
        )

        current = sporcu[3]
        target  = sporcu[5]
        remaining = current - target
        boy = sporcu[4]
        bmi, bmi_kat, bmi_renk = bmi_degerlendirme(current, boy)

        # Stat kartları
        stats_frame = tk.Frame(self.main_frame, bg=Theme.BG)
        stats_frame.pack(fill="x", pady=(0, 22))
        self.stat_card_large(stats_frame, "Mevcut Kilo", f"{current:.1f} kg", Theme.INFO,   icon="⚖")
        self.stat_card_large(stats_frame, "Hedef Kilo",  f"{target:.1f} kg",  Theme.ACCENT, icon="🎯")
        self.stat_card_large(stats_frame, "Kalan",       f"{remaining:+.1f} kg", Theme.WARN, icon="🔥")
        if bmi:
            self.stat_card_large(stats_frame, f"BMI ({bmi_kat})", f"{bmi:.1f}", bmi_renk, icon="🧬")

        # Hedefe ilerleme
        kilo_verisi = self.db.kilo_takibi_getir(self.aktif_user)
        if kilo_verisi:
            start = kilo_verisi[0][0]
            total_gap = abs(start - target) or 1
            progress_pct = max(0, min(100, int((abs(start - current) / total_gap) * 100)))
        else:
            progress_pct = 0

        pcard = self._card(self.main_frame, padx=24, pady=20)
        pcard.pack(fill="x", pady=(0, 18))
        row = tk.Frame(pcard.inner, bg=Theme.SURFACE)
        row.pack(fill="x")
        tk.Label(row, text="Hedefe İlerleme", font=self.f_h3,
                 bg=Theme.SURFACE, fg=Theme.TEXT).pack(side="left")
        tk.Label(row, text=f"%{progress_pct}", font=self.f_h3,
                 bg=Theme.SURFACE, fg=Theme.ACCENT).pack(side="right")
        ttk.Progressbar(pcard.inner, length=400, mode="determinate",
                        value=progress_pct, maximum=100,
                        style="Fit.Horizontal.TProgressbar").pack(fill="x", pady=(10, 0))

        # Grafik (matplotlib varsa)
        if HAS_MPL and kilo_verisi and len(kilo_verisi) >= 2:
            chart_card = self._card(self.main_frame, padx=18, pady=14)
            chart_card.pack(fill="x", pady=(0, 18))
            tk.Label(chart_card.inner, text="Kilo Trendi",
                     font=self.f_h3, bg=Theme.SURFACE, fg=Theme.TEXT).pack(anchor="w")
            self._embed_kilo_grafigi(chart_card.inner, kilo_verisi, target)

        # Başlık + butonlar
        head = tk.Frame(self.main_frame, bg=Theme.BG)
        head.pack(fill="x", pady=(0, 10))
        tk.Label(head, text="Kilo Geçmişi · Son 30 Gün",
                 font=self.f_h3, bg=Theme.BG, fg=Theme.TEXT).pack(side="left")
        self._ghost_button(head, "⤓  CSV",
                           lambda: self._csv_export("kilo_gecmisi",
                                                    ["kilo_kg", "tarih"],
                                                    [(k[0], k[1]) for k in kilo_verisi])).pack(side="right", padx=(6, 0))
        self._primary_button(head, "+  Kilo Ekle", self.kilo_guncelle_dialog).pack(side="right")

        table_card = self._card(self.main_frame, padx=0, pady=0)
        table_card.pack(fill="both", expand=True)

        if kilo_verisi:
            tree = ttk.Treeview(table_card.inner, columns=("kilo", "tarih"),
                                show="headings", height=8, style="Fit.Treeview")
            tree.heading("kilo", text="KİLO (KG)")
            tree.heading("tarih", text="TARİH")
            tree.column("kilo", width=200, anchor="w")
            tree.column("tarih", width=300, anchor="w")
            for k in reversed(kilo_verisi):
                tree.insert("", "end", values=(f"{k[0]:.1f}", k[1]))
            tree.pack(fill="both", expand=True, padx=2, pady=2)
        else:
            tk.Label(table_card.inner, text="Henüz kilo girişi yok — ilkini yukarıdan ekle.",
                     bg=Theme.SURFACE, fg=Theme.TEXT_MUTED, font=self.f_body, pady=26).pack()

    def _embed_kilo_grafigi(self, parent, kilo_verisi, target):
        fig = Figure(figsize=(7, 2.6), dpi=100, facecolor=Theme.SURFACE)
        ax = fig.add_subplot(111)
        ax.set_facecolor(Theme.SURFACE)
        for spine in ax.spines.values():
            spine.set_color(Theme.DIVIDER)
        ax.tick_params(colors=Theme.TEXT_MUTED, labelsize=8)
        xs = list(range(len(kilo_verisi)))
        ys = [k[0] for k in kilo_verisi]
        ax.plot(xs, ys, color=Theme.ACCENT, linewidth=2.2, marker="o", markersize=4)
        ax.fill_between(xs, ys, min(ys)-1, color=Theme.ACCENT, alpha=0.12)
        ax.axhline(target, color=Theme.WARN, linestyle="--", linewidth=1.2, alpha=0.7)
        ax.set_xticks(xs[::max(1, len(xs)//6)])
        ax.set_xticklabels([kilo_verisi[i][1][:5] for i in xs[::max(1, len(xs)//6)]], rotation=0)
        ax.grid(color=Theme.DIVIDER, linestyle="--", linewidth=0.5, alpha=0.5)
        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.get_tk_widget().configure(bg=Theme.SURFACE, highlightthickness=0)
        canvas.get_tk_widget().pack(fill="x", pady=(8, 0))
        canvas.draw()

    def kilo_guncelle_dialog(self):
        win = self._modal("Kilo Ekle", 460, 340)
        self._modal_header(win, "Yeni Kilo Gir", "Tartıl ve mevcut kilonu güncelle")

        body = tk.Frame(win, bg=Theme.BG, padx=28, pady=22)
        body.pack(fill="both", expand=True)

        tk.Label(body, text="YENİ KİLO (KG)", font=self.f_micro,
                 bg=Theme.BG, fg=Theme.TEXT_MUTED).pack(anchor="w", pady=(0, 6))
        kilo_ent = self._entry(body)
        kilo_ent.wrap.pack(fill="x", pady=(0, 14))
        kilo_ent.focus()

        sporcu = self.db.sporcu_bilgisi_al(self.aktif_user)
        if sporcu:
            tk.Label(body,
                     text=f"Mevcut: {sporcu[3]:.1f} kg   •   Hedef: {sporcu[5]:.1f} kg",
                     font=self.f_small, bg=Theme.BG, fg=Theme.TEXT_MUTED).pack(anchor="w", pady=(0, 22))

        btn_row = tk.Frame(body, bg=Theme.BG)
        btn_row.pack(fill="x")

        def guncelle():
            try:
                yeni_kilo = float(kilo_ent.get())
                if yeni_kilo < 30 or yeni_kilo > 200:
                    messagebox.showwarning("Uyarı", "Lütfen 30-200 kg arasında bir değer gir!")
                    return
                self.db.kilo_guncelle(self.aktif_user, yeni_kilo)
                messagebox.showinfo("Başarılı", f"Kilon {yeni_kilo:.1f} kg olarak güncellendi.")
                win.destroy()
                self.sporcu_ilerleme()
            except ValueError:
                messagebox.showerror("Hata", "Lütfen geçerli bir sayı gir!")

        self._primary_button(btn_row, "KAYDET", guncelle).pack(side="left", padx=(0, 10))
        self._secondary_button(btn_row, "İptal", win.destroy).pack(side="left")

    # --------------------------------------------------------
    # Antrenman Geçmişi + haftalık/aylık özet + CSV
    # --------------------------------------------------------
    def antrenman_gecmisi_goruntule(self):
        self.temizle_main()
        self._set_active_nav("Antrenman Geçmişi")

        self._section_title(
            self.main_frame, "Antrenman Geçmişi",
            subtitle="Tamamladığın tüm seanslar",
            emoji="⏱",
        )

        toplam, toplam_kalori = self.db.antrenman_istatistikleri(self.aktif_user)
        gecmis = self.db.antrenman_gecmisi(self.aktif_user, gun_sayisi=365)

        hafta_sayi, hafta_kcal = self._donem_ozet(gecmis, 7)
        ay_sayi, ay_kcal = self._donem_ozet(gecmis, 30)
        streak = self._streak_gun_sayisi(self.aktif_user)

        stats = tk.Frame(self.main_frame, bg=Theme.BG)
        stats.pack(fill="x", pady=(0, 22))
        self.stat_card_large(stats, "Toplam Antrenman", str(toplam),            Theme.INFO,   icon="💪")
        self.stat_card_large(stats, "Yakılan Kalori",   f"{toplam_kalori} kcal", Theme.DANGER, icon="🔥")
        self.stat_card_large(stats, "Seri (gün)",       str(streak),             Theme.ACCENT, icon="🔗")

        # Haftalık / aylık
        period = tk.Frame(self.main_frame, bg=Theme.BG)
        period.pack(fill="x", pady=(0, 22))
        self.stat_card_large(period, "Bu hafta", f"{hafta_sayi} seans · {hafta_kcal} kcal", Theme.ACCENT, icon="📆")
        self.stat_card_large(period, "Bu ay",    f"{ay_sayi} seans · {ay_kcal} kcal",       Theme.INFO,   icon="🗓")

        head = tk.Frame(self.main_frame, bg=Theme.BG)
        head.pack(fill="x", pady=(8, 10))
        tk.Label(head, text="Son Seanslar",
                 font=self.f_h3, bg=Theme.BG, fg=Theme.TEXT).pack(side="left")
        self._ghost_button(head, "⤓  CSV",
                           lambda: self._csv_export("antrenman_gecmisi",
                                                    ["ders", "tarih", "kalori"],
                                                    [(g[2], g[3], g[4]) for g in gecmis])).pack(side="right")

        table_card = self._card(self.main_frame, padx=0, pady=0)
        table_card.pack(fill="both", expand=True)

        if gecmis:
            tree = ttk.Treeview(table_card.inner, columns=("ders", "tarih", "kalori"),
                                show="headings", height=12, style="Fit.Treeview")
            tree.heading("ders", text="DERS")
            tree.heading("tarih", text="TARİH & SAAT")
            tree.heading("kalori", text="KALORİ")
            tree.column("ders", width=280, anchor="w")
            tree.column("tarih", width=280, anchor="w")
            tree.column("kalori", width=160, anchor="w")
            for g in gecmis:
                tree.insert("", "end", values=(g[2], g[3], f"{g[4]} kcal"))
            tree.pack(fill="both", expand=True, padx=2, pady=2)
        else:
            tk.Label(table_card.inner, text="Henüz antrenman kaydı yok.",
                     bg=Theme.SURFACE, fg=Theme.TEXT_MUTED, font=self.f_body, pady=26).pack()

    def _donem_ozet(self, gecmis, gun):
        bugun = datetime.now().date()
        sayi, kcal = 0, 0
        for g in gecmis:
            d = parse_tarih(g[3])
            if d and (bugun - d).days <= gun:
                sayi += 1
                kcal += g[4] or 0
        return sayi, kcal

    def _streak_gun_sayisi(self, sporcu_ad):
        """Bugünden geriye doğru ardışık antrenman günü sayısı."""
        try:
            rows = self.db.cursor.execute(
                "SELECT tarih FROM kayitlar WHERE sporcu_ad=?", (sporcu_ad,)
            ).fetchall()
        except Exception:
            return 0
        gunler = set()
        for r in rows:
            d = parse_tarih(r[0])
            if d:
                gunler.add(d)
        if not gunler:
            return 0
        streak = 0
        cur = datetime.now().date()
        while cur in gunler:
            streak += 1
            cur -= timedelta(days=1)
        # Bugün yoksa dünden itibaren
        if streak == 0:
            cur = datetime.now().date() - timedelta(days=1)
            while cur in gunler:
                streak += 1
                cur -= timedelta(days=1)
        return streak

    # --------------------------------------------------------
    # Hedefler
    # --------------------------------------------------------
    def hedefler_ekrani(self):
        self.temizle_main()
        self._set_active_nav("Hedefler")

        self._section_title(
            self.main_frame, "Hedefler",
            subtitle="Hedef belirle, ilerlemeni takip et, tutarlı ol",
            emoji="🎯",
        )

        btn_frame = tk.Frame(self.main_frame, bg=Theme.BG)
        btn_frame.pack(fill="x", pady=(0, 18))
        self._primary_button(btn_frame, "+  YENİ HEDEF", self.hedef_ekle_dialog).pack(side="left")

        hedefler = self.db.hedef_listesi(self.aktif_user)

        if not hedefler:
            empty = self._card(self.main_frame, padx=40, pady=40)
            empty.pack(fill="x")
            tk.Label(empty.inner, text="🎯", font=(Theme.FAMILY, 32),
                     bg=Theme.SURFACE, fg=Theme.ACCENT).pack()
            tk.Label(empty.inner, text="Henüz hedef yok",
                     font=self.f_h2, bg=Theme.SURFACE, fg=Theme.TEXT).pack(pady=(6, 4))
            tk.Label(empty.inner, text="Yukarıdan ilk hedefini oluştur ve takibe başla.",
                     font=self.f_body, bg=Theme.SURFACE, fg=Theme.TEXT_MUTED).pack()
            return

        for h in hedefler:
            card = self._card(self.main_frame, padx=22, pady=18)
            card.pack(fill="x", pady=8)
            body = card.inner

            top = tk.Frame(body, bg=Theme.SURFACE)
            top.pack(fill="x")
            tk.Label(top, text=h[2], font=self.f_h2,
                     bg=Theme.SURFACE, fg=Theme.TEXT).pack(side="left", anchor="w")
            tk.Label(top, text=f"%{h[4]}", font=self.f_h2,
                     bg=Theme.SURFACE, fg=Theme.ACCENT).pack(side="right")

            tk.Label(body, text=f"Hedef Tarihi: {h[3]}", font=self.f_small,
                     bg=Theme.SURFACE, fg=Theme.TEXT_MUTED).pack(anchor="w", pady=(4, 12))

            ttk.Progressbar(body, length=400, mode="determinate",
                            value=h[4], maximum=100,
                            style="Fit.Horizontal.TProgressbar").pack(fill="x")

            footer = tk.Frame(body, bg=Theme.SURFACE)
            footer.pack(fill="x", pady=(14, 0))
            self._secondary_button(footer, "↻  İlerlemeyi Güncelle",
                                   lambda hid=h[0]: self.hedef_guncelle_dialog(hid)).pack(side="right")

    def hedef_ekle_dialog(self):
        win = self._modal("Yeni Hedef", 520, 400)
        self._modal_header(win, "Yeni Hedef Oluştur",
                           "Neyi hedeflediğini ve hedef tarihini belirle")

        form = tk.Frame(win, bg=Theme.BG, padx=28, pady=22)
        form.pack(fill="both", expand=True)

        tk.Label(form, text="HEDEF BAŞLIĞI", font=self.f_micro,
                 bg=Theme.BG, fg=Theme.TEXT_MUTED).pack(anchor="w", pady=(0, 6))
        baslik_ent = self._entry(form)
        baslik_ent.wrap.pack(fill="x", pady=(0, 16))
        baslik_ent.focus()

        tk.Label(form, text="HEDEF TARİHİ  (GG/AA/YYYY)", font=self.f_micro,
                 bg=Theme.BG, fg=Theme.TEXT_MUTED).pack(anchor="w", pady=(0, 6))
        tarih_ent = self._entry(form)
        tarih_ent.wrap.pack(fill="x", pady=(0, 24))

        btn_frame = tk.Frame(form, bg=Theme.BG)
        btn_frame.pack(fill="x")

        def ekle():
            baslik = baslik_ent.get().strip()
            tarih = tarih_ent.get().strip()
            if not baslik or not tarih:
                messagebox.showwarning("Uyarı", "Lütfen tüm alanları doldur.")
                return
            self.db.hedef_ekle(self.aktif_user, baslik, tarih)
            messagebox.showinfo("Başarılı", "Hedef başarıyla eklendi.")
            win.destroy()
            self.hedefler_ekrani()

        self._primary_button(btn_frame, "HEDEF OLUŞTUR", ekle).pack(side="left", padx=(0, 10))
        self._secondary_button(btn_frame, "İptal", win.destroy).pack(side="left")

    def hedef_guncelle_dialog(self, hedef_id):
        win = self._modal("İlerleme Güncelle", 460, 380)
        self._modal_header(win, "İlerleme Güncelle", "Hedefinin ne kadarını tamamladın?")

        form = tk.Frame(win, bg=Theme.BG, padx=28, pady=22)
        form.pack(fill="both", expand=True)

        tk.Label(form, text="TAMAMLAMA (%)", font=self.f_micro,
                 bg=Theme.BG, fg=Theme.TEXT_MUTED).pack(anchor="w", pady=(0, 10))

        ilerleme_var = tk.IntVar(value=0)
        slider = tk.Scale(form, from_=0, to=100, orient="horizontal",
                          bg=Theme.BG, fg=Theme.TEXT,
                          troughcolor=Theme.INPUT_BG, activebackground=Theme.ACCENT,
                          highlightthickness=0, bd=0, length=300,
                          variable=ilerleme_var, sliderrelief="flat",
                          sliderlength=22, showvalue=0)
        slider.pack(fill="x", pady=(0, 12))

        perce_label = tk.Label(form, text="%0", font=self.f_stat,
                               bg=Theme.BG, fg=Theme.ACCENT)
        perce_label.pack(pady=(6, 18))

        def update_label(_):
            perce_label.config(text=f"%{ilerleme_var.get()}")
        slider.config(command=update_label)

        btn_frame = tk.Frame(form, bg=Theme.BG)
        btn_frame.pack(fill="x", pady=(6, 0))

        def guncelle():
            ilerleme = ilerleme_var.get()
            self.db.hedef_guncelle(hedef_id, ilerleme)
            messagebox.showinfo("Başarılı", f"Hedef %{ilerleme} olarak güncellendi.")
            win.destroy()
            self.hedefler_ekrani()

        self._primary_button(btn_frame, "KAYDET", guncelle).pack(side="left", padx=(0, 10))
        self._secondary_button(btn_frame, "İptal", win.destroy).pack(side="left")

    # --------------------------------------------------------
    # Beslenme + özel günlük hedef + grafik + CSV
    # --------------------------------------------------------
    def _daily_target(self):
        users = self.config.setdefault("users", {})
        u = users.setdefault(self.aktif_user or "_", {})
        return int(u.get("daily_calorie_target", 2000))

    def _set_daily_target(self, value):
        users = self.config.setdefault("users", {})
        users.setdefault(self.aktif_user or "_", {})["daily_calorie_target"] = int(value)
        save_config(self.config)

    def beslenme_ekrani(self):
        self.temizle_main()
        self._set_active_nav("Beslenme")

        self._section_title(
            self.main_frame, "Beslenme Günlüğü",
            subtitle="Öğünleri kaydet, kalorini takip et, planda kal",
            emoji="🍽",
        )

        action = tk.Frame(self.main_frame, bg=Theme.BG)
        action.pack(fill="x", pady=(0, 18))
        self._primary_button(action, "+  ÖĞÜN EKLE", self.ogunu_ekle_dialog).pack(side="left")
        self._ghost_button(action, "⚙  Günlük Hedef", self._hedef_kalori_dialog).pack(side="left", padx=(8, 0))

        ogunler = self.db.gunluk_beslenme(self.aktif_user)
        toplam_kalori = sum([o[3] for o in ogunler])
        target = self._daily_target()
        remaining_cals = max(0, target - toplam_kalori)
        oran = min(100, int((toplam_kalori / target) * 100)) if target else 0

        stat = tk.Frame(self.main_frame, bg=Theme.BG)
        stat.pack(fill="x", pady=(0, 18))
        self.stat_card_large(stat, "Bugünün Alımı", f"{toplam_kalori} kcal", Theme.ACCENT, icon="🍽")
        self.stat_card_large(stat, "Öğün Sayısı",   str(len(ogunler)),       Theme.INFO,   icon="📝")
        self.stat_card_large(stat, f"Kalan ({target})", f"{remaining_cals} kcal", Theme.WARN, icon="⚡")

        # Günlük hedef ilerleme
        pcard = self._card(self.main_frame, padx=24, pady=18)
        pcard.pack(fill="x", pady=(0, 18))
        row = tk.Frame(pcard.inner, bg=Theme.SURFACE)
        row.pack(fill="x")
        tk.Label(row, text=f"Günlük Hedef · {target} kcal", font=self.f_h3,
                 bg=Theme.SURFACE, fg=Theme.TEXT).pack(side="left")
        tk.Label(row, text=f"%{oran}", font=self.f_h3,
                 bg=Theme.SURFACE, fg=Theme.ACCENT).pack(side="right")
        ttk.Progressbar(pcard.inner, length=400, mode="determinate",
                        value=oran, maximum=100,
                        style="Fit.Horizontal.TProgressbar").pack(fill="x", pady=(10, 0))

        # Haftalık kalori grafiği
        if HAS_MPL:
            chart_card = self._card(self.main_frame, padx=18, pady=14)
            chart_card.pack(fill="x", pady=(0, 18))
            tk.Label(chart_card.inner, text="Son 7 Gün Kalori Alımı",
                     font=self.f_h3, bg=Theme.SURFACE, fg=Theme.TEXT).pack(anchor="w")
            self._embed_haftalik_kalori(chart_card.inner)

        # Liste başlık
        head = tk.Frame(self.main_frame, bg=Theme.BG)
        head.pack(fill="x", pady=(0, 10))
        tk.Label(head, text="Bugünün Öğünleri",
                 font=self.f_h3, bg=Theme.BG, fg=Theme.TEXT).pack(side="left")
        self._ghost_button(head, "⤓  CSV",
                           lambda: self._csv_export("bugun_ogunler",
                                                    ["ogun", "kalori", "saat"],
                                                    [(o[2], o[3], o[4]) for o in ogunler])).pack(side="right")

        table_card = self._card(self.main_frame, padx=0, pady=0)
        table_card.pack(fill="both", expand=True)
        if ogunler:
            tree = ttk.Treeview(table_card.inner, columns=("meal", "kalori", "saat"),
                                show="headings", height=8, style="Fit.Treeview")
            tree.heading("meal", text="ÖĞÜN")
            tree.heading("kalori", text="KALORİ")
            tree.heading("saat", text="SAAT")
            tree.column("meal", width=240, anchor="w")
            tree.column("kalori", width=180, anchor="w")
            tree.column("saat", width=240, anchor="w")
            for o in ogunler:
                tree.insert("", "end", values=(o[2], f"{o[3]} kcal", o[4]))
            tree.pack(fill="both", expand=True, padx=2, pady=2)
        else:
            tk.Label(table_card.inner, text="Bugün henüz öğün kaydı yok — “Öğün Ekle” ile başla.",
                     bg=Theme.SURFACE, fg=Theme.TEXT_MUTED, font=self.f_body, pady=26).pack()

    def _embed_haftalik_kalori(self, parent):
        try:
            rows = self.db.cursor.execute(
                "SELECT kalori, tarih FROM beslenme WHERE sporcu_ad=?",
                (self.aktif_user,),
            ).fetchall()
        except Exception:
            rows = []

        bugun = datetime.now().date()
        gunluk = {bugun - timedelta(days=i): 0 for i in range(6, -1, -1)}
        for kcal, t in rows:
            d = parse_tarih(t)
            if d and d in gunluk:
                gunluk[d] += kcal or 0

        labels = [d.strftime("%d/%m") for d in gunluk.keys()]
        values = list(gunluk.values())

        fig = Figure(figsize=(7, 2.4), dpi=100, facecolor=Theme.SURFACE)
        ax = fig.add_subplot(111)
        ax.set_facecolor(Theme.SURFACE)
        for spine in ax.spines.values():
            spine.set_color(Theme.DIVIDER)
        ax.tick_params(colors=Theme.TEXT_MUTED, labelsize=8)
        bars = ax.bar(labels, values, color=Theme.ACCENT, alpha=0.85)
        target = self._daily_target()
        ax.axhline(target, color=Theme.WARN, linestyle="--", linewidth=1.2, alpha=0.7)
        for b, v in zip(bars, values):
            if v:
                ax.text(b.get_x() + b.get_width()/2, v + 20, str(v),
                        ha="center", color=Theme.TEXT_MUTED, fontsize=8)
        ax.grid(color=Theme.DIVIDER, linestyle="--", linewidth=0.5, alpha=0.5, axis="y")
        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.get_tk_widget().configure(bg=Theme.SURFACE, highlightthickness=0)
        canvas.get_tk_widget().pack(fill="x", pady=(8, 0))
        canvas.draw()

    def _hedef_kalori_dialog(self):
        win = self._modal("Günlük Hedef", 420, 280)
        self._modal_header(win, "Günlük Kalori Hedefi", "Beslenme hedefinizi güncelleyin")

        body = tk.Frame(win, bg=Theme.BG, padx=28, pady=22)
        body.pack(fill="both", expand=True)

        tk.Label(body, text="HEDEF (KCAL)", font=self.f_micro,
                 bg=Theme.BG, fg=Theme.TEXT_MUTED).pack(anchor="w", pady=(0, 6))
        ent = self._entry(body)
        ent.wrap.pack(fill="x", pady=(0, 20))
        ent.insert(0, str(self._daily_target()))
        ent.focus()

        btn = tk.Frame(body, bg=Theme.BG)
        btn.pack(fill="x")

        def kaydet():
            try:
                val = int(ent.get())
                if val < 500 or val > 10000:
                    messagebox.showwarning("Uyarı", "500 ile 10000 arasında bir değer gir.")
                    return
                self._set_daily_target(val)
                messagebox.showinfo("Başarılı", f"Günlük hedef {val} kcal olarak ayarlandı.")
                win.destroy()
                self.beslenme_ekrani()
            except ValueError:
                messagebox.showerror("Hata", "Lütfen geçerli bir sayı gir!")

        self._primary_button(btn, "KAYDET", kaydet).pack(side="left", padx=(0, 10))
        self._secondary_button(btn, "İptal", win.destroy).pack(side="left")

    def ogunu_ekle_dialog(self):
        ogunu = simpledialog.askstring("Öğün Ekle", "Öğün adı (Kahvaltı, Öğle, Akşam, vb):")
        if ogunu:
            kalori = simpledialog.askinteger("Kalori", f"{ogunu} için kalori:",
                                             minvalue=0, maxvalue=2000)
            if kalori is not None:
                self.db.beslenme_ekle(self.aktif_user, ogunu, kalori)
                messagebox.showinfo("Başarılı", f"{ogunu} · {kalori} kcal kaydedildi.")
                self.beslenme_ekrani()

    # --------------------------------------------------------
    # Başarılar / Rozetler
    # --------------------------------------------------------
    def rozetler_ekrani(self):
        self.temizle_main()
        self._set_active_nav("Başarılar")

        self._section_title(
            self.main_frame, "Başarılar",
            subtitle="Yolculuğunda kazandığın rozetler",
            emoji="🏆",
        )

        toplam, toplam_kcal = self.db.antrenman_istatistikleri(self.aktif_user)
        streak = self._streak_gun_sayisi(self.aktif_user)
        hedefler = self.db.hedef_listesi(self.aktif_user) or []
        tamamlanan_hedef = sum(1 for h in hedefler if (h[4] or 0) >= 100)
        sporcu = self.db.sporcu_bilgisi_al(self.aktif_user)
        kilo_hedefe_ulasti = False
        if sporcu:
            kilo_hedefe_ulasti = (sporcu[3] <= sporcu[5] + 0.2)

        rozetler = [
            ("🥉", "İlk Adım", "İlk antrenmanını tamamla", toplam >= 1, f"{min(toplam,1)}/1"),
            ("🥈", "Beşlik",   "5 antrenman tamamla",       toplam >= 5,  f"{min(toplam,5)}/5"),
            ("🥇", "Onluk",    "10 antrenman tamamla",      toplam >= 10, f"{min(toplam,10)}/10"),
            ("💪", "25 Klüp",  "25 antrenman tamamla",      toplam >= 25, f"{min(toplam,25)}/25"),
            ("🏆", "Yarım Asır", "50 antrenman tamamla",   toplam >= 50, f"{min(toplam,50)}/50"),
            ("🔥", "Kalori Avcısı", "5000 kcal yak",        toplam_kcal >= 5000, f"{min(toplam_kcal,5000)}/5000"),
            ("🔗", "Haftalık Seri", "7 gün ardışık antrenman", streak >= 7, f"{min(streak,7)}/7"),
            ("🎯", "Hedef Avcısı",  "Bir hedefi tamamla",   tamamlanan_hedef >= 1, f"{min(tamamlanan_hedef,1)}/1"),
            ("⚖", "Formdaki Sporcu", "Hedef kiloya ulaş",  kilo_hedefe_ulasti, "✓" if kilo_hedefe_ulasti else "—"),
        ]

        # Grid
        grid = tk.Frame(self.main_frame, bg=Theme.BG)
        grid.pack(fill="both", expand=True)
        for i in range(3):
            grid.grid_columnconfigure(i, weight=1)

        for idx, (emo, ad, aciklama, elde, ilerleme) in enumerate(rozetler):
            row, col = divmod(idx, 3)
            bg = Theme.SURFACE
            card = tk.Frame(grid, bg=bg, highlightthickness=1,
                            highlightbackground=Theme.ACCENT_SOFT if elde else Theme.DIVIDER)
            card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
            pad = tk.Frame(card, bg=bg, padx=18, pady=16)
            pad.pack(fill="both", expand=True)

            tk.Label(pad, text=emo, font=(Theme.FAMILY, 28),
                     bg=bg, fg=Theme.ACCENT if elde else Theme.TEXT_DIM).pack(anchor="w")
            tk.Label(pad, text=ad, font=self.f_h3,
                     bg=bg, fg=Theme.TEXT if elde else Theme.TEXT_MUTED).pack(anchor="w", pady=(6, 2))
            tk.Label(pad, text=aciklama, font=self.f_small,
                     bg=bg, fg=Theme.TEXT_MUTED, wraplength=260, justify="left").pack(anchor="w")
            row_f = tk.Frame(pad, bg=bg)
            row_f.pack(fill="x", pady=(10, 0))
            tag_bg = Theme.ACCENT_SOFT if elde else Theme.SURFACE_2
            tag_fg = Theme.ACCENT if elde else Theme.TEXT_MUTED
            tk.Label(row_f, text=" KAZANILDI " if elde else f" {ilerleme} ",
                     font=(Theme.FAMILY, 7, "bold"),
                     bg=tag_bg, fg=tag_fg, padx=10, pady=4).pack(side="left")

    # --------------------------------------------------------
    # Şikayet (sporcu)
    # --------------------------------------------------------
    def sikayet_penceresi(self):
        win = self._modal("Şikayet Bildir", 640, 460)
        self._modal_header(win, "Şikayet Bildir",
                           "Geri bildirim veya şikayetini paylaş — bir yönetici inceleyecek.")

        form = tk.Frame(win, bg=Theme.BG, padx=28, pady=22)
        form.pack(fill="both", expand=True)

        tk.Label(form, text="MESAJ", font=self.f_micro,
                 bg=Theme.BG, fg=Theme.TEXT_MUTED).pack(anchor="w", pady=(0, 8))

        text_wrap = tk.Frame(form, bg=Theme.INPUT_BORD)
        text_wrap.pack(fill="both", expand=True, pady=(0, 16))
        text_area = tk.Text(text_wrap, font=self.f_body,
                            bg=Theme.INPUT_BG, fg=Theme.TEXT,
                            insertbackground=Theme.ACCENT, bd=0, relief="flat",
                            wrap="word", padx=14, pady=12, height=8)
        text_area.pack(side="left", fill="both", expand=True, padx=1, pady=1)
        scrollbar = ttk.Scrollbar(text_wrap, command=text_area.yview, style="Fit.Vertical.TScrollbar")
        scrollbar.pack(side="right", fill="y")
        text_area.configure(yscrollcommand=scrollbar.set)
        text_area.bind("<FocusIn>",  lambda e: text_wrap.configure(bg=Theme.INPUT_FOCUS))
        text_area.bind("<FocusOut>", lambda e: text_wrap.configure(bg=Theme.INPUT_BORD))

        btn_frame = tk.Frame(form, bg=Theme.BG)
        btn_frame.pack(fill="x", pady=(6, 0))

        def gonder():
            mesaj = text_area.get("1.0", "end-1c").strip()
            if not mesaj:
                messagebox.showwarning("Uyarı", "Lütfen bir mesaj yaz.")
                return
            self.db.sikayet_ekle(self.aktif_user, mesaj)
            messagebox.showinfo("Gönderildi", "Şikayetin incelenmek üzere kaydedildi.")
            win.destroy()

        self._primary_button(btn_frame, "GÖNDER", gonder).pack(side="left", padx=(0, 10))
        self._secondary_button(btn_frame, "İptal", win.destroy).pack(side="left")

    # ========================================================
    # ADMIN PANELİ
    # ========================================================
    def admin_dashboard(self):
        self.temizle()
        self.root.unbind("<Return>")
        self.root.geometry("1440x880")
        self.root.configure(bg=Theme.BG)

        self._build_sidebar(role="admin")

        self.main_frame = tk.Frame(self.root, bg=Theme.BG, padx=36, pady=28)
        self.main_frame.pack(side="right", fill="both", expand=True)

        self.admin_ozet()

    def admin_ozet(self):
        self.temizle_main()
        self._set_active_nav("Panel")

        self._section_title(self.main_frame, "Panel",
                            subtitle="Salonun genel durumu", emoji="📊")

        s, d, sk, k = self.db.dashboard_ozet()

        stats = tk.Frame(self.main_frame, bg=Theme.BG)
        stats.pack(fill="x", pady=(0, 22))
        self.stat_card_large(stats, "Sporcular",          str(s),  Theme.INFO,   icon="👥")
        self.stat_card_large(stats, "Dersler",            str(d),  Theme.ACCENT, icon="📚")
        self.stat_card_large(stats, "Açık Şikayetler",    str(sk), Theme.DANGER, icon="📢")
        self.stat_card_large(stats, "Yapılan Antrenman",  str(k),  Theme.WARN,   icon="💪")

        # Grafik: sporcu başına antrenman
        rows = []
        try:
            self.db.cursor.execute("SELECT ad FROM sporcular")
            for (ad,) in self.db.cursor.fetchall():
                toplam, kalori = self.db.antrenman_istatistikleri(ad)
                rows.append((ad, toplam, kalori))
        except Exception:
            pass

        if HAS_MPL and rows:
            chart_card = self._card(self.main_frame, padx=18, pady=14)
            chart_card.pack(fill="x", pady=(0, 18))
            tk.Label(chart_card.inner, text="Sporcu Başına Antrenman",
                     font=self.f_h3, bg=Theme.SURFACE, fg=Theme.TEXT).pack(anchor="w")
            self._embed_admin_grafik(chart_card.inner, rows)

        tk.Label(self.main_frame, text="Sporcu Antrenman Sıralaması",
                 font=self.f_h3, bg=Theme.BG, fg=Theme.TEXT).pack(anchor="w", pady=(8, 10))

        table_card = self._card(self.main_frame, padx=0, pady=0)
        table_card.pack(fill="both", expand=True)

        tree = ttk.Treeview(table_card.inner, columns=("sporcu", "toplam", "kalori"),
                            show="headings", height=12, style="Fit.Treeview")
        tree.heading("sporcu", text="SPORCU")
        tree.heading("toplam", text="ANTRENMAN SAYISI")
        tree.heading("kalori", text="TOPLAM KALORİ")
        tree.column("sporcu", width=240, anchor="w")
        tree.column("toplam", width=200, anchor="w")
        tree.column("kalori", width=240, anchor="w")

        for ad, toplam, kalori in sorted(rows, key=lambda r: -r[1]):
            tree.insert("", "end", values=(ad, toplam, f"{kalori} kcal"))

        tree.pack(fill="both", expand=True, padx=2, pady=2)

    def _embed_admin_grafik(self, parent, rows):
        rows = sorted(rows, key=lambda r: -r[1])[:10]
        labels = [r[0] for r in rows]
        values = [r[1] for r in rows]

        fig = Figure(figsize=(8, 2.8), dpi=100, facecolor=Theme.SURFACE)
        ax = fig.add_subplot(111)
        ax.set_facecolor(Theme.SURFACE)
        for spine in ax.spines.values():
            spine.set_color(Theme.DIVIDER)
        ax.tick_params(colors=Theme.TEXT_MUTED, labelsize=8)
        bars = ax.barh(labels, values, color=Theme.ACCENT, alpha=0.85)
        for b, v in zip(bars, values):
            ax.text(v + 0.1, b.get_y() + b.get_height()/2, str(v),
                    va="center", color=Theme.TEXT_MUTED, fontsize=8)
        ax.grid(color=Theme.DIVIDER, linestyle="--", linewidth=0.5, alpha=0.5, axis="x")
        ax.invert_yaxis()
        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.get_tk_widget().configure(bg=Theme.SURFACE, highlightthickness=0)
        canvas.get_tk_widget().pack(fill="x", pady=(8, 0))
        canvas.draw()

    def admin_sporcular(self):
        self.temizle_main()
        self._set_active_nav("Sporcular")

        self._section_title(self.main_frame, "Sporcular",
                            subtitle="Kayıtlı tüm üyeler ve bilgileri", emoji="👥")

        head = tk.Frame(self.main_frame, bg=Theme.BG)
        head.pack(fill="x", pady=(0, 10))
        self.db.cursor.execute("SELECT ad, yas, kilo, boy, hedef_kilo FROM sporcular")
        sporcular = self.db.cursor.fetchall()
        self._ghost_button(head, "⤓  CSV",
                           lambda: self._csv_export("sporcular",
                                                    ["ad", "yas", "kilo_kg", "boy_m", "hedef_kg"],
                                                    sporcular)).pack(side="right")

        table_card = self._card(self.main_frame, padx=0, pady=0)
        table_card.pack(fill="both", expand=True)

        tree = ttk.Treeview(table_card.inner, columns=("ad", "yas", "kilo", "boy", "hedef", "bmi"),
                            show="headings", height=18, style="Fit.Treeview")
        tree.heading("ad", text="AD")
        tree.heading("yas", text="YAŞ")
        tree.heading("kilo", text="KİLO")
        tree.heading("boy", text="BOY")
        tree.heading("hedef", text="HEDEF")
        tree.heading("bmi", text="BMI")
        tree.column("ad", width=160, anchor="w")
        tree.column("yas", width=80, anchor="w")
        tree.column("kilo", width=110, anchor="w")
        tree.column("boy", width=110, anchor="w")
        tree.column("hedef", width=130, anchor="w")
        tree.column("bmi", width=120, anchor="w")

        for s in sporcular:
            bmi, kat, _ = bmi_degerlendirme(s[2], s[3])
            bmi_s = f"{bmi:.1f} ({kat})" if bmi else "—"
            tree.insert("", "end", values=(s[0], s[1], f"{s[2]:.1f} kg",
                                           f"{s[3]:.2f} m", f"{s[4]:.1f} kg", bmi_s))

        tree.pack(fill="both", expand=True, padx=2, pady=2)

    def admin_dersler(self):
        self.temizle_main()
        self._set_active_nav("Dersler")

        self._section_title(self.main_frame, "Dersler",
                            subtitle="Ders ekle, düzenle ve sil", emoji="📚")

        bar = tk.Frame(self.main_frame, bg=Theme.BG)
        bar.pack(fill="x", pady=(0, 16))
        self._primary_button(bar, "+  YENİ DERS", self.ders_ekle_dialog).pack(side="left")

        table_card = self._card(self.main_frame, padx=0, pady=0)
        table_card.pack(fill="both", expand=True)

        tree = ttk.Treeview(
            table_card.inner,
            columns=("ad", "kat", "hoca", "gun", "saat", "kapasite", "puan", "sil"),
            show="headings", height=16, style="Fit.Treeview",
        )
        for col, text, w in [
            ("ad", "DERS ADI", 160), ("kat", "KATEGORİ", 110),
            ("hoca", "HOCA", 130), ("gun", "GÜN", 100), ("saat", "SAAT", 90),
            ("kapasite", "KAPASİTE", 100), ("puan", "PUAN", 100), ("sil", "İŞLEM", 100),
        ]:
            tree.heading(col, text=text)
            tree.column(col, width=w, anchor="w")

        dersler = self.db.tum_dersler()
        for d in dersler:
            kat_ad, _ = ders_kategorisi(d[1])
            tree.insert("", "end", values=(d[1], kat_ad, d[2], d[3], d[4],
                                           f"{d[5]}/20", f"★ {d[6]}", "✕ Sil"))

        def on_tree_click(event):
            selection = tree.selection()
            if not selection: return
            item = selection[0]
            col = tree.identify_column(event.x)
            if col == '#8':
                ders_id = dersler[tree.index(item)][0]
                if messagebox.askyesno("Onay", "Bu dersi silmek istiyor musun?"):
                    self.db.ders_sil(ders_id)
                    self.admin_dersler()

        tree.bind("<Button-1>", on_tree_click)
        tree.pack(fill="both", expand=True, padx=2, pady=2)

    def ders_ekle_dialog(self):
        win = self._modal("Yeni Ders", 520, 540)
        self._modal_header(win, "Yeni Ders Ekle", "Ders bilgilerini doldur")

        form = tk.Frame(win, bg=Theme.BG, padx=28, pady=22)
        form.pack(fill="both", expand=True)

        def field(label):
            tk.Label(form, text=label, font=self.f_micro,
                     bg=Theme.BG, fg=Theme.TEXT_MUTED).pack(anchor="w", pady=(0, 6))
            ent = self._entry(form)
            ent.wrap.pack(fill="x", pady=(0, 14))
            return ent

        ad_ent   = field("DERS ADI")
        hoca_ent = field("HOCA")
        gun_ent  = field("GÜN  (örn. Pazartesi)")
        saat_ent = field("SAAT  (SS:DD)")

        btn_frame = tk.Frame(form, bg=Theme.BG)
        btn_frame.pack(fill="x", pady=(8, 0))

        def ekle():
            ad, hoca = ad_ent.get().strip(), hoca_ent.get().strip()
            gun, saat = gun_ent.get().strip(), saat_ent.get().strip()
            if not all([ad, hoca, gun, saat]):
                messagebox.showwarning("Uyarı", "Lütfen tüm alanları doldur.")
                return
            self.db.ders_ekle(ad, hoca, gun, saat)
            messagebox.showinfo("Başarılı", f"“{ad}” dersi oluşturuldu.")
            win.destroy()
            self.admin_dersler()

        self._primary_button(btn_frame, "DERSİ OLUŞTUR", ekle).pack(side="left", padx=(0, 10))
        self._secondary_button(btn_frame, "İptal", win.destroy).pack(side="left")

    def admin_sikayetler(self):
        self.temizle_main()
        self._set_active_nav("Şikayetler")

        title_row = tk.Frame(self.main_frame, bg=Theme.BG)
        title_row.pack(fill="x", pady=(0, 14))
        left = tk.Frame(title_row, bg=Theme.BG)
        left.pack(side="left", anchor="w")
        tk.Frame(left, bg=Theme.ACCENT, width=4, height=30).pack(side="left", padx=(0, 12))
        tb = tk.Frame(left, bg=Theme.BG); tb.pack(side="left")
        tk.Label(tb, text="📢  Şikayetler", font=self.f_title,
                 bg=Theme.BG, fg=Theme.TEXT).pack(anchor="w")
        tk.Label(tb, text="Sporcu şikayetlerini incele ve yanıtla",
                 font=self.f_small, bg=Theme.BG, fg=Theme.TEXT_MUTED).pack(anchor="w", pady=(2, 0))

        self._info_button(title_row, "↻  Yenile", self.admin_sikayetler).pack(side="right")

        sikayetler = self.db.tum_sikayetler()
        if not sikayetler:
            empty = self._card(self.main_frame, padx=40, pady=40)
            empty.pack(fill="x", pady=(10, 0))
            tk.Label(empty.inner, text="✓", font=(Theme.FAMILY, 32, "bold"),
                     bg=Theme.SURFACE, fg=Theme.ACCENT).pack()
            tk.Label(empty.inner, text="Sorun yok",
                     font=self.f_h2, bg=Theme.SURFACE, fg=Theme.TEXT).pack(pady=(6, 4))
            tk.Label(empty.inner, text="Şu anda incelenecek şikayet bulunmuyor.",
                     font=self.f_body, bg=Theme.SURFACE, fg=Theme.TEXT_MUTED).pack()
            return

        canvas = tk.Canvas(self.main_frame, bg=Theme.BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.main_frame, orient="vertical",
                                  command=canvas.yview, style="Fit.Vertical.TScrollbar")
        scrollable = tk.Frame(canvas, bg=Theme.BG)
        scrollable.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        self._bind_mousewheel(canvas)

        for sk in sikayetler:
            card = self._card(scrollable, padx=22, pady=18)
            card.pack(fill="x", pady=8, padx=2)
            body = card.inner

            top = tk.Frame(body, bg=Theme.SURFACE); top.pack(fill="x")
            user_wrap = tk.Frame(top, bg=Theme.SURFACE); user_wrap.pack(side="left")
            initial = sk[1][0].upper() if sk[1] else "?"
            tk.Label(user_wrap, text=initial, width=3,
                     font=(Theme.FAMILY, 11, "bold"),
                     bg=Theme.ACCENT_SOFT, fg=Theme.ACCENT).pack(side="left", padx=(0, 10))
            tk.Label(user_wrap, text=sk[1], font=self.f_body_b,
                     bg=Theme.SURFACE, fg=Theme.TEXT).pack(side="left")

            is_open = sk[5] == "Açık"
            pill_bg = "#3f1d1d" if is_open else Theme.ACCENT_SOFT
            pill_fg = Theme.DANGER if is_open else Theme.ACCENT
            tk.Label(top, text=" AÇIK " if is_open else " KAPALI ",
                     font=(Theme.FAMILY, 7, "bold"),
                     bg=pill_bg, fg=pill_fg, padx=10, pady=4).pack(side="right")

            tk.Label(body, text=sk[2], bg=Theme.SURFACE, fg=Theme.TEXT,
                     font=self.f_body, wraplength=900, justify="left").pack(anchor="w", pady=(12, 8))
            tk.Label(body, text=f"Cevap:  {sk[3]}", bg=Theme.SURFACE, fg=Theme.TEXT_MUTED,
                     font=self.f_small, wraplength=900, justify="left").pack(anchor="w")
            tk.Label(body, text=f"  {sk[4]}", font=self.f_micro,
                     bg=Theme.SURFACE, fg=Theme.TEXT_DIM).pack(anchor="w", pady=(6, 4))

            if is_open:
                action_row = tk.Frame(body, bg=Theme.SURFACE)
                action_row.pack(fill="x", pady=(10, 0))
                self._primary_button(action_row, "✎  Cevapla",
                                     lambda sid=sk[0]: self.cevapla_aksiyon(sid)).pack(side="right")

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def cevapla_aksiyon(self, sid):
        win = self._modal("Şikayeti Cevapla", 640, 460)
        self._modal_header(win, "Şikayeti Cevapla", "Sporcuya detaylı bir cevap gönder.")

        form = tk.Frame(win, bg=Theme.BG, padx=28, pady=22)
        form.pack(fill="both", expand=True)

        tk.Label(form, text="CEVAP", font=self.f_micro,
                 bg=Theme.BG, fg=Theme.TEXT_MUTED).pack(anchor="w", pady=(0, 8))

        text_wrap = tk.Frame(form, bg=Theme.INPUT_BORD)
        text_wrap.pack(fill="both", expand=True, pady=(0, 16))
        text_area = tk.Text(text_wrap, font=self.f_body,
                            bg=Theme.INPUT_BG, fg=Theme.TEXT,
                            insertbackground=Theme.ACCENT, bd=0, relief="flat",
                            wrap="word", padx=14, pady=12, height=8)
        text_area.pack(side="left", fill="both", expand=True, padx=1, pady=1)
        scrollbar = ttk.Scrollbar(text_wrap, command=text_area.yview, style="Fit.Vertical.TScrollbar")
        scrollbar.pack(side="right", fill="y")
        text_area.configure(yscrollcommand=scrollbar.set)
        text_area.bind("<FocusIn>",  lambda e: text_wrap.configure(bg=Theme.INPUT_FOCUS))
        text_area.bind("<FocusOut>", lambda e: text_wrap.configure(bg=Theme.INPUT_BORD))

        btn_frame = tk.Frame(form, bg=Theme.BG)
        btn_frame.pack(fill="x", pady=(6, 0))

        def gonder():
            cevap_metni = text_area.get("1.0", "end-1c").strip()
            if not cevap_metni:
                messagebox.showwarning("Uyarı", "Lütfen bir cevap yaz.")
                return
            self.db.sikayeti_cevapla(sid, cevap_metni)
            messagebox.showinfo("Başarılı", "Cevap gönderildi.")
            win.destroy()
            self.admin_sikayetler()

        self._primary_button(btn_frame, "CEVABI GÖNDER", gonder).pack(side="left", padx=(0, 10))
        self._secondary_button(btn_frame, "İptal", win.destroy).pack(side="left")

    def admin_ekleme(self):
        self.temizle_main()
        self._set_active_nav("Sporcu Ekle")

        self._section_title(self.main_frame, "Sporcu Ekle",
                            subtitle="Sisteme yeni bir üye kaydet", emoji="➕")

        card = self._card(self.main_frame, padx=28, pady=26)
        card.pack(fill="x")
        form = card.inner

        tk.Label(form, text="YENİ SPORCU", font=self.f_h3,
                 bg=Theme.SURFACE, fg=Theme.ACCENT).pack(anchor="w", pady=(0, 4))
        tk.Label(form, text="Tüm alanlar zorunludur.",
                 font=self.f_small, bg=Theme.SURFACE, fg=Theme.TEXT_MUTED).pack(anchor="w", pady=(0, 18))

        def field(label):
            tk.Label(form, text=label, font=self.f_micro,
                     bg=Theme.SURFACE, fg=Theme.TEXT_MUTED).pack(anchor="w", pady=(0, 6))
            ent = self._entry(form)
            ent.wrap.pack(fill="x", pady=(0, 14))
            return ent

        ad_ent    = field("AD SOYAD")
        yas_ent   = field("YAŞ")
        kilo_ent  = field("KİLO  (KG)")
        boy_ent   = field("BOY  (M)")
        hedef_ent = field("HEDEF KİLO  (KG)")

        def ekle():
            try:
                ad    = ad_ent.get()
                yas   = int(yas_ent.get())
                kilo  = float(kilo_ent.get())
                boy   = float(boy_ent.get())
                hedef = float(hedef_ent.get())
                if self.db.ogrenci_ekle(ad, yas, kilo, boy, hedef):
                    messagebox.showinfo("Başarılı", f"{ad} sisteme eklendi.")
                    for e in (ad_ent, yas_ent, kilo_ent, boy_ent, hedef_ent):
                        e.delete(0, "end")
                else:
                    messagebox.showerror("Hata", "Bu isimde bir sporcu zaten var!")
            except ValueError:
                messagebox.showerror("Hata", "Lütfen geçerli sayı gir!")

        self._primary_button(form, "SPORCUYU EKLE", ekle).pack(fill="x", pady=(4, 0))

    # ========================================================
    # CSV EXPORT
    # ========================================================
    def _csv_export(self, default_name, headers, rows):
        if not rows:
            messagebox.showinfo("Bilgi", "Dışa aktarılacak veri yok.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            initialfile=f"{default_name}.csv",
            filetypes=[("CSV", "*.csv"), ("Tümü", "*.*")],
        )
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as f:
                w = csv.writer(f)
                w.writerow(headers)
                for r in rows:
                    w.writerow(r)
            messagebox.showinfo("Başarılı", f"Dosya kaydedildi:\n{path}")
        except Exception as e:
            messagebox.showerror("Hata", f"Dosya yazılamadı:\n{e}")

    # ========================================================
    # ORTAK UI BLOKLARI
    # ========================================================
    def _soft_color(self, color):
        """Accent rengin soft/karanlık varyantını döndür (ikon rozet arka planı için)."""
        mapping = {
            Theme.ACCENT: Theme.ACCENT_SOFT,
            Theme.INFO:   Theme.INFO_SOFT,
            Theme.WARN:   Theme.WARN_SOFT,
            Theme.DANGER: Theme.DANGER_SOFT,
        }
        return mapping.get(color, Theme.SURFACE_2)

    def stat_card_large(self, parent, title, value, color, icon=""):
        # Dış shadow frame ile derinlik hissi
        outer = tk.Frame(parent, bg=Theme.BG)
        outer.pack(side="left", expand=True, fill="both", padx=8)

        shadow = tk.Frame(outer, bg=Theme.DIVIDER)
        shadow.pack(fill="both", expand=True, pady=(0, 2))

        card = tk.Frame(shadow, bg=Theme.SURFACE)
        card.pack(fill="both", expand=True, padx=0, pady=0)

        # Üst accent çizgi (premium detay)
        tk.Frame(card, bg=color, height=3).pack(fill="x")

        inner = tk.Frame(card, bg=Theme.SURFACE, padx=22, pady=20)
        inner.pack(fill="both", expand=True)

        top = tk.Frame(inner, bg=Theme.SURFACE)
        top.pack(fill="x")

        # İkon rozeti (renkli arka plan + büyük ikon)
        if icon:
            badge = tk.Frame(top, bg=self._soft_color(color))
            badge.pack(side="left")
            tk.Label(badge, text=icon, font=(Theme.FAMILY, 15, "bold"),
                     bg=self._soft_color(color), fg=color,
                     padx=10, pady=6).pack()

        tk.Label(top, text=title.upper(),
                 font=self.f_micro, bg=Theme.SURFACE, fg=Theme.TEXT_MUTED
                 ).pack(side="left", anchor="w", padx=(12 if icon else 0, 0))

        # Büyük değer
        tk.Label(inner, text=value, font=self.f_stat,
                 bg=Theme.SURFACE, fg=Theme.TEXT
                 ).pack(anchor="w", pady=(14, 0))

    def _modal(self, title, w, h):
        win = tk.Toplevel(self.root)
        win.title(title)
        win.geometry(f"{w}x{h}")
        win.configure(bg=Theme.BG)
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()
        self.root.update_idletasks()
        x = self.root.winfo_rootx() + (self.root.winfo_width() - w) // 2
        y = self.root.winfo_rooty() + (self.root.winfo_height() - h) // 2
        win.geometry(f"+{max(0, x)}+{max(0, y)}")
        return win

    def _modal_header(self, win, title, subtitle):
        head = tk.Frame(win, bg=Theme.SURFACE)
        head.pack(fill="x")
        inner = tk.Frame(head, bg=Theme.SURFACE, padx=28, pady=22)
        inner.pack(fill="x")
        row = tk.Frame(inner, bg=Theme.SURFACE); row.pack(fill="x", anchor="w")
        tk.Frame(row, bg=Theme.ACCENT, width=3, height=28).pack(side="left", padx=(0, 12))
        tb = tk.Frame(row, bg=Theme.SURFACE); tb.pack(side="left")
        tk.Label(tb, text=title, font=self.f_h2,
                 bg=Theme.SURFACE, fg=Theme.TEXT).pack(anchor="w")
        tk.Label(tb, text=subtitle, font=self.f_small,
                 bg=Theme.SURFACE, fg=Theme.TEXT_MUTED).pack(anchor="w", pady=(3, 0))
        tk.Frame(win, bg=Theme.DIVIDER, height=1).pack(fill="x")


if __name__ == "__main__":
    root = tk.Tk()
    app = FitMasterUltimate(root)
    root.mainloop()
