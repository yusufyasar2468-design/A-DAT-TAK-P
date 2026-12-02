# Yönetici sekmesi (alt menüde sadece admin görür): Gelirler / Giderler düzenleme
import flet as ft
from tema import GOLGE, MOR_GOLGE
from bilesenler import kart, secili_yil, yil_secici
from kanit import dosya_sec, kanit_hazirla
from veri import (
    AIDAT_TUTARI,
    AYLAR,
    AYLAR_UZUN,
    DAVET_KODLARI,
    KENDI_DAIRE,
    GIDER_KALEMLERI,
    daire_adi,
    odendi_mi,
    odeme_degistir,
    gider_kaydet,
    gider_kalemi_ekle,
    gider_kalemi_sil,
    hareket_ekle,
    hareket_geri_al,
    KASA,
)

YESIL = "#22C55E"
KIRMIZI = "#EF4444"


# ---------- küçük yardımcılar ----------
def tl(n):
    """1850 -> '1.850'"""
    return f"{n:,}".replace(",", ".")


def tutar_oku(s):
    """'1.850 TL' -> 1850. Geçersizse None."""
    s = (s or "").upper().replace("TL", "").replace("₺", "")
    s = s.replace(".", "").replace(" ", "")
    if s.isascii() and s.isdigit() and int(s) > 0:
        return int(s)
    return None


def simge(ad, yedek=None):
    """ft.Icons içinde ad varsa onu verir, yoksa yedeği (ikon adı yanlışsa uygulama çökmesin)."""
    return getattr(ft.Icons, ad, yedek) if ad else yedek


def dolgu_rengi(t, app):
    """Buton ve seçili sekme rengi: koyu temada biraz daha parlak mor."""
    return "#6D28D9" if app.durum["koyu"] else t["ust"]


def metin_kutusu(t, deger, ipucu, **kw):
    return ft.TextField(
        value=deger,
        hint_text=ipucu,
        dense=True,
        text_size=17,
        border_radius=14,
        border_width=1.5,
        border_color="#66" + t["yazi_soluk"][1:],
        focused_border_color=t["vurgu"],
        color=t["yazi"],
        bgcolor=t["bg"],
        filled=True,
        hint_style=ft.TextStyle(color=t["yazi_soluk"]),
        **kw,
    )


def kucuk_buton(yazi, renk, yazi_renk):
    return ft.Container(
        expand=1,
        bgcolor=renk,
        border_radius=12,
        padding=10,
        alignment=ft.Alignment(0, 0),
        content=ft.Text(yazi, size=14, weight=ft.FontWeight.BOLD, color=yazi_renk),
    )


# ---------- üstteki Gelirler / Giderler geçişi ----------
def gecis(t, app, dolgu):
    secili = app.durum.setdefault("gg_sekme", "gider")

    def secenek(ad, anahtar):
        aktif = secili == anahtar

        def tikla(e):
            app.durum["gg_sekme"] = anahtar
            app.ciz()

        return ft.Container(
            expand=1,
            on_click=tikla,
            bgcolor=dolgu if aktif else None,
            border_radius=24,
            padding=12,
            alignment=ft.Alignment(0, 0),
            content=ft.Text(
                ad,
                size=18,
                weight=ft.FontWeight.BOLD if aktif else ft.FontWeight.W_500,
                color="#FFFFFF" if aktif else t["yazi_soluk"],
            ),
        )

    return ft.Container(
        bgcolor=t["basari_kart"],
        border_radius=28,
        padding=4,
        content=ft.Row(
            spacing=0,
            controls=[secenek("Gelirler", "gelir"), secenek("Giderler", "gider")],
        ),
    )


