# Tüm veriler burada. Sonra gerçek veritabanına bağlanacak.
import json
import os
import secrets
import traceback
import uuid
from datetime import date, datetime, timedelta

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
    {"kod": f"APARTMAN_{i}", "apt": 12, "daire": i, "no": str(i), "kullanan": None}
    for i in range(1, 6)
]


def norm(s):
    """Büyük/küçük harf ayrımını kaldırır (Türkçe I/İ dahil)."""
    return (s or "").replace("İ", "i").replace("I", "ı").lower()


def kod_bul(kod):
    """Yazılan koda ait daire kaydını döndürür. Büyük/küçük harf birebir aynı olmalı."""
    kod = (kod or "").strip()
    for d in DAVET_KODLARI:
        if d["kod"] == kod:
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
    no = d.get("no") or d["daire"]
    return f"Daire {no} - {isim}" if isim else f"Daire {no}"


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
        _odeme_bildirimi(
            daire,
            f"{AYLAR_UZUN[ay - 1]} {yil} aidat ödemesi yönetici tarafından geri alındı.",
            "uyari",
        )
        return False
    aylar.add((yil, ay))
    isim = daire_ismi(d) or f"Daire {daire}"
    AIDAT_HAREKET[(daire, yil, ay)] = hareket_ekle(
        f"Aidat Geliri - {isim} ({AYLAR_UZUN[ay - 1]} {yil})", AIDAT_TUTARI
    )
    _odeme_bildirimi(daire, f"{AYLAR_UZUN[ay - 1]} {yil} aidatınız ödenmiştir.", "odeme")
    return True




def kullanici_dairesi(ad):
    """Hesabı kurulmuş bir daire sakininin daire numarasını döndürür (yoksa None)."""
    k = KAYITLI.get(norm(ad))
    return k["daire"] if k else None


def daire_goster(kul):
    """Üst barda / profilde görünen daire yazısı. Admin'in girdiği güncel no'yu kullanır."""
    if kul.get("admin"):
        return kul["daire"]
    k = KAYITLI.get(norm(kul["ad"]))
    if k:
        for d in DAVET_KODLARI:
            if d["daire"] == k["daire"]:
                return f"Daire {d.get('no') or d['daire']}"
    return kul["daire"]


def odenen_aylar(kul):
    """Giriş yapan kullanıcının ödediği aylar: {(yıl, ay), ...} (yönetici için kendi dairesi)."""
    if kul.get("admin"):
        daire = KENDI_DAIRE["daire"]
    else:
        daire = kullanici_dairesi(kul["ad"])
    return ODEMELER.get(daire, set()) if daire is not None else set()


def kullanici_anahtari(kul):
    """Bildirim ve tercihlerin tutulduğu anahtar: yönetici için "admin", daire sakini
    için daire numarası (hesabı yoksa None)."""
    if kul.get("admin"):
        return KENDI_DAIRE["daire"]
    return kullanici_dairesi(kul["ad"])


# ---------- BİLDİRİMLER (daire başına) ----------
# daire -> [{"id","mesaj","tarih","okundu","tur","anahtar"}, ...]  (en yeni en üstte)
BILDIRIMLER = {}
# daire -> {"bildirim_acik": bildirimler açık mı, "hatirlat_gun": ödemeye kaç gün kala
# hatırlatılsın (None = hatırlatma yok)}
TERCIHLER = {}
_GONDERILEN = set()  # (daire, anahtar): tekrar gönderilmesin (bildirim silinse bile)
EN_COK_BILDIRIM = 50


def tercih(daire):
    return TERCIHLER.setdefault(daire, {"bildirim_acik": True, "hatirlat_gun": None})


def tercih_ayarla(daire, **degerler):
    tercih(daire).update(degerler)


def bildirim_gonder(daire, mesaj, tur="bilgi", anahtar=None):
    """Daireye bildirim bırakır. Bildirimler kapalıysa ya da aynı anahtarla daha önce
    gönderildiyse göndermez. Gönderildiyse True döner."""
    if daire is None or not tercih(daire)["bildirim_acik"]:
        return False
    if anahtar is not None:
        if (daire, anahtar) in _GONDERILEN:
            return False
        _GONDERILEN.add((daire, anahtar))
    simdi = datetime.now()
    liste = BILDIRIMLER.setdefault(daire, [])
    liste.insert(0, {
        "id": uuid.uuid4().hex,
        "mesaj": mesaj,
        "tarih": f"{simdi.day:02d} {AYLAR[simdi.month - 1]} {simdi.year} "
                 f"{simdi.hour:02d}:{simdi.minute:02d}",
        "okundu": False,
        "tur": tur,
        "anahtar": anahtar,
    })
    del liste[EN_COK_BILDIRIM:]
    return True


