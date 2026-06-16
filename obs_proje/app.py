from flask import Flask, render_template, request, jsonify
import sqlite3

app = Flask(__name__)


def veritabanı_bağlantısı_al():
    bağlantı = sqlite3.connect("obs.db")
    bağlantı.row_factory = sqlite3.Row  
    return bağlantı



@app.route('/')
def ana_sayfa():
    return render_template('giris.html')

@app.route('/admin_paneli.html')
def admin_paneli_sayfasi():
    return render_template('admin_paneli.html')

@app.route('/akademisyen_paneli.html')
def akademisyen_paneli_sayfasi():
    return render_template('akademisyen_paneli.html')

@app.route('/ogrenci_paneli.html')
def ogrenci_paneli_sayfasi():
    return render_template('ogrenci_paneli.html')



@app.route('/api/giris', methods=['POST'])
def giris_yap():
    veri = request.get_json()
    kullanici_adi = veri.get('kullanici_adi')
    sifre = veri.get('sifre')

    bağlantı = veritabanı_bağlantısı_al()
    imlec = bağlantı.cursor()

    imlec.execute("""
        SELECT kullanici_adi, rol, ad_soyad 
        FROM Kullanicilar 
        WHERE kullanici_adi = ? AND sifre = ?
    """, (kullanici_adi, sifre))
    
    kullanici = imlec.fetchone()
    bağlantı.close()

    if kullanici:
        rol = kullanici["rol"].lower()
        return jsonify({
            "durum": "basarili",
            "kullanici_adi": kullanici["kullanici_adi"],
            "rol": rol,
            "ad_soyad": kullanici["ad_soyad"]
        })
    else:
        return jsonify({"durum": "hata", "mesaj": "Kullanıcı adı veya şifre hatalı!"}), 401



@app.route('/api/ogrenci/veriler', methods=['GET'])
def ogrenci_verilerini_getir():
    k_adi = request.args.get('kullanici_adi')
    if not k_adi:
        return jsonify({"durum": "hata", "mesaj": "Kullanıcı adı eksik!"}), 400

    bağlantı = veritabanı_bağlantısı_al()
    imlec = bağlantı.cursor()

    imlec.execute("""
        SELECT o.id, k.ad_soyad, o.ogrenci_numarasi, b.bolum_adi 
        FROM Ogrenciler o
        JOIN Kullanicilar k ON o.kullanici_id = k.id
        JOIN Bolumler b ON o.bolum_id = b.id
        WHERE k.kullanici_adi = ?
    """, (k_adi,))
    ogrenci = imlec.fetchone()

    if not ogrenci:
        bağlantı.close()
        return jsonify({"durum": "hata", "mesaj": "Öğrenci bulunamadı!"}), 404

    imlec.execute("""
        SELECT d.ders_kodu, d.ders_adi, b.bolum_adi as bolum_adi, dk.vize, dk.final, dk.proje, dk.sunum, dk.devamsizlik
        FROM DersKayitlari dk
        JOIN Dersler d ON dk.ders_kodu = d.ders_kodu
        JOIN Bolumler b ON d.bolum_id = b.id
        WHERE dk.ogrenci_id = ?
    """, (ogrenci["id"],))
    
    dersler = imlec.fetchall()
    bağlantı.close()

    ders_listesi = []
    toplam_not = 0
    toplam_devamsizlik = 0
    ders_sayisi = len(dersler)

    for d in dersler:
        ortalama = (d["vize"] * 0.3) + (d["final"] * 0.5) + (d["proje"] * 0.1) + (d["sunum"] * 0.1)
        toplam_not += ortalama
        toplam_devamsizlik += d["devamsizlik"]

        ders_listesi.append({
            "ders_kodu": d["ders_kodu"],
            "ders_adi": d["ders_adi"],
            "bolum_adi": d["bolum_adi"],
            "vize": d["vize"],
            "final": d["final"],
            "proje": d["proje"],
            "sunum": d["sunum"],
            "devamsizlik": d["devamsizlik"]
        })

    genel_ortalama = round(toplam_not / ders_sayisi, 2) if ders_sayisi > 0 else 0.0

    return jsonify({
        "durum": "basarili",
        "ad_soyad": ogrenci["ad_soyad"],
        "numara": ogrenci["ogrenci_numarasi"],
        "bolum": ogrenci["bolum_adi"],
        "istatistik": {
            "ortalama": genel_ortalama,
            "ders_sayisi": ders_sayisi,
            "toplam_devamsizlik": toplam_devamsizlik
        },
        "dersler": ders_listesi
    })



