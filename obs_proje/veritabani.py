import sqlite3
import os

def veritabani():

    if os.path.exists("obs.db"):
        os.remove("obs.db")
        print(" eski 'obs.db' dosyası temizlendi.")

    bağlantı = sqlite3.connect("obs.db")
    bağlantı.execute("PRAGMA foreign_keys = ON;")
    imlec = bağlantı.cursor()

    print(" Tablolar oluşturuluyor...")


    imlec.execute("""
        CREATE TABLE IF NOT EXISTS Bolumler (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            bolum_adi TEXT NOT NULL UNIQUE
        );
    """)

 
    imlec.execute("""
        CREATE TABLE IF NOT EXISTS Kullanicilar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kullanici_adi TEXT NOT NULL UNIQUE,
            sifre TEXT NOT NULL,
            rol TEXT NOT NULL CHECK(rol IN ('admin', 'akademisyen', 'ogrenci')),
            ad_soyad TEXT NOT NULL
        );
    """)


    imlec.execute("""
        CREATE TABLE IF NOT EXISTS Akademisyenler (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kullanici_id INTEGER NOT NULL,
            unvan TEXT NOT NULL,
            bolum_id INTEGER NOT NULL,
            FOREIGN KEY (kullanici_id) REFERENCES Kullanicilar(id) ON DELETE CASCADE,
            FOREIGN KEY (bolum_id) REFERENCES Bolumler(id) ON DELETE CASCADE
        );
    """)

   
    imlec.execute("""
        CREATE TABLE IF NOT EXISTS Ogrenciler (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kullanici_id INTEGER NOT NULL,
            ogrenci_numarasi TEXT NOT NULL UNIQUE,
            bolum_id INTEGER NOT NULL,
            FOREIGN KEY (kullanici_id) REFERENCES Kullanicilar(id) ON DELETE CASCADE,
            FOREIGN KEY (bolum_id) REFERENCES Bolumler(id) ON DELETE CASCADE
        );
    """)


    imlec.execute("""
        CREATE TABLE IF NOT EXISTS Dersler (
            ders_kodu TEXT PRIMARY KEY,
            ders_adi TEXT NOT NULL,
            akademisyen_id INTEGER NOT NULL,
            bolum_id INTEGER NOT NULL,
            FOREIGN KEY (akademisyen_id) REFERENCES Akademisyenler(id) ON DELETE CASCADE,
            FOREIGN KEY (bolum_id) REFERENCES Bolumler(id) ON DELETE CASCADE
        );
    """)


    imlec.execute("""
        CREATE TABLE IF NOT EXISTS DersKayitlari (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ogrenci_id INTEGER NOT NULL,
            ders_kodu TEXT NOT NULL,
            vize REAL DEFAULT 0,
            final REAL DEFAULT 0,
            proje REAL DEFAULT 0,
            sunum REAL DEFAULT 0,
            devamsizlik INTEGER DEFAULT 0,
            FOREIGN KEY (ogrenci_id) REFERENCES Ogrenciler(id) ON DELETE CASCADE,
            FOREIGN KEY (ders_kodu) REFERENCES Dersler(ders_kodu) ON DELETE CASCADE
        );
    """)

    print(" Sabit veriler ekleniyor (Bölümler, Admin ve Akademisyenler)...")


    bolumler = [
        ("Bilgisayar Mühendisliği",),
        ("Yazılım Mühendisliği",),
        ("Elektrik-Elektronik Mühendisliği",),
        ("Endüstri Mühendisliği",)
    ]
    imlec.executemany("INSERT INTO Bolumler (bolum_adi) VALUES (?);", bolumler)

    
    kullanicilar_sabit = [
        ("admin", "admin123", "admin", "Sistem Yöneticisi"),
        ("akademisyen1", "akademisyen123", "akademisyen", "Prof. Dr. Ayşe Kaya"),
        ("akademisyen2", "akademisyen123", "akademisyen", "Doç. Dr. Ali Yılmaz"),
        ("akademisyen3", "akademisyen123", "akademisyen", "Dr. Öğr. Üyesi Mehmet Demir"),
        ("akademisyen4", "akademisyen123", "akademisyen", "Prof. Dr. Fatma Şahin"),
        ("akademisyen5", "akademisyen123", "akademisyen", "Doç. Dr. Can Özkan"),
        ("akademisyen6", "akademisyen123", "akademisyen", "Dr. Öğr. Üyesi Elif Çetin")
    ]
    imlec.executemany("INSERT INTO Kullanicilar (kullanici_adi, sifre, rol, ad_soyad) VALUES (?, ?, ?, ?);", kullanicilar_sabit)


    akademisyenler = [
        (2, "Prof. Dr.", 1),      
        (3, "Doç. Dr.", 2),        
        (4, "Dr. Öğr. Üyesi", 3), 
        (5, "Prof. Dr.", 4),      
        (6, "Doç. Dr.", 1),       
        (7, "Dr. Öğr. Üyesi", 2)  
    ]
    imlec.executemany("INSERT INTO Akademisyenler (kullanici_id, unvan, bolum_id) VALUES (?, ?, ?);", akademisyenler)


    dersler = [
        ("BIL101", "Bilgisayar Mühendisliğine Giriş", 1, 1), 
        ("BIL301", "Veritabanı Yönetim Sistemleri", 5, 1),  
        ("YAZ202", "Nesne Yönelimli Programlama", 2, 2), 
        ("YAZ105", "Algoritma ve Programlama", 6, 2),       
        ("EEM303", "Sinyaller ve Sistemler", 3, 3),         
        ("END404", "Yöneylem Araştırması", 4, 4)           
    ]
    imlec.executemany("INSERT INTO Dersler (ders_kodu, ders_adi, akademisyen_id, bolum_id) VALUES (?, ?, ?, ?);", dersler)

    print(" 🚀 Toplam 17 Öğrenci Veritabanına Yazılıyor...")

    
    ogrenci_verileri = [

        ("ogrenci1", "Ahmet Yılmaz", "202601001", 1),
        ("ogrenci5", "Can Yıldırım", "202601002", 1),
        ("ogrenci6", "Mert Öztürk", "202601003", 1),
        ("ogrenci7", "Gamze Arslan", "202601004", 1),
        ("ogrenci8", "Burak Bulut", "202601005", 1),
        
 
        ("ogrenci2", "Zeynep Demir", "202602002", 2),
        ("ogrenci9", "Selin Avcı", "202602003", 2),
        ("ogrenci10", "Deniz Yalçın", "202602004", 2),
        ("ogrenci11", "Kaan Yurt", "202602005", 2),
        

        ("ogrenci3", "Mehmet Kaya", "202603003", 3),
        ("ogrenci12", "Gökhan Kurt", "202603004", 3),
        ("ogrenci13", "Büşra Tekin", "202603005", 3),
        ("ogrenci14", "Anıl Şen", "202603006", 3),
        

        ("ogrenci4", "Ece Çelik", "202604004", 4),
        ("ogrenci15", "Oğuzhan Koç", "202604005", 4),
        ("ogrenci16", "Melis Aydın", "202604006", 4),
        ("ogrenci17", "Tuana Kara", "202604007", 4)
    ]

    for kadi, adsoyad, numara, bolum_id in ogrenci_verileri:

        imlec.execute("INSERT INTO Kullanicilar (kullanici_adi, sifre, rol, ad_soyad) VALUES (?, 'ogrenci123', 'ogrenci', ?);", (kadi, adsoyad))
        kullanici_id = imlec.lastrowid

        imlec.execute("INSERT INTO Ogrenciler (kullanici_id, ogrenci_numarasi, bolum_id) VALUES (?, ?, ?);", (kullanici_id, numara, bolum_id))

    print(" ⚖️ Öğrenciler Derslere Eşit Olarak Paylaştırılıyor...")


    for b_id in [1, 2, 3, 4]:

        imlec.execute("SELECT id FROM Ogrenciler WHERE bolum_id = ?", (b_id,))
        bolum_ogrencileri = [r[0] for r in imlec.fetchall()]
        

        imlec.execute("SELECT ders_kodu FROM Dersler WHERE bolum_id = ?", (b_id,))
        bolum_dersleri = [r[0] for r in imlec.fetchall()]
        
        if not bolum_dersleri:
            continue
            
        
        for index, ogrenci_id in enumerate(bolum_ogrencileri):

            atanacak_ders = bolum_dersleri[index % len(bolum_dersleri)]
            
  
            vize = 50.0 + (index * 7) % 45
            final = 55.0 + (index * 9) % 43
            proje = 70.0 + (index * 5) % 30
            sunum = 75.0 + (index * 3) % 25
            devamsizlik = (index * 2) % 6
            
            imlec.execute("""
                INSERT INTO DersKayitlari (ogrenci_id, ders_kodu, vize, final, proje, sunum, devamsizlik) 
                VALUES (?, ?, ?, ?, ?, ?, ?);
            """, (ogrenci_id, atanacak_ders, vize, final, proje, sunum, devamsizlik))

    bağlantı.commit()
    bağlantı.close()
    print(" Veritabanı dengeli dağıtımla sıfırdan kuruldu! Sürpriz hatalar engellendi.")

if __name__ == "__main__":
    veritabani()