def _odeme_bildirimi(daire, mesaj, tur):
    """Yönetici bir ayı işaretleyince o dairedeki kişiye haber verir
    (yöneticinin kendi dairesi için bildirim gitmez)."""
    if daire != KENDI_DAIRE["daire"]:
        bildirim_gonder(daire, mesaj, tur)


def hatirlatma_uret(daire, bugun=None):
    """Kişinin seçtiği "ödemeye kaç gün kala" sınırına girildiyse, henüz ödenmemiş
    yaklaşan aidat için (dönem başına bir kez) hatırlatma bildirimi bırakır."""
    ayar = tercih(daire)
    gun = ayar["hatirlat_gun"]
    if gun is None or not ayar["bildirim_acik"]:
        return
    bugun = bugun or date.today()
    if bugun.day <= ODEME_GUNU:
        vade = date(bugun.year, bugun.month, ODEME_GUNU)
    elif bugun.month == 12:
        vade = date(bugun.year + 1, 1, ODEME_GUNU)
    else:
        vade = date(bugun.year, bugun.month + 1, ODEME_GUNU)
    if (vade.year, vade.month) in ODEMELER.get(daire, set()):
        return  # o ay zaten (peşin) ödenmiş
    kalan = (vade - bugun).days
    if kalan > gun:
        return
    ay_adi = f"{AYLAR_UZUN[vade.month - 1]} {vade.year}"
    if kalan == 0:
        mesaj = f"Bugün {ay_adi} aidatının ödeme günü."
    elif kalan == 1:
        mesaj = f"{ay_adi} aidatının ödemesine 1 gün kaldı (yarın)."
    else:
        mesaj = f"{ay_adi} aidatının ödemesine {kalan} gün kaldı."
    bildirim_gonder(
        daire, mesaj, "hatirlatma", anahtar=f"hatirlatma-{vade.year}-{vade.month}"
    )


def bildirimler(kul):
    """Kullanıcının bildirimleri (en yeni üstte). Önce vakti gelen hatırlatmaları üretir."""
    daire = kullanici_anahtari(kul)
    if daire is None:
        return []
    hatirlatma_uret(daire)
    return list(BILDIRIMLER.get(daire, []))


def okunmamis_var(kul):
    """Zil üstündeki kırmızı nokta için: okunmamış bildirim var mı (kapalıysa hayır)."""
    daire = kullanici_anahtari(kul)
    if daire is None or not tercih(daire)["bildirim_acik"]:
        return False
    return any(not b["okundu"] for b in bildirimler(kul))


def hepsini_okundu(kul):
    daire = kullanici_anahtari(kul)
    for b in BILDIRIMLER.get(daire, []):
        b["okundu"] = True


def bildirimleri_temizle(kul):
    daire = kullanici_anahtari(kul)
    if daire is not None:
        BILDIRIMLER[daire] = []


# ---------- "BENİ HATIRLA" OTURUMLARI ----------
# Tarayıcıya şifre yazılmaz; sadece rastgele bir anahtar (token) saklanır.
OTURUMLAR = {}  # token -> {"kullanici": {...}, "bitis": datetime}
OTURUM_GUN = 30


def oturum_ac(kul):
    token = secrets.token_urlsafe(32)
    OTURUMLAR[token] = {
        "kullanici": dict(kul),
        "bitis": datetime.now() + timedelta(days=OTURUM_GUN),
    }
    return token


def oturum_bul(token):
    """Geçerli bir oturum anahtarıysa kullanıcıyı döndürür, değilse None."""
    kayit = OTURUMLAR.get(token or "")
    if not kayit:
        return None
    kul = kayit["kullanici"]
    if kayit["bitis"] < datetime.now() or (
        not kul.get("admin") and norm(kul["ad"]) not in KAYITLI  # hesap silinmişse
    ):
        OTURUMLAR.pop(token, None)
        return None
    return dict(kul)


def oturum_kapat(token):
    OTURUMLAR.pop(token, None)


# ---------- ŞİFRE SIFIRLAMA (yönetici onaylı) ----------
# Yönetici profilden "Şifre Sıfırla"ya basar, 6 haneli tek kullanımlık kod üretilir ve
# kullanıcıya söylenir. Kullanıcı giriş ekranındaki "Şifremi unuttum"dan kodla yeni
# şifresini belirler.
SIFIRLAMA_GECERLILIK_SAAT = 24
SIFIRLAMA_EN_COK_DENEME = 5  # yanlış kod bu kadar girilirse kod iptal olur
SIFIRLAMA_KODLARI = {}  # norm(kullanıcı_adı) -> {"kod", "bitis", "deneme"}