@app.route('/api/akademisyen/dersler', methods=['GET'])
def akademisyen_derslerini_getir():
    k_adi = request.args.get('kullanici_adi')
    if not k_adi:
        return jsonify({"durum": "hata", "mesaj": "Kullanıcı adı eksik!"}), 400

    bağlantı = veritabanı_bağlantısı_al()
    imlec = bağlantı.cursor()

    imlec.execute("""
        SELECT d.ders_kodu, d.ders_adi, b.bolum_adi, k.ad_soyad
        FROM Akademisyenler a
        JOIN Kullanicilar k ON a.kullanici_id = k.id
        JOIN Bolumler b ON a.bolum_id = b.id
        JOIN Dersler d ON d.akademisyen_id = a.id
        WHERE k.kullanici_adi = ?
    """, (k_adi,))
    
    dersler = imlec.fetchall()
    bağlantı.close()

    if not dersler:
        return jsonify({"durum": "basarili", "dersler": []})

    ders_listesi = []
    for d in dersler:
        ders_listesi.append({
            "ders_kodu": d["ders_kodu"],
            "ders_adi": d["ders_adi"],
            "bolum_adi": d["bolum_adi"]
        })

    return jsonify({
        "durum": "basarili",
        "ad_soyad": dersler[0]["ad_soyad"],
        "bolum": dersler[0]["bolum_adi"],
        "dersler": ders_listesi
    })



@app.route('/api/akademisyen/ders-ogrencileri', methods=['GET'])
def ders_ogrencilerini_getir():
    ders_kodu = request.args.get('ders_kodu')
    if not ders_kodu:
        return jsonify({"durum": "hata", "mesaj": "Ders kodu eksik!"}), 400

    bağlantı = veritabanı_bağlantısı_al()
    imlec = bağlantı.cursor()

    imlec.execute("""
        SELECT o.ogrenci_numarasi, k.ad_soyad, b.bolum_adi, dk.vize, dk.final, dk.proje, dk.sunum, dk.devamsizlik, dk.id as kayit_id
        FROM DersKayitlari dk
        JOIN Ogrenciler o ON dk.ogrenci_id = o.id
        JOIN Kullanicilar k ON o.kullanici_id = k.id
        JOIN Bolumler b ON o.bolum_id = b.id
        JOIN Dersler d ON dk.ders_kodu = d.ders_kodu
        WHERE d.ders_kodu = ?
    """, (ders_kodu,))
    
    ogrenciler = imlec.fetchall()
    bağlantı.close()

    ogrenci_listesi = []
    for o in ogrenciler:
        ogrenci_listesi.append({
            "kayit_id": o["kayit_id"],
            "numara": o["ogrenci_numarasi"],
            "ad_soyad": o["ad_soyad"],
            "bolum_adi": o["bolum_adi"],
            "vize": o["vize"],
            "final": o["final"],
            "proje": o["proje"],
            "sunum": o["sunum"],
            "devamsizlik": o["devamsizlik"]
        })

    return jsonify({
        "durum": "basarili",
        "ogrenciler": ogrenci_listesi
    })



