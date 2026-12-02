# Ana sayfa kartları (tarihler bugüne göre, ödemeler giriş yapan kullanıcıya göre)
from datetime import date
import flet as ft
from tema import GOLGE
from bilesenler import kart
from veri import (
    AIDAT_TUTARI,
    AYLAR_UZUN,
    KASA,
    KASA_HAREKETLERI,
    ODEME_GUNU,
    TAKIP_BASLANGIC_AY,
    TAKIP_BASLANGIC_YIL,
    odenen_aylar,
)


def tl(n):
    """15480 -> '15.480'"""
    return f"{n:,}".replace(",", ".")


def aidat_durumu(app):
    """Bugünün tarihine ve kullanıcının ödediği aylara göre ana sayfa bilgileri."""
    bugun = date.today()
    ay = bugun.month
    odenen = odenen_aylar(app.durum["kullanici"])
    # Takip başlangıcından bugüne kadar (yıllar dahil) ödenmemiş aylar
    eksik = []
    y, m = TAKIP_BASLANGIC_YIL, TAKIP_BASLANGIC_AY
    while (y, m) <= (bugun.year, ay):
        if (y, m) not in odenen:
            eksik.append((y, m))
        m += 1
        if m > 12:
            y, m = y + 1, 1
    if ay == 12:
        sonraki = date(bugun.year + 1, 1, ODEME_GUNU)
    else:
        sonraki = date(bugun.year, ay + 1, ODEME_GUNU)
    return {
        "ay_adi": f"{AYLAR_UZUN[ay - 1]} {bugun.year}",
        "odendi": (bugun.year, ay) in odenen,
        "eksik": len(eksik),
        "son_odenenler": sorted(odenen, reverse=True)[:3],
        "sonraki": f"{sonraki.day} {AYLAR_UZUN[sonraki.month - 1]} {sonraki.year}",
        "kalan_gun": (sonraki - bugun).days,
    }


def durum_karti(t, b):
    odendi = b["odendi"]
    sol = ft.Container(
        expand=1,
        height=170,
        bgcolor=t["basari_kart"],
        border_radius=20,
        padding=12,
        shadow=GOLGE,
        content=ft.Column(
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Icon(
                    ft.Icons.CHECK_CIRCLE if odendi else ft.Icons.ERROR,
                    color=t["vurgu"] if odendi else "#EF4444",
                    size=44,
                ),
                ft.Text(
                    "Aidatınız Ödendi!" if odendi else "Aidat Ödenmedi",
                    size=16,
                    weight=ft.FontWeight.BOLD,
                    color=t["yazi"],
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Text(b["ay_adi"], size=13, color=t["yazi_soluk"]),
            ],
        ),
    )
    sag = ft.Container(
        expand=1,
        height=170,
        padding=12,
        content=ft.Column(
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Text(
                    "Ödenmemiş\nAidat Sayısı",
                    size=14,
                    color=t["yazi"],
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Text(
                    str(b["eksik"]),
                    size=40,
                    weight=ft.FontWeight.BOLD,
                    color=t["vurgu"],
                ),
                ft.Text(
                    f"{tl(b['eksik'] * AIDAT_TUTARI)} TL",
                    size=14,
                    color="#EF4444",
                ),
            ],
        ),
    )
    return ft.Container(
        bgcolor=t["kart"],
        border_radius=24,
        padding=12,
        shadow=GOLGE,
        content=ft.Row(spacing=12, controls=[sol, sag]),
    )


def git_oku(t, tikla):
    """Kartın sağ üstündeki ok: basınca ilgili sekmeye götürür."""
    return ft.Container(
        width=34,
        height=34,
        shape=ft.BoxShape.CIRCLE,
        bgcolor=t["basari_kart"],
        alignment=ft.Alignment(0, 0),
        on_click=tikla,
        content=ft.Icon(ft.Icons.ARROW_FORWARD, color=t["vurgu"], size=18),
    )