def sifirlama_kodu_uret(ad):
    """Hesabı olan kullanıcı için yeni sıfırlama kodu üretir (eskisi geçersiz olur).
    Kullanıcı yoksa None döner."""
    anahtar = norm(ad)
    if anahtar not in KAYITLI:
        return None
    kod = f"{secrets.randbelow(1_000_000):06d}"
    SIFIRLAMA_KODLARI[anahtar] = {
        "kod": kod,
        "bitis": datetime.now() + timedelta(hours=SIFIRLAMA_GECERLILIK_SAAT),
        "deneme": 0,
    }
    return kod


def sifirlama_kodu_sil(ad):
    SIFIRLAMA_KODLARI.pop(norm(ad), None)


def sifre_sifirla(ad, kod, yeni_sifre):
    """Kod doğruysa şifreyi değiştirir. (başarılı mı, kullanıcıya gösterilecek mesaj)
    döndürür. Kullanıcının "beni hatırla" oturumları da kapatılır."""
    genel = "Kullanıcı adı veya kod hatalı."
    anahtar = norm((ad or "").strip())
    kayit = KAYITLI.get(anahtar)
    rec = SIFIRLAMA_KODLARI.get(anahtar)
    if not kayit or not rec:
        return False, genel
    if rec["bitis"] < datetime.now():
        SIFIRLAMA_KODLARI.pop(anahtar, None)
        return False, "Kodun süresi dolmuş. Yöneticiden yenisini iste."
    if rec["deneme"] >= SIFIRLAMA_EN_COK_DENEME:
        SIFIRLAMA_KODLARI.pop(anahtar, None)
        return False, "Çok fazla hatalı deneme. Yöneticiden yeni kod iste."
    if not secrets.compare_digest((kod or "").strip().encode(), rec["kod"].encode()):
        rec["deneme"] += 1
        return False, genel
    kayit["sifre"] = yeni_sifre
    SIFIRLAMA_KODLARI.pop(anahtar, None)
    for token in [
        tk for tk, v in OTURUMLAR.items()
        if not v["kullanici"].get("admin") and norm(v["kullanici"]["ad"]) == anahtar
    ]:
        OTURUMLAR.pop(token, None)
    return True, "Şifren değişti ✓ Giriş ekranına yönlendiriliyorsun..."


# ---------- KALICI DEPOLAMA (telefonda JSON dosyası) ----------
# Bütün veriler tek bir veri.json dosyasında tutulur. Telefonda uygulamanın kendi
# kalıcı klasörüne (FLET_APP_STORAGE_DATA), bilgisayarda dosyanın yanına yazılır.
# Uygulama kapanıp açılınca ya da güncellenince veriler yerinde kalır.
VERI_DOSYASI = os.path.join(
    os.environ.get("FLET_APP_STORAGE_DATA") or os.path.dirname(os.path.abspath(__file__)),
    "veri.json",
)
_KAYIT = {"yuklendi": False, "son": None}


def _anlik():
    """Tüm verinin JSON'a çevrilebilir kopyası. Hareketler demet olduğu için diğer
    kayıtlar (kanıt, gider kalemi, aidat) onlara KASA_HAREKETLERI içindeki sıra
    numarasıyla bağlanır."""
    idx = {id(h): i for i, h in enumerate(KASA_HAREKETLERI)}
    return {
        "surum": 1,
        "davet_kodlari": DAVET_KODLARI,
        "kayitli": KAYITLI,
        "kasa_bakiye": KASA["bakiye"],
        "hareketler": [list(h) for h in KASA_HAREKETLERI],
        "kanitlar": {str(idx[k]): v for k, v in KANITLAR.items() if k in idx},
        "gider_kalemleri": [
            {
                **k,
                "kayit": idx.get(id(k["kayit"])) if k.get("kayit") is not None else None,
                "donem": list(k["donem"]) if k.get("donem") else None,
            }
            for k in GIDER_KALEMLERI
        ],
        "odemeler": [[d, sorted([y, a] for y, a in aylar)] for d, aylar in ODEMELER.items()],
        "aidat_hareket": [
            [d, y, a, idx[id(h)]]
            for (d, y, a), h in AIDAT_HAREKET.items()
            if id(h) in idx
        ],
        "bildirimler": [[d, liste] for d, liste in BILDIRIMLER.items()],
        "tercihler": [[d, ayar] for d, ayar in TERCIHLER.items()],
        "gonderilen": [list(x) for x in _GONDERILEN],
        "oturumlar": {
            tk: {"kullanici": v["kullanici"], "bitis": v["bitis"].isoformat()}
            for tk, v in OTURUMLAR.items()
        },
        "sifirlama": {
            k: {"kod": v["kod"], "bitis": v["bitis"].isoformat(), "deneme": v["deneme"]}
            for k, v in SIFIRLAMA_KODLARI.items()
        },
    }


