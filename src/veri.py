# Tüm veriler burada. Sonra gerçek veritabanına bağlanacak.
import os
import uuid
from datetime import datetime

# ---------- GİRİŞ BİLGİLERİ ----------
ADMIN_KULLANICI = "RecepYasar"
ADMIN_SIFRE = "133745"
ADMIN = {"ad": "Recep Yaşar", "daire": "Yönetici", "admin": True}

# ---------- ÖDEME BİLGİSİ (Ödeme Yap sekmesi) ----------
# Şimdilik sahte IBAN. Gerçeğini buraya yazınca ekran kendiliğinden güncellenir.
HESAP = {"iban": "TR12 3456 7890 1234 5678 9012 34", "isim": "Recep Yaşar"}

# Her daireye verilecek davet kodu. Admin, profil sekmesinden kodların adını
# değiştirebilir. "kullanan": kodla hesap kuran kişinin adı (boşsa kullanılmadı).
DAVET_KODLARI = [
    {"kod": f"APARTMAN_{i}", "apt": 12, "daire": i, "kullanan": None}
    for i in range(1, 6)
]


def norm(s):
    """Büyük/küçük harf ayrımını kaldırır (Türkçe I/İ dahil)."""
    return (s or "").replace("İ", "i").replace("I", "ı").lower()


def kod_bul(kod):
    """Yazılan koda ait daire kaydını döndürür (büyük/küçük harf fark etmez)."""
    for d in DAVET_KODLARI:
        if norm(d["kod"]) == norm(kod.strip()):
            return d
    return None


# Hesabını kuran daire sakinleri: norm(kullanıcı_adı) -> bilgiler
KAYITLI = {}

# ---------- ÖRNEK VERİLER ----------
AIDAT_ODENDI = True
ODENMEMIS_SAYI = 0
ODENMEMIS_TUTAR = 0
SON_ODENENLER = [
    ("Kasım 2023", 250),
    ("Ekim 2023", 250),
    ("Eylül 2023", 250),
]

# ---------- KASA ----------
# Bakiye bir sözlükte duruyor ki başka dosyalar import ettiğinde güncel değeri
# görsün (düz bir sayı olsaydı import anındaki değerde kalırdı).
KASA = {"bakiye": 0}

def bu_yil():
    """Bugünün yılı (uygulama yıllarca açık kalsa da hep güncel)."""
    return datetime.now().year

# (açıklama, tutar, tarih) — en yeni en üstte. Tutar eksi = gider, artı = gelir.
_ELEKTRIK = ("Elektrik Faturası", -1850, "07 Kas")
_TEMIZLIK = ("Temizlik Malzemeleri", -450, "12 Kas")
_ASANSOR = ("Asansör Bakımı", -1200, "08 Kas")
_MERDIVEN = ("Merdiven Elektriği", -320, "10 Kas")

KASA_HAREKETLERI = []