# ====================== GELİRLER ======================
def gelirler_listesi(t, app):
    page = app.page
    yil = secili_yil(app)
    acik = app.durum.setdefault(
        "acik_daireler", {DAVET_KODLARI[0]["daire"]} if DAVET_KODLARI else set()
    )
    cizgi = "#44" + t["yazi_soluk"][1:]

    def daire_satiri(d):
        daire = d["daire"]
        ac = daire in acik

        isim = ft.Text(
            daire_adi(d),
            size=18,
            weight=ft.FontWeight.BOLD if ac else ft.FontWeight.W_500,
            color=t["yazi"],
            expand=True,
        )
        ok = ft.Container(
            content=ft.Icon(
                ft.Icons.KEYBOARD_ARROW_UP if ac else ft.Icons.KEYBOARD_ARROW_DOWN,
                color=t["vurgu"],
            )
        )

        def hucre_yap(ay):
            hucre = ft.Container(expand=1, padding=6, border_radius=12)

            def icerik():
                odendi = odendi_mi(daire, ay, yil)
                return ft.Column(
                    spacing=4,
                    tight=True,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Text(AYLAR_UZUN[ay - 1], size=13, color=t["yazi"]),
                        ft.Text(f"1 {AYLAR[ay - 1]}", size=11, color=t["yazi_soluk"]),
                        ft.Icon(
                            ft.Icons.CHECK_CIRCLE
                            if odendi
                            else ft.Icons.REMOVE_CIRCLE_OUTLINE,
                            color=YESIL if odendi else t["yazi_soluk"],
                            size=28,
                        ),
                    ],
                )

            def tikla(e):
                odeme_degistir(d, ay, yil)  # ödendi <-> ödenmedi, kasaya da işlenir
                hucre.content = icerik()
                page.update()

            hucre.content = icerik()
            hucre.on_click = tikla
            return hucre

        hucreler = [hucre_yap(ay) for ay in range(1, 13)]
        satirlar = [ft.Row(spacing=0, controls=hucreler[i : i + 4]) for i in (0, 4, 8)]
        grid = ft.Container(
            visible=ac,
            content=ft.Column(
                spacing=6,
                controls=[ft.Divider(color=cizgi, height=1)] + satirlar,
            ),
        )

        def ac_kapa(e):
            grid.visible = not grid.visible
            if grid.visible:
                acik.add(daire)
            else:
                acik.discard(daire)
            ok.content = ft.Icon(
                ft.Icons.KEYBOARD_ARROW_UP
                if grid.visible
                else ft.Icons.KEYBOARD_ARROW_DOWN,
                color=t["vurgu"],
            )
            isim.weight = ft.FontWeight.BOLD if grid.visible else ft.FontWeight.W_500
            page.update()

        baslik = ft.Container(
            on_click=ac_kapa,
            padding=ft.Padding(0, 4, 0, 4),
            content=ft.Row(
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[isim, ok],
            ),
        )
        return ft.Container(
            bgcolor=t["bg"],
            border_radius=18,
            padding=12,
            content=ft.Column(
                spacing=8,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                controls=[baslik, grid],
            ),
        )

    return kart(
        t,
        ft.Column(
            spacing=10,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Text(
                            "Gelirler Listesi",
                            size=22,
                            weight=ft.FontWeight.BOLD,
                            color=t["yazi"],
                        ),
                        yil_secici(t, app),
                    ],
                ),
                ft.Text(
                    f"{yil} yılı. Bir aya dokunarak ödendi / ödenmedi yap. Ödenen "
                    f"her ay kasaya {AIDAT_TUTARI} TL gelir olarak işlenir.",
                    size=12,
                    color=t["yazi_soluk"],
                ),
            ]
            + [daire_satiri(d) for d in DAVET_KODLARI + [KENDI_DAIRE]],
        ),
    )