def verileri_kaydet():
    """Veri değiştiyse veri.json'a yazar (değişmediyse hiçbir şey yapmaz).
    Önce geçici dosyaya yazılıp yerine taşınır: yazarken kapanırsa eski dosya bozulmaz."""
    if not _KAYIT["yuklendi"]:  # yüklemeden yazma: eski veriyi boş veriyle ezmesin
        return False
    try:
        metin = json.dumps(_anlik(), ensure_ascii=False)
    except Exception:
        traceback.print_exc()
        return False
    if metin == _KAYIT["son"]:
        return True
    try:
        os.makedirs(os.path.dirname(VERI_DOSYASI), exist_ok=True)
        gecici = VERI_DOSYASI + ".tmp"
        with open(gecici, "w", encoding="utf-8") as f:
            f.write(metin)
        os.replace(gecici, VERI_DOSYASI)
        _KAYIT["son"] = metin
        return True
    except OSError:
        traceback.print_exc()
        return False


def verileri_yukle():
    """veri.json varsa içindekileri belleğe yükler (yalnızca bir kez). Dosya yoksa ya da
    bozuksa varsayılan verilerle başlar; bozuk dosya veri.json.bozuk adıyla saklanır."""
    if _KAYIT["yuklendi"]:
        return
    if os.path.exists(VERI_DOSYASI):
        try:
            with open(VERI_DOSYASI, encoding="utf-8") as f:
                d = json.load(f)

            davet = d["davet_kodlari"]
            for x in davet:
                x.setdefault("no", str(x["daire"]))
            hareketler = [tuple(h) for h in d["hareketler"]]
            kalemler = []
            for k in d["gider_kalemleri"]:
                k = dict(k)
                k["kayit"] = hareketler[k["kayit"]] if k.get("kayit") is not None else None
                k["donem"] = tuple(k["donem"]) if k.get("donem") else None
                kalemler.append(k)
            simdi = datetime.now()
            yeni = {
                "davet": davet,
                "kayitli": d["kayitli"],
                "bakiye": d["kasa_bakiye"],
                "hareketler": hareketler,
                "kanitlar": {id(hareketler[int(i)]): v for i, v in d["kanitlar"].items()},
                "kalemler": kalemler,
                "odemeler": {x[0]: {tuple(a) for a in x[1]} for x in d["odemeler"]},
                "aidat": {(x[0], x[1], x[2]): hareketler[x[3]] for x in d["aidat_hareket"]},
                "bildirimler": {x[0]: x[1] for x in d["bildirimler"]},
                "tercihler": {x[0]: x[1] for x in d["tercihler"]},
                "gonderilen": {tuple(x) for x in d["gonderilen"]},
                "oturumlar": {
                    tk: {"kullanici": v["kullanici"], "bitis": datetime.fromisoformat(v["bitis"])}
                    for tk, v in d["oturumlar"].items()
                    if datetime.fromisoformat(v["bitis"]) > simdi
                },
                "sifirlama": {
                    k: {
                        "kod": v["kod"],
                        "bitis": datetime.fromisoformat(v["bitis"]),
                        "deneme": v["deneme"],
                    }
                    for k, v in d["sifirlama"].items()
                },
            }
        except Exception:
            traceback.print_exc()
            try:
                os.replace(VERI_DOSYASI, VERI_DOSYASI + ".bozuk")
            except OSError:
                pass
        else:
            # Başka dosyalar bu nesneleri import ettiği için yerinde güncellenir
            DAVET_KODLARI[:] = yeni["davet"]
            KAYITLI.clear()
            KAYITLI.update(yeni["kayitli"])
            KASA["bakiye"] = yeni["bakiye"]
            KASA_HAREKETLERI[:] = yeni["hareketler"]
            KANITLAR.clear()
            KANITLAR.update(yeni["kanitlar"])
            GIDER_KALEMLERI[:] = yeni["kalemler"]
            ODEMELER.clear()
            ODEMELER.update(yeni["odemeler"])
            AIDAT_HAREKET.clear()
            AIDAT_HAREKET.update(yeni["aidat"])
            BILDIRIMLER.clear()
            BILDIRIMLER.update(yeni["bildirimler"])
            TERCIHLER.clear()
            TERCIHLER.update(yeni["tercihler"])
            _GONDERILEN.clear()
            _GONDERILEN.update(yeni["gonderilen"])
            OTURUMLAR.clear()
            OTURUMLAR.update(yeni["oturumlar"])
            SIFIRLAMA_KODLARI.clear()
            SIFIRLAMA_KODLARI.update(yeni["sifirlama"])
    _KAYIT["yuklendi"] = True