@app.route('/api/akademisyen/notlari-kaydet', methods=['POST'])
def akademisyen_notlari_kaydet():
    veri = request.get_json()
    not_listesi = veri.get('notlar')

    if not not_listesi:
        return jsonify({"durum": "hata", "mesaj": "Kaydedilecek veri bulunamadı!"}), 400

    bağlantı = veritabanı_bağlantısı_al()
    imlec = bağlantı.cursor()

    try:
        for n in not_listesi:
            imlec.execute("""
                UPDATE DersKayitlari 
                SET vize = ?, final = ?, proje = ?, sunum = ?, devamsizlik = ?
                WHERE id = ?
            """, (
                float(n["vize"]), 
                float(n["final"]), 
                float(n["proje"]), 
                float(n["sunum"]), 
                int(n["devamsizlik"]), 
                int(n["kayit_id"])
            ))
        bağlantı.commit()
        return jsonify({"durum": "basarili", "mesaj": "Tüm öğrenci notları ve devamsızlık bilgileri kaydedildi!"})
    except Exception as hata:
        return jsonify({"durum": "hata", "mesaj": f"Veritabanı hatası: {str(hata)}"}), 500
    finally:
        bağlantı.close()



@app.route('/api/admin/kullanici-ekle', methods=['POST'])
def admin_kullanici_ekle():
    veri = request.get_json()
    rol = veri.get('rol')
    ad_soyad = veri.get('ad_soyad')
    kullanici_adi = veri.get('kullanici_adi')
    sifre = veri.get('sifre')
    bolum_id = veri.get('bolum_id')

    bağlantı = veritabanı_bağlantısı_al()
    imlec = bağlantı.cursor()

    try:

        imlec.execute("""
            INSERT INTO Kullanicilar (kullanici_adi, sifre, rol, ad_soyad) 
            VALUES (?, ?, ?, ?)
        """, (kullanici_adi, sifre, rol, ad_soyad))
        
        kullanici_id = imlec.lastrowid


        if rol == 'akademisyen':
            imlec.execute("""
                INSERT INTO Akademisyenler (kullanici_id, unvan, bolum_id) 
                VALUES (?, 'Dr. Öğr. Üyesi', ?)
            """, (kullanici_id, bolum_id))


        elif rol == 'ogrenci':
            imlec.execute("SELECT MAX(id) FROM Ogrenciler")
            son_id = imlec.fetchone()[0] or 0
            ogrenci_no = f"20260{bolum_id}0{son_id + 1}"
            
            imlec.execute("""
                INSERT INTO Ogrenciler (kullanici_id, ogrenci_numarasi, bolum_id) 
                VALUES (?, ?, ?)
            """, (kullanici_id, ogrenci_no, bolum_id))
            
            yeni_ogrenci_id = imlec.lastrowid
            

            imlec.execute("SELECT ders_kodu FROM Dersler WHERE bolum_id = ?", (bolum_id,))
            bolum_dersleri = imlec.fetchall()
            
            for ders in bolum_dersleri:
                imlec.execute("""
                    INSERT INTO DersKayitlari (ogrenci_id, ders_kodu, vize, final, proje, sunum, devamsizlik)
                    VALUES (?, ?, 0, 0, 0, 0, 0)
                """, (yeni_ogrenci_id, ders["ders_kodu"]))

        bağlantı.commit()
        return jsonify({"durum": "basarili", "mesaj": "Kullanıcı ve ilişkili tüm ders kayıtları başarıyla sisteme işlendi!"})
    
    except sqlite3.IntegrityError:
        return jsonify({"durum": "hata", "mesaj": "Bu kullanıcı adı zaten sistemde mevcut!"}), 400
    finally:
        bağlantı.close()


@app.route('/api/admin/kullanicilar', methods=['GET'])
def admin_kullanici_listesi():
    bağlantı = veritabanı_bağlantısı_al()
    imlec = bağlantı.cursor()
    
    imlec.execute("""
        SELECT id, kullanici_adi, rol, ad_soyad 
        FROM Kullanicilar 
        WHERE rol != 'admin'
        ORDER BY id DESC
    """)
    kullanicilar = imlec.fetchall()

    liste = []
    for k in kullanicilar:
        dersler_str = ""
        if k["rol"] == "ogrenci":
            imlec.execute("""
                SELECT dk.ders_kodu 
                FROM DersKayitlari dk
                JOIN Ogrenciler o ON dk.ogrenci_id = o.id
                WHERE o.kullanici_id = ?
            """, (k["id"],))
            kayitlar = imlec.fetchall()
            dersler_str = ", ".join([r["ders_kodu"] for r in kayitlar]) if kayitlar else "Ders Kaydı Yok"

        liste.append({
            "id": k["id"],
            "kullanici_adi": k["kullanici_adi"],
            "rol": k["rol"].capitalize(),
            "ad_soyad": k["ad_soyad"],
            "program": dersler_str
        })
        
    bağlantı.close()
    return jsonify({"durum": "basarili", "kullanicilar": liste})


