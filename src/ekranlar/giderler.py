# Giderler sekmesi (herkes görür): eldeki toplam para + kasa hareketleri
# Gider satırındaki oka basınca kanıtlar (fotoğraf / PDF) aşağı doğru açılır.
import flet as ft
from bilesenler import kart
from veri import KASA, KASA_HAREKETLERI, kanit_al, kanit_ekle, kanit_diske_yaz
from kanit import dosya_sec, kanit_hazirla, kanit_goster


def tl(n):
    """15480 -> '15.480'"""
    return f"{n:,}".replace(",", ".")


def bakiye_karti(t):
    return kart(
        t,
        ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Column(
                    spacing=2,
                    controls=[
                        ft.Text("Eldeki Toplam Para", size=18, color=t["yazi"]),
                        ft.Text(
                            f"{tl(KASA['bakiye'])} TL",
                            size=36,
                            weight=ft.FontWeight.BOLD,
                            color=t["vurgu"],
                        ),
                        ft.Text("Güncel Kasa Durumu", size=15, color=t["yazi"]),
                        ft.Text("Aktif Bakiye", size=14, color=t["yazi_soluk"]),
                    ],
                ),
                ft.Icon(
                    ft.Icons.ACCOUNT_BALANCE_WALLET_OUTLINED,
                    size=56,
                    color=t["vurgu"],
                ),
            ],
        ),
    )


def hareket_satiri(t, app, h, gider_renk, gelir_renk):
    """Bir kasa hareketi. Gider ise sağında ok vardır, basınca kanıtlar açılır."""
    ad, tutar, tarih = h
    gelir = tutar > 0
    page = app.page
    admin = bool(app.durum["kullanici"].get("admin"))

    tutar_yazi = ft.Text(
        f"{'+' if gelir else '-'}{tl(abs(tutar))} TL",
        size=20,
        weight=ft.FontWeight.W_600,
        color=gelir_renk if gelir else gider_renk,
    )
    sol = ft.Column(
        spacing=0,
        expand=True,
        controls=[
            ft.Text(ad, size=18, color=t["yazi"]),
            ft.Text(tarih, size=15, color=t["yazi_soluk"]),
        ],
    )
    if gelir:
        return ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[sol, tutar_yazi],
        )

    # ---------- gider: açılır kanıt bölümü ----------
    acik_kume = app.durum.setdefault("acik_hareketler", set())
    hid = id(h)
    acik = hid in acik_kume

    def ok_ikonu(a):
        return ft.Icon(
            ft.Icons.KEYBOARD_ARROW_UP if a else ft.Icons.KEYBOARD_ARROW_DOWN,
            color=t["vurgu"],
        )

    ok = ft.Container(content=ok_ikonu(acik))
    icerik = ft.Column(spacing=10, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
    govde = ft.Container(
        visible=acik, padding=ft.Padding(0, 6, 0, 0), content=icerik
    )
    mesaj = ft.Text("", size=12, visible=False)

    def mesaj_goster(metin, renk):
        mesaj.value = metin
        mesaj.color = renk
        mesaj.visible = bool(metin)

    async def kanit_ekle_tikla(e):
        try:
            dosyalar = await dosya_sec()
        except Exception as hata:
            doldur()
            mesaj_goster(f"Dosya seçilemedi: {hata}", "#EF4444")
            page.update()
            return
        hatalar = []
        for dosya_adi, veri in dosyalar:
            k = kanit_hazirla(dosya_adi, veri)
            if k.get("hata"):
                hatalar.append(f"{dosya_adi}: {k['hata']}")
            else:
                kanit_ekle(h, kanit_diske_yaz(k))
        doldur()
        if hatalar:
            mesaj_goster("  ".join(hatalar), "#EF4444")
        page.update()

    def doldur():
        kanitlar = kanit_al(h)
        parcalar = []
        if not kanitlar:
            parcalar.append(
                ft.Text(
                    "Bu gider için kanıt eklenmemiş.",
                    size=14,
                    color=t["yazi_soluk"],
                )
            )
        for k in kanitlar:
            parcalar.append(kanit_goster(t, k))
        if admin:
            parcalar.append(
                ft.Container(
                    on_click=kanit_ekle_tikla,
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
            )
        parcalar.append(mesaj)
        icerik.controls = parcalar

    def tikla(e):
        govde.visible = not govde.visible
        ok.content = ok_ikonu(govde.visible)
        if govde.visible:
            acik_kume.add(hid)
            mesaj_goster("", None)
            doldur()
        else:
            acik_kume.discard(hid)
        page.update()

    if acik:
        doldur()

    ust = ft.Container(
        on_click=tikla,
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[sol, ft.Row(spacing=2, controls=[tutar_yazi, ok])],
        ),
    )
    return ft.Column(spacing=0, controls=[ust, govde])


def hareketler_karti(t, app):
    koyu = app.durum["koyu"]
    # Koyu temada daha açık tonlar, açık temada daha koyu tonlar (okunaklı kalsın)
    gider_renk = "#F87171" if koyu else "#B91C1C"
    gelir_renk = "#4ADE80" if koyu else "#15803D"
    # Ayırıcı çizgi: temanın soluk yazı renginin saydam hali
    cizgi = "#44" + t["yazi_soluk"][1:]

    satirlar = [
        ft.Text("Kasa Hareketleri", size=22, weight=ft.FontWeight.BOLD, color=t["yazi"])
    ]

    if not KASA_HAREKETLERI:
        satirlar.append(ft.Text("Henüz hareket yok.", color=t["yazi_soluk"]))

    for i, h in enumerate(KASA_HAREKETLERI):
        if i > 0:
            satirlar.append(ft.Divider(color=cizgi, height=1))
        satirlar.append(hareket_satiri(t, app, h, gider_renk, gelir_renk))
    return kart(t, ft.Column(spacing=10, controls=satirlar))


def giderler(t, app):
    return ft.Column(
        expand=True,
        scroll=ft.ScrollMode.AUTO,
        spacing=16,
        controls=[bakiye_karti(t), hareketler_karti(t, app)],
    )