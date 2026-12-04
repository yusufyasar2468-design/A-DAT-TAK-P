# Ortak parçalar: alanlar, butonlar, kart, üst bar, alt bar
import flet as ft
from tema import GOLGE, MOR_GOLGE
from veri import TAKIP_BASLANGIC_YIL, bu_yil, okunmamis_var, daire_goster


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
                visible=okunmamis_var(kul),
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
                                ft.Text(daire_goster(kul), size=13, color="#D4CCF5"),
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


ALT_BAR_YUKSEKLIK = 64
GOSTERGE_BOSLUK = 6  # gösterge ile bar kenarı / komşu sekme arasındaki boşluk
GOSTERGE_MS = 350  # gösterge kayma süresi (milisaniye)


def alt_bar(t, app):
    admin = bool(app.durum["kullanici"].get("admin"))
    gorunen = MENU if admin else MENU[:ADMIN_SEKME]  # sıra numaraları aynı kalır
    n = len(gorunen)
    bar_w = min(app.page.width or 430, 430) - 24  # 24 = sağ+sol dış boşluk (margin)
    oge_w = bar_w / n
    bos = GOSTERGE_BOSLUK
    secili_i = min(app.durum["sekme"], n - 1)

    # Seçili sekmenin arkasında duran, sekmeler arasında kayan yuvarlak gösterge
    gosterge = ft.Container(
        left=secili_i * oge_w + bos,
        top=bos,
        width=oge_w - 2 * bos,
        height=ALT_BAR_YUKSEKLIK - 2 * bos,
        border_radius=24,
        bgcolor="#2E" + t["vurgu"][1:],  # vurgu rengi, yarı saydam
        animate_position=ft.Animation(GOSTERGE_MS, ft.AnimationCurve.EASE_IN_OUT),
    )

    ogeler = []
    app.alt_ogeler = []  # (ikon, yazı): tıklayınca renkleri anında güncellemek için
    for i, (ad, ikon) in enumerate(gorunen):
        secili = app.durum["sekme"] == i
        renk = t["vurgu"] if secili else t["yazi_soluk"]
        ikon_k = ft.Icon(ikon, color=renk, size=26)
        yazi_k = ft.Text(
            ad,
            size=12,
            color=renk,
            weight=ft.FontWeight.BOLD if secili else ft.FontWeight.NORMAL,
        )
        app.alt_ogeler.append((ikon_k, yazi_k))
        ogeler.append(
            ft.Container(
                width=oge_w,
                height=ALT_BAR_YUKSEKLIK,
                alignment=ft.Alignment(0, 0),
                on_click=app.sekme_sec(i),
                content=ft.Column(
                    tight=True,
                    spacing=2,
                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[ikon_k, yazi_k],
                ),
            )
        )

    app.gosterge = gosterge
    app.gosterge_oge_w = oge_w
    app.gosterge_bosluk = bos
    return ft.Container(
        width=bar_w,
        bgcolor=t["alt_bar"],
        margin=12,
        border_radius=26,
        shadow=GOLGE,
        content=ft.Stack(
            width=bar_w,
            height=ALT_BAR_YUKSEKLIK,
            controls=[gosterge, ft.Row(spacing=0, controls=ogeler)],
        ),
    )