@app.route('/api/admin/ders-ekle', methods=['POST'])
def admin_ders_ekle():
    veri = request.get_json()
    ders_kodu = veri.get('ders_kodu')
    ders_adi = veri.get('ders_adi')
    bolum_id = veri.get('bolum_id')
    akademisyen_id = veri.get('akademisyen_id')

    bağlantı = veritabanı_bağlantısı_al()
    imlec = bağlantı.cursor()

    try:
        imlec.execute("""
            INSERT INTO Dersler (ders_kodu, ders_adi, akademisyen_id, bolum_id) 
            VALUES (?, ?, ?, ?)
        """, (ders_kodu, ders_adi, akademisyen_id, bolum_id))
        bağlantı.commit()
        return jsonify({"durum": "basarili", "mesaj": "Yeni ders tanımlandı ve akademisyene atandı!"})
    except sqlite3.IntegrityError:
        return jsonify({"durum": "hata", "mesaj": "Bu ders kodu zaten sistemde mevcut!"}), 400
    finally:
        bağlantı.close()


@app.route('/api/admin/kullanici-sil/<int:kullanici_id>', methods=['DELETE'])
def admin_kullanici_sil(kullanici_id):
    bağlantı = veritabanı_bağlantısı_al()
    imlec = bağlantı.cursor()
    try:
        imlec.execute("DELETE FROM Kullanicilar WHERE id = ?", (kullanici_id,))
        bağlantı.commit()
        return jsonify({"durum": "basarili", "mesaj": "Kullanıcı ve tüm verileri sistemden kalıcı olarak temizlendi!"})
    except Exception as e:
        return jsonify({"durum": "hata", "mesaj": f"Silme hatası: {str(e)}"}), 500
    finally:
        bağlantı.close()


@app.route('/api/admin/dersler', methods=['GET'])
def admin_ders_listesi():
    bağlantı = veritabanı_bağlantısı_al()
    imlec = bağlantı.cursor()
    
    imlec.execute("""
        SELECT d.ders_kodu, d.ders_adi, b.bolum_adi, k.ad_soyad as hoca_ad
        FROM Dersler d
        JOIN Bolumler b ON d.bolum_id = b.id
        JOIN Akademisyenler a ON d.akademisyen_id = a.id
        JOIN Kullanicilar k ON a.kullanici_id = k.id
        ORDER BY d.ders_kodu DESC
    """)
    dersler = imlec.fetchall()
    bağlantı.close()

    liste = []
    for d in dersler:
        liste.append({
            "ders_kodu": d["ders_kodu"],
            "ders_adi": d["ders_adi"],
            "bolum_adi": d["bolum_adi"],
            "hoca_ad": d["hoca_ad"]
        })
    return jsonify({"durum": "basarili", "dersler": liste})


@app.route('/api/admin/ders-sil/<string:ders_kodu>', methods=['DELETE'])
def admin_ders_sil(ders_kodu):
    bağlantı = veritabanı_bağlantısı_al()
    imlec = bağlantı.cursor()
    try:
        imlec.execute("DELETE FROM Dersler WHERE ders_kodu = ?", (ders_kodu,))
        bağlantı.commit()
        return jsonify({"durum": "basarili", "mesaj": f"{ders_kodu} kodlu ders başarıyla silindi!"})
    except Exception as e:
        return jsonify({"durum": "hata", "mesaj": f"Ders silme hatası: {str(e)}"}), 500
    finally:
        bağlantı.close()


if __name__ == '__main__':
    app.run(debug=True, port=5000)