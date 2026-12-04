# Bildirim penceresi: ortada beyaz kart, arkası bulanık, zil yerinde beyaz daire.
# İçinde: bildirimleri aç/kapat anahtarı, kişinin bildirimleri, "Tümünü temizle".
import asyncio

import flet as ft
from logo import logo
from tema import MOR_GOLGE
from veri import (
    bildirimler,
    bildirimleri_temizle,
    hepsini_okundu,
    kullanici_anahtari,
    tercih,
    tercih_ayarla,
)

YESIL = "#22C55E"
TURUNCU = "#F59E0B"
KARARTMA = "#55000000"  # pencere açıkken arkadaki hafif karartma
KARARTMA_YOK = "#00000000"  # animasyonda karartmanın başlangıç / bitiş hâli


def bildirim_katmanlari(t, app):
    page, durum = app.page, app.durum
    kul = durum["kullanici"]
    daire = kullanici_anahtari(kul)
    yukseklik = (page.height or 760) * 0.6
    genislik = min(page.width or 430, 430) * 0.86
    beyaz = t["kart"] if durum["koyu"] else "#FFFFFF"

    acik = True if daire is None else tercih(daire)["bildirim_acik"]
    liste = bildirimler(kul) if acik else []
    yeniler = {b["id"] for b in liste if not b["okundu"]}
    hepsini_okundu(kul)  # pencere açıldı: hepsi okundu sayılır (kırmızı nokta kalkar)

    # ---------- bildirimleri aç / kapat ----------
    def anahtar_degisti(e):
        tercih_ayarla(daire, bildirim_acik=bool(anahtar.value))
        app.ciz()

    anahtar = ft.Switch(
        value=acik,
        on_change=anahtar_degisti,
        disabled=daire is None,
        active_color="#FFFFFF",  # açıkken yuvarlak
        active_track_color=t["vurgu"],  # açıkken arkadaki şerit (temanın moru)
        inactive_thumb_color=t["yazi_soluk"],  # kapalıyken yuvarlak
        inactive_track_color=t["anahtar_kapali"],  # kapalıyken arkadaki şerit
        track_outline_color=ft.Colors.TRANSPARENT,  # etraftaki çizgi görünmesin
    )

    def temizle(e):
        bildirimleri_temizle(kul)
        app.ciz()

    # ---------- bildirim satırları ----------
    def satir(b):
        return ft.Container(
            bgcolor=t["bg"],
            border_radius=16,
            padding=12,
            content=ft.Row(
                spacing=10,
                vertical_alignment=ft.CrossAxisAlignment.START,
                controls=[
                    logo(38),  # her bildirimde Dairem logosu
                    ft.Column(
                        spacing=2,
                        expand=True,
                        controls=[
                            ft.Text(b["mesaj"], size=14, color=t["yazi"]),
                            ft.Text(b["tarih"], size=12, color=t["yazi_soluk"]),
                        ],
                    ),
                    ft.Container(
                        width=10,
                        height=10,
                        shape=ft.BoxShape.CIRCLE,
                        bgcolor="#EF4444",
                        visible=b["id"] in yeniler,
                    ),
                ],
            ),
        )

    def bos_mesaj(ikon, yazi):
        return ft.Container(
            expand=True,
            alignment=ft.Alignment(0, 0),
            content=ft.Column(
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Icon(ikon, size=48, color=t["yazi_soluk"]),
                    ft.Text(
                        yazi,
                        color=t["yazi_soluk"],
                        text_align=ft.TextAlign.CENTER,
                    ),
                ],
            ),
        )

    if not acik:
        icerik = [bos_mesaj(ft.Icons.NOTIFICATIONS_OFF, "Bildirimler kapalı.\nAçınca yeni bildirimler burada görünür.")]
    elif not liste:
        icerik = [bos_mesaj(ft.Icons.NOTIFICATIONS_NONE, "Yeni bildirim yok.")]
    else:
        icerik = [ft.Column(spacing=8, controls=[satir(b) for b in liste])]

    temizle_butonu = ft.Container(
        visible=bool(liste) and acik,
        on_click=temizle,
        alignment=ft.Alignment(0, 0),
        padding=6,
        content=ft.Text(
            "Tümünü temizle",
            size=13,
            weight=ft.FontWeight.W_500,
            color=t["vurgu"],
        ),
    )

    pencere = ft.Container(
        width=genislik,
        height=yukseklik,
        bgcolor=beyaz,
        border_radius=30,
        padding=20,
        shadow=MOR_GOLGE,
        on_click=lambda e: None,
        content=ft.Column(
            spacing=12,
            controls=[
                ft.Row(
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Text(
                            "Bildirimler",
                            size=22,
                            weight=ft.FontWeight.BOLD,
                            color=t["yazi"],
                            expand=True,
                        ),
                        ft.Text(
                            "Açık" if acik else "Kapalı",
                            size=13,
                            color=t["yazi_soluk"],
                        ),
                        anahtar,
                    ],
                ),
                ft.Divider(color=t["yazi_soluk"], height=1),
                ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, controls=icerik),
                temizle_butonu,
            ],
        ),
    )

    arka_plan = ft.Container(
        left=0,
        top=0,
        right=0,
        bottom=0,
        blur=ft.Blur(12, 12),
        bgcolor=KARARTMA,
        alignment=ft.Alignment(0, 0),
        on_click=app.bildirim_ac_kapa,
        content=pencere,
    )

    zil_dairesi = ft.Container(
        right=28,
        top=28,
        width=48,
        height=48,
        shape=ft.BoxShape.CIRCLE,
        bgcolor=beyaz,
        shadow=MOR_GOLGE,
        alignment=ft.Alignment(0, 0),
        on_click=app.bildirim_ac_kapa,
        content=ft.Icon(ft.Icons.NOTIFICATIONS, color=t["vurgu"], size=24),
    )

    # ---------- açılış / kapanış animasyonu ----------
    # Animasyon ayarları her çizimde hazır dursun ki kapanışta da kullanılabilsin.
    pencere.animate_opacity = ft.Animation(250, ft.AnimationCurve.EASE_OUT)
    pencere.animate_scale = ft.Animation(400, ft.AnimationCurve.EASE_OUT_BACK)
    pencere.animate_offset = ft.Animation(400, ft.AnimationCurve.EASE_OUT)
    zil_dairesi.animate_scale = ft.Animation(400, ft.AnimationCurve.EASE_OUT_BACK)
    arka_plan.animate = ft.Animation(250, ft.AnimationCurve.EASE_OUT)
    # Kapanırken bu nesneleri küçültüp soldurmak için main.py buradan alır.
    app.bildirim_nesneleri = (pencere, zil_dairesi, arka_plan)

    # Sadece pencere yeni açılırken oynar (anahtara basınca ekran yenilense de tekrar oynamaz).
    # Önce küçük ve saydam çizilir, kısa süre sonra asıl hâline getirilir; aradaki geçişi
    # Flet animasyonla gösterir. Başlatma işini main.py'deki ciz() çalıştırır.
    if durum.pop("bildirim_anim", False):
        pencere.opacity = 0
        pencere.scale = 0.85
        pencere.offset = ft.Offset(0, 0.06)
        zil_dairesi.scale = 0.6
        arka_plan.bgcolor = KARARTMA_YOK

        async def goster():
            await asyncio.sleep(0.05)
            pencere.opacity = 1
            pencere.scale = 1
            pencere.offset = ft.Offset(0, 0)
            zil_dairesi.scale = 1
            arka_plan.bgcolor = KARARTMA
            page.update()

        app.sonra.append(goster)

    return [arka_plan, zil_dairesi]


async def bildirim_kapanis_animasyonu(app):
    """Açılışın tersi: pencere küçülüp solar, arkadaki karartma kalkar. Bitince main.py
    ekranı bildirimsiz yeniden çizer."""
    nesneler = getattr(app, "bildirim_nesneleri", None)
    if not nesneler:
        return
    pencere, zil_dairesi, arka_plan = nesneler
    # Kapanış açılıştan hızlı olsun, "geri sıçrama" yapmasın
    pencere.animate_opacity = ft.Animation(200, ft.AnimationCurve.EASE_IN)
    pencere.animate_scale = ft.Animation(250, ft.AnimationCurve.EASE_IN)
    pencere.animate_offset = ft.Animation(250, ft.AnimationCurve.EASE_IN)
    zil_dairesi.animate_scale = ft.Animation(250, ft.AnimationCurve.EASE_IN)
    pencere.opacity = 0
    pencere.scale = 0.85
    pencere.offset = ft.Offset(0, 0.06)
    zil_dairesi.scale = 0.6
    arka_plan.bgcolor = KARARTMA_YOK
    app.page.update()
    await asyncio.sleep(0.28)