def son_odenenler(t, app, b):
    satirlar = [
        ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Text(
                    "Son Ödenenler",
                    size=20,
                    weight=ft.FontWeight.BOLD,
                    color=t["yazi"],
                ),
                git_oku(t, app.sekme_sec(1)),  # 1 = Ödeme Yap sekmesi
            ],
        )
    ]
    if not b["son_odenenler"]:
        satirlar.append(
            ft.Text("Henüz ödenmiş aidat yok.", size=15, color=t["yazi_soluk"])
        )
    for yil, ay in b["son_odenenler"]:
        satirlar.append(
            ft.Row(
                controls=[
                    ft.Text(
                        f"{AYLAR_UZUN[ay - 1]} {yil} - {AIDAT_TUTARI} TL",
                        size=15,
                        color=t["yazi"],
                    ),
                    ft.Text(
                        "(ÖDENDİ)",
                        size=15,
                        color=t["vurgu"],
                        weight=ft.FontWeight.W_500,
                    ),
                ]
            )
        )
    return kart(t, ft.Column(controls=satirlar, spacing=8))


def kasa_karti(t, app):
    # Son 3 gider: kasa hareketlerinden eksi olanlar (en yeni en üstte)
    giderler = [h for h in KASA_HAREKETLERI if h[1] < 0][:3]
    harcamalar = [
        ft.Text("Son Harcamalar", size=18, weight=ft.FontWeight.BOLD, color=t["yazi"])
    ]
    for ad, tutar, tarih in giderler:
        harcamalar.append(
            ft.Text(
                f"{ad} - {tl(abs(tutar))} TL ({tarih})",
                size=14,
                color=t["yazi"],
            )
        )
    return kart(
        t,
        ft.Column(
            spacing=8,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Text(
                            "Apartman Kasası",
                            size=20,
                            weight=ft.FontWeight.BOLD,
                            color=t["yazi"],
                        ),
                        git_oku(t, app.sekme_sec(2)),  # 2 = Giderler sekmesi
                    ],
                ),
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text(
                            f"Toplam Bakiye: {tl(KASA['bakiye'])} TL",
                            size=16,
                            weight=ft.FontWeight.BOLD,
                            color=t["yazi"],
                        ),
                        ft.Icon(ft.Icons.TRENDING_UP, color=t["vurgu"]),
                    ],
                ),
                ft.Divider(color=t["yazi_soluk"], height=1),
            ]
            + harcamalar,
        ),
    )


def hatirlatici(t, b):
    if b["odendi"]:
        ikon, ikon_renk = ft.Icons.EVENT_AVAILABLE, "#FFFFFF"
        mesaj = (
            f"{b['ay_adi']} aidatını ödediniz. Bir sonraki ödeme "
            f"({b['sonraki']}) için kalan: {b['kalan_gun']} gün."
        )
    else:
        ikon, ikon_renk = ft.Icons.WARNING_AMBER, "#FBBF24"
        mesaj = (
            f"{b['ay_adi']} aidatı henüz ödenmedi. "
            f"Aidat her ayın {ODEME_GUNU}'inde ödenir."
        )
        if b["eksik"] > 1:
            mesaj += f" Toplam {b['eksik']} aylık aidat ödenmemiş."
    return ft.Container(
        border_radius=22,
        padding=16,
        shadow=GOLGE,
        gradient=ft.LinearGradient(
            begin=ft.Alignment(-1, -1),
            end=ft.Alignment(1, 1),
            colors=["#6D28D9", "#8B5CF6"],
        ),
        content=ft.Column(
            spacing=4,
            controls=[
                ft.Row(
                    controls=[
                        ft.Icon(ikon, color=ikon_renk),
                        ft.Text(
                            "Ödeme Hatırlatıcı",
                            size=18,
                            weight=ft.FontWeight.BOLD,
                            color="#FFFFFF",
                        ),
                    ]
                ),
                ft.Text(mesaj, size=14, color="#FFFFFF"),
            ],
        ),
    )


def ana_sayfa(t, app):
    b = aidat_durumu(app)
    return ft.Column(
        expand=True,
        scroll=ft.ScrollMode.AUTO,
        spacing=16,
        controls=[
            durum_karti(t, b),
            son_odenenler(t, app, b),
            kasa_karti(t, app),
            hatirlatici(t, b),
        ],
    )