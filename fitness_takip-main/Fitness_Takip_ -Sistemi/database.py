import sqlite3
import random
import sys
from datetime import datetime, timedelta

sys.dont_write_bytecode = True

class FitnessDB:
    def __init__(self, db_name='fit_master_ultra.db'):
        self.conn = sqlite3.connect(db_name, check_same_thread=False)
        self.cursor = self.conn.cursor()
        self.tablolari_hazirla()

    def tablolari_hazirla(self):
        # Sporcular
        self.cursor.execute('''CREATE TABLE IF NOT EXISTS sporcular 
            (id INTEGER PRIMARY KEY AUTOINCREMENT, ad TEXT UNIQUE, yas INTEGER, kilo REAL, boy REAL, hedef_kilo REAL)''')
        
        # Kilo Takibi
        self.cursor.execute('''CREATE TABLE IF NOT EXISTS kilo_takibi 
            (id INTEGER PRIMARY KEY AUTOINCREMENT, sporcu_ad TEXT, kilo REAL, tarih TEXT)''')
        
        # Dersler
        self.cursor.execute('''CREATE TABLE IF NOT EXISTS dersler 
            (id INTEGER PRIMARY KEY AUTOINCREMENT, ad TEXT, hoca TEXT, gun TEXT, saat TEXT, kapasite INTEGER, puan TEXT)''')
        
        # Kayıtlar (Antrenman Takibi)
        self.cursor.execute('''CREATE TABLE IF NOT EXISTS kayitlar 
            (id INTEGER PRIMARY KEY AUTOINCREMENT, sporcu_ad TEXT, ders_ad TEXT, tarih TEXT, kalori_yakilan INTEGER)''')
        
        # Hedefler
        self.cursor.execute('''CREATE TABLE IF NOT EXISTS hedefler 
            (id INTEGER PRIMARY KEY AUTOINCREMENT, sporcu_ad TEXT, baslik TEXT, hedef_tarih TEXT, ilerleme INTEGER, olusturma_tarihi TEXT)''')
        
        # Beslenme Günlüğü
        self.cursor.execute('''CREATE TABLE IF NOT EXISTS beslenme 
            (id INTEGER PRIMARY KEY AUTOINCREMENT, sporcu_ad TEXT, meal TEXT, kalori INTEGER, tarih TEXT)''')
        
        # Şikayetler (Geri Bildirim)
        self.cursor.execute('''CREATE TABLE IF NOT EXISTS sikayetler 
            (id INTEGER PRIMARY KEY AUTOINCREMENT, sporcu_ad TEXT, mesaj TEXT, cevap TEXT, tarih TEXT, durum TEXT)''')
        
        # İlk Kurulum Verileri
        self.cursor.execute("SELECT COUNT(*) FROM sporcular")
        if self.cursor.fetchone()[0] == 0:
            isimler = ["Dença", "Ata", "Beyto", "Cem", "Furkan", "Muhammed"]
            for isim in isimler:
                self.cursor.execute("INSERT INTO sporcular (ad, yas, kilo, boy, hedef_kilo) VALUES (?,?,?,?,?)", 
                    (isim, 22, 75, 1.80, 70))
                # Her sporcu için 5 günlük kilo takibi ekle
                for i in range(5):
                    tarih = (datetime.now() - timedelta(days=5-i)).strftime("%d/%m/%Y")
                    self.cursor.execute("INSERT INTO kilo_takibi (sporcu_ad, kilo, tarih) VALUES (?,?,?)", 
                        (isim, 75 - i*0.5, tarih))
            
            hocalar = ["Hoca Alex", "Hoca Selin", "Hoca Murat"]
            dersler_listesi = [
                ("Full Body Training", "Pazartesi", "19:00"),
                ("Cardio & Core", "Salı", "18:00"),
                ("Upper Body", "Çarşamba", "19:00"),
                ("Lower Body", "Perşembe", "18:30"),
                ("HIIT Session", "Cuma", "19:00"),
                ("Yoga & Flexibility", "Cumartesi", "10:00"),
                ("Circuit Training", "Pazar", "11:00"),
            ]
            
            for i, (ad, gun, saat) in enumerate(dersler_listesi):
                self.cursor.execute("INSERT INTO dersler (ad, hoca, gun, saat, kapasite, puan) VALUES (?,?,?,?,?,?)",
                    (ad, random.choice(hocalar), gun, saat, 20, "⭐⭐⭐⭐⭐"))
        
        self.conn.commit()

    # --- SPORCU VERİ İŞLEMLERİ ---
    def ogrenci_ekle(self, ad, yas, kilo, boy, hedef_kilo=None):
        if hedef_kilo is None:
            hedef_kilo = kilo - 5
        try:
            self.cursor.execute("INSERT INTO sporcular (ad, yas, kilo, boy, hedef_kilo) VALUES (?,?,?,?,?)", 
                (ad, yas, kilo, boy, hedef_kilo))
            self.conn.commit()
            return True
        except:
            return False

    def kilo_guncelle(self, sporcu_ad, yeni_kilo):
        tarih = datetime.now().strftime("%d/%m/%Y")
        self.cursor.execute("INSERT INTO kilo_takibi (sporcu_ad, kilo, tarih) VALUES (?,?,?)", 
            (sporcu_ad, yeni_kilo, tarih))
        self.cursor.execute("UPDATE sporcular SET kilo=? WHERE ad=?", (yeni_kilo, sporcu_ad))
        self.conn.commit()

    def sporcu_bilgisi_al(self, sporcu_ad):
        self.cursor.execute("SELECT * FROM sporcular WHERE ad=?", (sporcu_ad,))
        return self.cursor.fetchone()

    # --- DERS VERİ İŞLEMLERİ ---
    def ders_ekle(self, ad, hoca, gun, saat, kapasite=20):
        self.cursor.execute("INSERT INTO dersler (ad, hoca, gun, saat, kapasite, puan) VALUES (?,?,?,?,?,?)", 
            (ad, hoca, gun, saat, kapasite, "⭐⭐⭐⭐⭐"))
        self.conn.commit()

    def ders_sil(self, ders_id):
        self.cursor.execute("DELETE FROM dersler WHERE id=?", (ders_id,))
        self.conn.commit()

    def tum_dersler(self):
        self.cursor.execute("SELECT * FROM dersler")
        return self.cursor.fetchall()

    # --- KAYIT (ANTRENMAN) ---
    def derse_kayit_et(self, sporcu_ad, ders_ad, kalori_yakilan=150):
        tarih = datetime.now().strftime("%d/%m/%Y %H:%M")
        self.cursor.execute("INSERT INTO kayitlar (sporcu_ad, ders_ad, tarih, kalori_yakilan) VALUES (?,?,?,?)", 
            (sporcu_ad, ders_ad, tarih, kalori_yakilan))
        self.conn.commit()

    def antrenman_gecmisi(self, sporcu_ad, gun_sayisi=30):
        baslangic = (datetime.now() - timedelta(days=gun_sayisi)).strftime("%d/%m/%Y")
        self.cursor.execute("SELECT * FROM kayitlar WHERE sporcu_ad=? AND tarih > ? ORDER BY tarih DESC", 
            (sporcu_ad, baslangic))
        return self.cursor.fetchall()

    def antrenman_istatistikleri(self, sporcu_ad):
        self.cursor.execute("SELECT COUNT(*) as toplam, SUM(kalori_yakilan) as toplam_kalori FROM kayitlar WHERE sporcu_ad=?", 
            (sporcu_ad,))
        result = self.cursor.fetchone()
        return result[0] or 0, result[1] or 0

    # --- HEDEFLER ---
    def hedef_ekle(self, sporcu_ad, baslik, hedef_tarihi):
        olusturma = datetime.now().strftime("%d/%m/%Y")
        self.cursor.execute("INSERT INTO hedefler (sporcu_ad, baslik, hedef_tarih, ilerleme, olusturma_tarihi) VALUES (?,?,?,?,?)", 
            (sporcu_ad, baslik, hedef_tarihi, 0, olusturma))
        self.conn.commit()

    def hedef_listesi(self, sporcu_ad):
        self.cursor.execute("SELECT * FROM hedefler WHERE sporcu_ad=?", (sporcu_ad,))
        return self.cursor.fetchall()

    def hedef_guncelle(self, hedef_id, ilerleme):
        self.cursor.execute("UPDATE hedefler SET ilerleme=? WHERE id=?", (ilerleme, hedef_id))
        self.conn.commit()

    # --- BESLENME ---
    def beslenme_ekle(self, sporcu_ad, meal, kalori):
        tarih = datetime.now().strftime("%d/%m/%Y %H:%M")
        self.cursor.execute("INSERT INTO beslenme (sporcu_ad, meal, kalori, tarih) VALUES (?,?,?,?)", 
            (sporcu_ad, meal, kalori, tarih))
        self.conn.commit()

    def gunluk_beslenme(self, sporcu_ad):
        bugun = datetime.now().strftime("%d/%m/%Y")
        self.cursor.execute("SELECT * FROM beslenme WHERE sporcu_ad=? AND tarih LIKE ?", 
            (sporcu_ad, f"{bugun}%"))
        return self.cursor.fetchall()

    # --- ŞİKAYETLER ---
    def sikayet_ekle(self, sporcu_ad, mesaj):
        tarih = datetime.now().strftime("%d/%m/%Y %H:%M")
        self.cursor.execute("INSERT INTO sikayetler (sporcu_ad, mesaj, cevap, tarih, durum) VALUES (?,?,?,?,?)", 
            (sporcu_ad, mesaj, "Cevap bekleniyor", tarih, "Açık"))
        self.conn.commit()

    def tum_sikayetler(self):
        self.cursor.execute("SELECT * FROM sikayetler ORDER BY tarih DESC")
        return self.cursor.fetchall()

    def sikayeti_cevapla(self, s_id, cevap):
        self.cursor.execute("UPDATE sikayetler SET cevap=?, durum=? WHERE id=?", (cevap, "Kapalı", s_id))
        self.conn.commit()

    # --- DASHBOARD ---
    def dashboard_ozet(self):
        s = self.cursor.execute("SELECT COUNT(*) FROM sporcular").fetchone()[0]
        d = self.cursor.execute("SELECT COUNT(*) FROM dersler").fetchone()[0]
        sk = self.cursor.execute("SELECT COUNT(*) FROM sikayetler WHERE durum='Açık'").fetchone()[0]
        k = self.cursor.execute("SELECT COUNT(*) FROM kayitlar").fetchone()[0]
        return s, d, sk, k

    def kilo_takibi_getir(self, sporcu_ad, gun_sayisi=30):
        baslangic = (datetime.now() - timedelta(days=gun_sayisi)).strftime("%d/%m/%Y")
        self.cursor.execute("SELECT kilo, tarih FROM kilo_takibi WHERE sporcu_ad=? AND tarih >= ? ORDER BY tarih", 
            (sporcu_ad, baslangic))
        return self.cursor.fetchall()