# ---------- birikmiş parayı kasaya ekle ----------
def birikim_karti(t, app, dolgu):
    """Gelirler sekmesinin altı: önceden biriken parayı kasaya ekler."""
    page = app.page
    tutar = metin_kutusu(
        t, "", "Tutar (örn: 15.000)", keyboard_type=ft.KeyboardType.NUMBER
    )
    aciklama = metin_kutusu(t, "", "Açıklama (boşsa: Devreden Birikmiş Para)")
    sonuc = ft.Text("", size=13, visible=False)
    geri_al = ft.Container(
        visible=False,
        padding=4,
        content=ft.Text(
            "Son eklemeyi geri al",
            size=13,
            weight=ft.FontWeight.W_500,
            color=KIRMIZI,
        ),
    )
    son = {"hareket": None}

    def ekle(e):
        s = tutar_oku(tutar.value)
        if s is None:
            sonuc.value = "Geçerli bir tutar yaz (örn: 15000)."
            sonuc.color = KIRMIZI
            geri_al.visible = False
        else:
            ad = (aciklama.value or "").strip() or "Devreden Birikmiş Para"
            son["hareket"] = hareket_ekle(ad, s)
            tutar.value = ""
            aciklama.value = ""
            sonuc.value = (
                f"{tl(s)} TL kasaya eklendi ✓  Eldeki toplam: {tl(KASA['bakiye'])} TL"
            )
            sonuc.color = YESIL
            geri_al.visible = True
        sonuc.visible = True
        page.update()

    def geri(e):
        if son["hareket"] is not None:
            hareket_geri_al(son["hareket"])
            son["hareket"] = None
            sonuc.value = f"Geri alındı. Eldeki toplam: {tl(KASA['bakiye'])} TL"
            sonuc.color = t["yazi_soluk"]
            sonuc.visible = True
        geri_al.visible = False
        page.update()

    tutar.on_submit = ekle
    geri_al.on_click = geri
    ekle_buton = ft.Container(
        on_click=ekle,
        bgcolor=dolgu,
        border_radius=14,
        padding=12,
        alignment=ft.Alignment(0, 0),
        content=ft.Text(
            "Kasaya Ekle", size=15, weight=ft.FontWeight.BOLD, color="#FFFFFF"
        ),
    )
    return kart(
        t,
        ft.Column(
            spacing=10,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[
                ft.Text(
                    "Birikmiş Para Ekle",
                    size=22,
                    weight=ft.FontWeight.BOLD,
                    color=t["yazi"],
                ),
                ft.Text(
                    "Daha önce biriken parayı buradan kasaya ekle. Eldeki Toplam "
                    "Para'ya eklenir ve Kasa Hareketleri'nde görünür.",
                    size=12,
                    color=t["yazi_soluk"],
                ),
                tutar,
                aciklama,
                ekle_buton,
                sonuc,
                geri_al,
            ],
        ),
    )


