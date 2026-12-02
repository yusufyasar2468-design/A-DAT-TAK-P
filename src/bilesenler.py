# Ortak parçalar: alanlar, butonlar, kart, üst bar, alt bar
import flet as ft
from tema import GOLGE, MOR_GOLGE
from veri import BILDIRIMLER, TAKIP_BASLANGIC_YIL, bu_yil


def alan(t, label, hint, ikon, **kw):
    return ft.TextField(
        label=label,
        hint_text=hint,
        prefix_icon=ikon,
        border_radius=16,
        border_width=1.5,
        border_color="#7C5CD6",
        focused_border_color=t["vurgu"],
        color=t["yazi"],
        bgcolor=t["bg"],
        filled=True,
        label_style=ft.TextStyle(color=t["yazi"]),
        hint_style=ft.TextStyle(color=t["yazi_soluk"]),
        **kw,
    )


def mor_buton(t, yazi, tikla):
    return ft.Container(
        on_click=tikla,
        bgcolor=t["ust"],
        border_radius=30,
        padding=16,
        shadow=MOR_GOLGE,
        alignment=ft.Alignment(0, 0),
        content=ft.Text(yazi, size=16, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
    )


def ust_mor(t, icerik, yukseklik=260):
    return ft.Container(
        top=0,
        left=0,
        right=0,
        height=yukseklik,
        bgcolor=t["ust"],
        border_radius=ft.BorderRadius(
            top_left=0, top_right=0, bottom_left=40, bottom_right=40
        ),
        content=icerik,
    )


def sifre_gucu(s):
    puan = 0
    if len(s) >= 6:
        puan += 1
    if len(s) >= 8:
        puan += 1
    if any(c.isdigit() for c in s) and any(c.isalpha() for c in s):
        puan += 1
    if any(c.islower() for c in s) and any(c.isupper() for c in s):
        puan += 1
    if any(not c.isalnum() for c in s):
        puan += 1
    return puan


def kart(t, icerik, renk=None):
    return ft.Container(
        bgcolor=renk or t["kart"],
        border_radius=22,
        padding=16,
        shadow=GOLGE,
        content=icerik,
    )


def secili_yil(app):
    """Takvimlerde gösterilen yıl (seçilmediyse bu yıl)."""
    y = app.durum.get("yil")
    if y is None:
        y = bu_yil()
    return max(TAKIP_BASLANGIC_YIL, min(y, bu_yil() + 1))


def yil_secici(t, app):
    """‹ 2026 › : önceki / sonraki yıla geçer. İlk yıldan önceye ve gelecek yıldan
    sonrasına gidilemez (gelecek yıl: aidat peşin ödenebilsin diye)."""
    yil = secili_yil(app)

    def git(fark):
        def tikla(e):
            app.durum["yil"] = yil + fark
            app.ciz()

        return tikla

    def ok(ikon, fark, aktif):
        return ft.IconButton(
            icon=ikon,
            icon_color=t["vurgu"] if aktif else t["yazi_soluk"],
            icon_size=22,
            disabled=not aktif,
            on_click=git(fark),
        )

    return ft.Row(
        spacing=0,
        tight=True,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            ok(ft.Icons.CHEVRON_LEFT, -1, yil > TAKIP_BASLANGIC_YIL),
            ft.Text(str(yil), size=18, weight=ft.FontWeight.BOLD, color=t["yazi"]),
            ok(ft.Icons.CHEVRON_RIGHT, 1, yil < bu_yil() + 1),
        ],
    )


def yakinda(t, baslik):
    return ft.Column(
        expand=True,
        alignment=ft.MainAxisAlignment.CENTER,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            ft.Icon(ft.Icons.CONSTRUCTION, size=48, color=t["yazi_soluk"]),
            ft.Text(baslik, size=22, weight=ft.FontWeight.BOLD, color=t["yazi"]),
            ft.Text("Bu ekran yakında eklenecek.", color=t["yazi_soluk"]),
        ],
    )


# ---------- ÜST BAR ----------
def ust_bar(t, app):
    kul = app.durum["kullanici"]
    zil = ft.Stack(
        width=48,
        height=48,
        controls=[
            ft.Container(
                width=48,
                height=48,
                shape=ft.BoxShape.CIRCLE,
                alignment=ft.Alignment(0, 0),
                on_click=app.bildirim_ac_kapa,
                content=ft.Icon(ft.Icons.NOTIFICATIONS, color="#FFFFFF", size=24),
            ),
            ft.Container(
                width=10,
                height=10,
                bgcolor="#EF4444",
                shape=ft.BoxShape.CIRCLE,
                right=10,
                top=10,
                visible=len(BILDIRIMLER) > 0,
            ),
        ],
    )
    return ft.Container(
        bgcolor=t["ust"],
        padding=16,
        margin=12,
        border_radius=26,
        shadow=GOLGE,
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Row(
                    controls=[
                        ft.CircleAvatar(
                            content=ft.Icon(ft.Icons.PERSON, color="#FFFFFF"),
                            bgcolor="#7C3AED",
                            radius=24,
                        ),
                        ft.Column(
                            spacing=0,
                            controls=[
                                ft.Text(
                                    kul["ad"],
                                    size=18,
                                    weight=ft.FontWeight.BOLD,
                                    color="#FFFFFF",
                                ),
                                ft.Text(kul["daire"], size=13, color="#D4CCF5"),
                            ],
                        ),
                    ]
                ),
                ft.Row(
                    spacing=0,
                    controls=[
                        ft.IconButton(
                            icon=ft.Icons.LIGHT_MODE
                            if app.durum["koyu"]
                            else ft.Icons.DARK_MODE,
                            icon_color="#FFFFFF",
                            on_click=app.tema_degistir,
                        ),
                        zil,
                    ],
                ),
            ],
        ),
    )


# ---------- ALT MENÜ ----------
MENU = [
    ("Ana Sayfa", ft.Icons.HOME),
    ("Ödeme Yap", ft.Icons.ACCOUNT_BALANCE),
    ("Giderler", ft.Icons.BAR_CHART),
    ("Profil", ft.Icons.PERSON),
    ("Yönetici", ft.Icons.ADMIN_PANEL_SETTINGS),  # sadece admin görür
]
ADMIN_SEKME = 4  # MENU içindeki Yönetici sekmesinin sırası


def alt_bar(t, app):
    admin = bool(app.durum["kullanici"].get("admin"))
    gorunen = MENU if admin else MENU[:ADMIN_SEKME]  # sıra numaraları aynı kalır
    ogeler = []
    for i, (ad, ikon) in enumerate(gorunen):
        secili = app.durum["sekme"] == i
        renk = t["vurgu"] if secili else t["yazi_soluk"]
        ogeler.append(
            ft.Container(
                expand=1,
                padding=6 if admin else 10,
                on_click=app.sekme_sec(i),
                content=ft.Column(
                    spacing=2,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Icon(ikon, color=renk, size=28),
                        ft.Text(
                            ad,
                            size=12,
                            color=renk,
                            weight=ft.FontWeight.BOLD
                            if secili
                            else ft.FontWeight.NORMAL,
                        ),
                    ],
                ),
            )
        )
    return ft.Container(
        bgcolor=t["alt_bar"],
        margin=12,
        border_radius=26,
        shadow=GOLGE,
        content=ft.Row(spacing=0, controls=ogeler),
    )