AYLAR = ["Oca", "Şub", "Mar", "Nis", "May", "Haz",
         "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]
AYLAR_UZUN = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
              "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]


def bu_donem():
    """(yıl, ay) — giderlerin hangi aya ait olduğunu anlamak için."""
    simdi = datetime.now()
    return (simdi.year, simdi.month)


def hareket_ekle(ad, tutar):
    """Kasaya hareket ekler (gider için eksi, gelir için artı tutar). Hareketi döndürür."""
    simdi = datetime.now()
    tarih = f"{simdi.day:02d} {AYLAR[simdi.month - 1]} {simdi.year}"
    h = (ad, tutar, tarih)
    KASA_HAREKETLERI.insert(0, h)
    KASA["bakiye"] += tutar
    return h


def hareket_geri_al(h, kanit_sil=True):
    """Daha önce eklenen bir hareketi kasadan çıkarır ve bakiyeyi eski haline getirir.
    kanit_sil=False ise hareketin kanıt dosyaları silinmez."""
    if h is None:
        return
    for i, x in enumerate(KASA_HAREKETLERI):
        if x is h:
            del KASA_HAREKETLERI[i]
            KASA["bakiye"] -= h[1]
            break
    kayitlar = KANITLAR.pop(id(h), [])
    if kanit_sil:
        for k in kayitlar:
            kanit_dosyasi_sil(k)


# ---------- GİDER KANITLARI (fotoğraf / PDF) ----------
# Dosyalar KANIT_KLASORU'ne yazılır. Hareketler demet olduğu için kanıtlar
# hareketin kimliğiyle (id) eşleştirilir: id(hareket) -> [kanıt kaydı, ...]
# Telefonda uygulamanın kendi yazılabilir klasörü (Flet verir); bilgisayarda dosyanın yanı.
KANIT_KLASORU = os.path.join(
    os.environ.get("FLET_APP_STORAGE_DATA") or os.path.dirname(os.path.abspath(__file__)),
    "kanitlar",
)
KANITLAR = {}


def kanit_al(h):
    """Hareketin kanıt kayıtları (liste kopyası)."""
    return list(KANITLAR.get(id(h), []))


def kanit_ekle(h, kayit):
    KANITLAR.setdefault(id(h), []).append(kayit)


def kanit_yolu(kayit):
    return os.path.join(KANIT_KLASORU, kayit["dosya"])


def kanit_diske_yaz(k):
    """kanit_hazirla çıktısını kanıt klasörüne yazar, kayıt sözlüğünü döndürür."""
    os.makedirs(KANIT_KLASORU, exist_ok=True)
    dosya = f"{uuid.uuid4().hex}.{k['uzanti']}"
    with open(os.path.join(KANIT_KLASORU, dosya), "wb") as f:
        f.write(k["veri"])
    return {"ad": k["ad"], "tur": k["tur"], "dosya": dosya, "boyut": k["boyut"]}


def kanit_dosyasi_sil(kayit):
    try:
        os.remove(kanit_yolu(kayit))
    except OSError:
        pass


# ---------- GİDER KALEMLERİ (admin, Giderler sekmesi) ----------
# "ikon": Flet ikon adı (yoksa None). "kayit": bu dönemde kasaya işlenen hareket,
# "donem": o hareketin ait olduğu (yıl, ay). Aynı ay içinde tekrar kaydedilirse
# yeni hareket açılmaz, eski kayıt düzeltilir.
GIDER_KALEMLERI = [
    {"ad": "Elektrik Faturası", "ikon": "ELECTRIC_BOLT", "tutar": 1850,
     "kayit": None, "donem": None},
    {"ad": "Temizlik Malzemeleri", "ikon": "CLEANING_SERVICES", "tutar": 450,
     "kayit": None, "donem": None},
    {"ad": "Asansör Bakımı", "ikon": "ELEVATOR", "tutar": 1200,
     "kayit": None, "donem": None},
    {"ad": "Merdiven Parası", "ikon": None, "tutar": 320,
     "kayit": None, "donem": None},
]


def gider_kaydet(kalem, tutar, kanitlar=None):
    """Kalemin bu ayki giderini kasaya işler. Aynı ay tekrar çağrılırsa düzeltir
    (eski kanıtlar yeni kayda taşınır). kanitlar: kanit_hazirla çıktılarının listesi.
    Düzeltme yapıldıysa True, yeni kayıt açıldıysa False döndürür."""
    donem = bu_donem()
    duzeltme = kalem.get("kayit") is not None and kalem.get("donem") == donem
    eski_kanitlar = []
    if duzeltme:
        eski = kalem["kayit"]
        eski_kanitlar = KANITLAR.pop(id(eski), [])
        hareket_geri_al(eski, kanit_sil=False)
    h = hareket_ekle(kalem["ad"], -tutar)
    kalem["kayit"] = h
    kalem["donem"] = donem
    kalem["tutar"] = tutar
    for k in eski_kanitlar:
        kanit_ekle(h, k)
    for k in kanitlar or []:
        kanit_ekle(h, kanit_diske_yaz(k))
    return duzeltme


def gider_kalemi_ekle(ad):
    """Listenin en üstüne yeni (henüz tutarı girilmemiş) gider kalemi ekler."""
    kalem = {"ad": ad, "ikon": None, "tutar": 0, "kayit": None, "donem": None}
    GIDER_KALEMLERI.insert(0, kalem)
    return kalem


def gider_kalemi_sil(kalem):
    """Kalemi listeden kaldırır. Kasa hareketleri (geçmiş) silinmez."""
    GIDER_KALEMLERI[:] = [k for k in GIDER_KALEMLERI if k is not kalem]


# ---------- AİDAT (GELİRLER) ----------
AIDAT_TUTARI = 250  # her daire için aylık aidat (TL)
ODEME_GUNU = 1      # aidat her ayın 1'inde ödenir
# "Ödenmemiş aidat" sayısı bu yıl ve aydan itibaren sayılır (örn. 2026 Ocak).
TAKIP_BASLANGIC_YIL = 2026
TAKIP_BASLANGIC_AY = 1
ODEMELER = {}       # daire no -> ödenen aylar {(yıl, ay), ...}  (tüm yıllar birlikte)
AIDAT_HAREKET = {}  # (daire, yıl, ay) -> kasaya işlenen hareket (geri almak için)


# Yöneticinin kendi dairesi. Gelirler listesinde yöneticinin adıyla görünür,
# davet kodu yoktur (DAVET_KODLARI içinde değil, ayrı tutulur).
KENDI_DAIRE = {"kod": "Yönetici", "apt": 12, "daire": "admin",
               "kullanan": None, "ozel": True}


def daire_ismi(d):
    """Kişinin görünen adı. Yönetici -> kendi adı; admin koda isim verdiyse o isim
    ('Ali_Kaya' -> 'Ali Kaya'); yoksa hesabı kuran kişinin kullanıcı adı; hiçbiri
    yoksa None."""
    if d.get("ozel"):
        return ADMIN["ad"]
    if norm(d["kod"]) != norm(f"APARTMAN_{d['daire']}"):
        return d["kod"].replace("_", " ")
    return d["kullanan"] or None


def daire_adi(d):
    isim = daire_ismi(d)
    if d.get("ozel"):
        return f"{isim} (Yönetici)"
    return f"Daire {d['daire']} - {isim}" if isim else f"Daire {d['daire']}"


def odendi_mi(daire, ay, yil=None):
    return (yil or bu_yil(), ay) in ODEMELER.get(daire, set())


def odeme_degistir(d, ay, yil=None):
    """Ayı ödendi <-> ödenmedi yapar ve kasaya işler. Yeni durumu (ödendi mi) döndürür."""
    yil = yil or bu_yil()
    daire = d["daire"]
    aylar = ODEMELER.setdefault(daire, set())
    if (yil, ay) in aylar:
        aylar.discard((yil, ay))
        hareket_geri_al(AIDAT_HAREKET.pop((daire, yil, ay), None))
        return False
    aylar.add((yil, ay))
    isim = daire_ismi(d) or f"Daire {daire}"
    AIDAT_HAREKET[(daire, yil, ay)] = hareket_ekle(
        f"Aidat Geliri - {isim} ({AYLAR_UZUN[ay - 1]} {yil})", AIDAT_TUTARI
    )
    return True


BILDIRIMLER = []  # örn: ["Ekim aidatınız gecikti!"]  -> doluysa kırmızı nokta çıkar


def kullanici_dairesi(ad):
    """Hesabı kurulmuş bir daire sakininin daire numarasını döndürür (yoksa None)."""
    k = KAYITLI.get(norm(ad))
    return k["daire"] if k else None


def odenen_aylar(kul):
    """Giriş yapan kullanıcının ödediği aylar: {(yıl, ay), ...} (yönetici için kendi dairesi)."""
    if kul.get("admin"):
        daire = KENDI_DAIRE["daire"]
    else:
        daire = kullanici_dairesi(kul["ad"])
    return ODEMELER.get(daire, set()) if daire is not None else set()