# ====================== GİDERLER ======================
def kalem_karti(t, app, dolgu, kalem):
    page = app.page

    baslik = ft.Text(
        kalem["ad"], size=20, weight=ft.FontWeight.BOLD, color=t["yazi"], expand=True
    )
    tutar = metin_kutusu(
        t,
        f"{tl(kalem['tutar'])} TL" if kalem["tutar"] else "",
        "Tutar",
        keyboard_type=ft.KeyboardType.NUMBER,
        expand=True,
    )
    durum_yazi = ft.Text("", size=12, visible=False)

    # ---------- kanıt (fotoğraf / PDF) ----------
    bekleyen = []  # seçilmiş ama henüz kaydedilmemiş kanıtlar
    kanit_listesi = ft.Column(spacing=6)

    def liste_yenile():
        satirlar = []
        for i, k in enumerate(bekleyen):

            def sil_k(e, i=i):
                bekleyen.pop(i)
                liste_yenile()
                page.update()

            satirlar.append(
                ft.Row(
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Icon(
                            ft.Icons.IMAGE
                            if k["tur"] == "foto"
                            else ft.Icons.PICTURE_AS_PDF,
                            color=t["vurgu"],
                            size=20,
                        ),
                        ft.Column(
                            spacing=0,
                            expand=True,
                            controls=[
                                ft.Text(k["ad"], size=13, color=t["yazi"]),
                                ft.Text(k["not"], size=11, color=t["yazi_soluk"]),
                            ],
                        ),
                        ft.IconButton(
                            icon=ft.Icons.CLOSE,
                            icon_color=t["yazi_soluk"],
                            icon_size=18,
                            on_click=sil_k,
                        ),
                    ],
                )
            )
        kanit_listesi.controls = satirlar

    async def kanit_sec(e):
        try:
            dosyalar = await dosya_sec()
        except Exception as hata:
            durum_yazi.value = f"Dosya seçilemedi: {hata}"
            durum_yazi.color = KIRMIZI
            durum_yazi.visible = True
            page.update()
            return
        hatalar = []
        for dosya_adi, veri in dosyalar:
            k = kanit_hazirla(dosya_adi, veri)
            if k.get("hata"):
                hatalar.append(f"{dosya_adi}: {k['hata']}")
            else:
                bekleyen.append(k)
        liste_yenile()
        if hatalar:
            durum_yazi.value = "  ".join(hatalar)
            durum_yazi.color = KIRMIZI
            durum_yazi.visible = True
        page.update()

    kanit_butonu = ft.Container(
        on_click=kanit_sec,
        bgcolor=t["bg"],
        border_radius=14,
        padding=10,
        alignment=ft.Alignment(0, 0),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=6,
            controls=[
                ft.Icon(ft.Icons.ATTACH_FILE, color=t["vurgu"], size=18),
                ft.Text(
                    "Kanıt Ekle (foto / PDF)",
                    size=14,
                    weight=ft.FontWeight.W_500,
                    color=t["vurgu"],
                ),
            ],
        ),
    )

    # ---------- tutarı kasaya işle (Ekle / Düzenle) ----------
    def kaydet(e):
        s = tutar_oku(tutar.value)
        if s is None:
            durum_yazi.value = "Geçerli bir tutar yaz (örn: 450)."
            durum_yazi.color = KIRMIZI
        else:
            kanit_sayisi = len(bekleyen)
            duzeltme = gider_kaydet(kalem, s, list(bekleyen))
            bekleyen.clear()
            liste_yenile()
            tutar.value = f"{tl(s)} TL"
            durum_yazi.value = (
                "Bu ayki kayıt düzeltildi ✓"
                if duzeltme
                else "Kasaya gider olarak işlendi ✓"
            )
            if kanit_sayisi:
                durum_yazi.value += f" ({kanit_sayisi} kanıt eklendi)"
            durum_yazi.color = YESIL
        durum_yazi.visible = True
        page.update()

    tutar.on_submit = kaydet
    ekle = ft.Container(
        on_click=kaydet,
        bgcolor=dolgu,
        border_radius=14,
        padding=12,
        alignment=ft.Alignment(0, 0),
        content=ft.Text(
            "Ekle / Düzenle", size=15, weight=ft.FontWeight.BOLD, color="#FFFFFF"
        ),
    )

    satir = []
    simge_adi = simge(kalem.get("ikon"))
    if simge_adi is not None:
        satir.append(
            ft.Container(
                width=48,
                height=48,
                border_radius=12,
                bgcolor=t["basari_kart"],
                alignment=ft.Alignment(0, 0),
                content=ft.Icon(simge_adi, color=t["vurgu"], size=26),
            )
        )
    satir += [tutar, ekle]

    # ---------- kalemi düzenle (ad değiştir / sil) ----------
    ad_kutu = metin_kutusu(t, kalem["ad"], "Kalem adı")
    duzenle_hata = ft.Text("", size=12, color=KIRMIZI, visible=False)
    kaydet_ad = kucuk_buton("Kaydet", dolgu, "#FFFFFF")
    sil_ac = kucuk_buton("Sil", KIRMIZI, "#FFFFFF")
    kapat = kucuk_buton("Vazgeç", t["bg"], t["yazi"])

    onay_yazi = ft.Text("", size=13, color=t["yazi"])
    evet = kucuk_buton("Evet, Sil", KIRMIZI, "#FFFFFF")
    vazgec = kucuk_buton("Vazgeç", t["bg"], t["yazi"])
    onay = ft.Container(
        visible=False,
        bgcolor="#22EF4444",
        border_radius=14,
        padding=12,
        content=ft.Column(
            spacing=10,
            controls=[onay_yazi, ft.Row(spacing=8, controls=[evet, vazgec])],
        ),
    )
    panel = ft.Container(
        visible=False,
        content=ft.Column(
            spacing=8,
            controls=[
                ad_kutu,
                duzenle_hata,
                ft.Row(spacing=8, controls=[kaydet_ad, sil_ac, kapat]),
                onay,
            ],
        ),
    )

    def panel_ac_kapa(e):
        panel.visible = not panel.visible
        ad_kutu.value = kalem["ad"]
        duzenle_hata.visible = False
        onay.visible = False
        page.update()

    def adi_kaydet(e):
        yeni = (ad_kutu.value or "").strip()
        if not yeni:
            duzenle_hata.value = "Kalem adı boş olamaz."
            duzenle_hata.visible = True
        else:
            kalem["ad"] = yeni
            baslik.value = yeni
            panel.visible = False
        page.update()

    def sil_sor(e):
        onay_yazi.value = (
            f"Emin misin? “{kalem['ad']}” gider kalemi silinecek. "
            "Kasadaki geçmiş hareketler silinmez."
        )
        onay.visible = True
        page.update()

    def sil_vazgec(e):
        onay.visible = False
        page.update()

    def sil(e):
        gider_kalemi_sil(kalem)
        app.ciz()

    ad_kutu.on_submit = adi_kaydet
    kaydet_ad.on_click = adi_kaydet
    sil_ac.on_click = sil_sor
    kapat.on_click = panel_ac_kapa
    vazgec.on_click = sil_vazgec
    evet.on_click = sil

    duzenle_butonu = ft.IconButton(
        icon=simge("EDIT_OUTLINED", ft.Icons.EDIT),
        icon_color=t["vurgu"],
        on_click=panel_ac_kapa,
    )

    return kart(
        t,
        ft.Column(
            spacing=10,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[
                ft.Row(
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[baslik, duzenle_butonu],
                ),
                ft.Row(
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=satir,
                ),
                kanit_butonu,
                kanit_listesi,
                durum_yazi,
                panel,
            ],
        ),
    )


def yeni_kalem_paneli(t, app, dolgu):
    """Sağ alttaki + butonuyla açılan form. (panel, açma_fonksiyonu) döndürür."""
    page = app.page
    ad = metin_kutusu(t, "", "Örn: Bahçe Bakımı")
    hata = ft.Text("", size=12, color=KIRMIZI, visible=False)
    ekle = kucuk_buton("Ekle", dolgu, "#FFFFFF")
    vazgec = kucuk_buton("Vazgeç", t["bg"], t["yazi"])

    panel = ft.Container(
        visible=False,
        bgcolor=t["kart"],
        border_radius=22,
        padding=16,
        shadow=GOLGE,
        content=ft.Column(
            spacing=10,
            controls=[
                ft.Text(
                    "Yeni Gider Kalemi",
                    size=18,
                    weight=ft.FontWeight.BOLD,
                    color=t["yazi"],
                ),
                ad,
                hata,
                ft.Row(spacing=8, controls=[ekle, vazgec]),
            ],
        ),
    )

    def ekle_tikla(e):
        yeni = (ad.value or "").strip()
        if not yeni:
            hata.value = "Kalem adı boş olamaz."
            hata.visible = True
            page.update()
            return
        gider_kalemi_ekle(yeni)
        app.ciz()  # yeni kart listede görünsün

    def vazgec_tikla(e):
        panel.visible = False
        page.update()

    def ac(e):
        ad.value = ""
        hata.visible = False
        panel.visible = True
        page.update()

    ad.on_submit = ekle_tikla
    ekle.on_click = ekle_tikla
    vazgec.on_click = vazgec_tikla
    return panel, ac


# ====================== ANA FONKSİYON ======================
def admin_paneli(t, app):
    dolgu = dolgu_rengi(t, app)
    sekme = app.durum.setdefault("gg_sekme", "gider")

    kontroller = [gecis(t, app, dolgu)]
    fab = None

    if sekme == "gelir":
        kontroller.append(gelirler_listesi(t, app))
        kontroller.append(birikim_karti(t, app, dolgu))
    else:
        panel, panel_ac = yeni_kalem_paneli(t, app, dolgu)
        kontroller.append(panel)
        if not GIDER_KALEMLERI:
            kontroller.append(
                ft.Text(
                    "Henüz gider kalemi yok. Sağ alttaki + ile ekleyebilirsin.",
                    color=t["yazi_soluk"],
                )
            )
        for k in GIDER_KALEMLERI:
            kontroller.append(kalem_karti(t, app, dolgu, k))
        # + butonu en sonda (Stack'te en üstte) olmalı ki kaydırılan listenin altında kalmasın
        fab = ft.Container(
            right=4,
            bottom=4,
            width=56,
            height=56,
            shape=ft.BoxShape.CIRCLE,
            bgcolor=dolgu,
            shadow=MOR_GOLGE,
            alignment=ft.Alignment(0, 0),
            on_click=panel_ac,
            content=ft.Icon(ft.Icons.ADD, color="#FFFFFF", size=28),
        )

    kontroller.append(ft.Container(height=80))  # + butonu son kartı kapatmasın

    liste = ft.Column(
        left=0,
        top=0,
        right=0,
        bottom=0,
        scroll=ft.ScrollMode.AUTO,
        spacing=16,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        controls=kontroller,
    )
    return ft.Stack(expand=True, controls=[liste] + ([fab] if fab else []))