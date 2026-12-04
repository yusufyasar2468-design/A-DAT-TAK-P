import flet as ft
import oturum
from tema import GOLGE
from bilesenler import alan, mor_buton, ust_mor
from veri import (
    ADMIN,
    ADMIN_KULLANICI,
    ADMIN_SIFRE,
    KAYITLI,
    norm,
    kod_bul,
    oturum_ac,
    oturum_kapat,
)


def giris_ekrani(t, app):
    durum, page = app.durum, app.page

    kullanici = alan(t, "Kullanıcı Adı", "Kullanıcı adın", ft.Icons.PERSON_OUTLINE)
    sifre = alan(
        t,
        "Şifre",
        "Şifren",
        ft.Icons.LOCK_OUTLINE,
        password=True,
        can_reveal_password=True,
    )
    kod = alan(t, "Davet Kodu", "Örn: APARTMAN_1", ft.Icons.VPN_KEY_OUTLINED)
    hata = ft.Text("", color="#EF4444", size=13, visible=False)

    # "Beni hatırla": işaretliyse bu tarayıcı bir dahaki sefere şifresiz giriş yapar
    hatirla = ft.Checkbox(value=False)

    def hatirla_degistir(e):
        hatirla.value = not hatirla.value
        page.update()

    hatirla_satiri = ft.Row(
        spacing=4,
        controls=[
            hatirla,
            ft.Container(
                on_click=hatirla_degistir,
                content=ft.Text("Beni hatırla", size=14, color=t["yazi"]),
            ),
        ],
    )

    def unuttum_tikla(e):
        durum["ekran"] = "sifirla"
        app.ciz()

    unuttum = ft.Container(
        on_click=unuttum_tikla,
        content=ft.Text(
            "Şifremi unuttum",
            size=14,
            weight=ft.FontWeight.W_500,
            color=t["vurgu"],
        ),
    )

    async def hatirla_kaydet():
        """"Beni hatırla" işaretliyse oturum anahtarını bu tarayıcıya kaydeder."""
        if not hatirla.value:
            return
        token = oturum_ac(durum["kullanici"])
        if await oturum.kaydet(page, token):
            durum["oturum_token"] = token
        else:
            oturum_kapat(token)

    def hata_goster(mesaj):
        hata.value = mesaj
        hata.visible = True
        page.update()

    async def dene(e):
        k = (kullanici.value or "").strip()
        s = sifre.value or ""
        c = (kod.value or "").strip()

        # 1) Davet kodu girildiyse -> hesap oluşturma ekranına geç
        if c:
            bilgi = kod_bul(c)
            if not bilgi:
                hata_goster("Davet kodu geçersiz.")
                return
            if bilgi["kullanan"]:
                hata_goster("Bu kod daha önce kullanılmış.")
                return
            durum["bekleyen_kod"] = bilgi
            durum["ekran"] = "kayit"
            app.ciz()
            return

        # 2) Admin girişi (kullanıcı adı ve şifre büyük/küçük harfe kadar birebir aynı olmalı)
        if k == ADMIN_KULLANICI and s == ADMIN_SIFRE:
            durum["kullanici"] = dict(ADMIN)
            await hatirla_kaydet()
            durum["giris"] = True
            durum["sekme"] = 0
            app.ciz()
            return

        # 3) Hesabını kurmuş daire sakini girişi
        # (kullanıcı adı ve şifre birebir aynı olmalı: Ali ile ali farklıdır)
        kayit = KAYITLI.get(norm(k))
        if kayit and kayit["ad"] == k and kayit["sifre"] == s:
            durum["kullanici"] = {
                "ad": kayit["ad"],
                "daire": f"Apt: {kayit['apt']} D: {kayit['daire']}",
                "admin": False,
            }
            await hatirla_kaydet()
            durum["giris"] = True
            durum["sekme"] = 0
            app.ciz()
            return

        hata_goster("Kullanıcı adı veya şifre hatalı.")

    sifre.on_submit = dene
    kod.on_submit = dene

    baslik = ft.Container(
        padding=ft.Padding(20, 24, 20, 0),
        content=ft.Column(
            spacing=0,
            controls=[
                ft.Container(height=48),  # tema butonuna yer (butonun kendisi aşağıda, en üstte çiziliyor)
                ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=14,
                    controls=[
                        ft.Container(
                            width=56,
                            height=56,
                            border_radius=16,
                            bgcolor="#33FFFFFF",
                            alignment=ft.Alignment(0, 0),
                            content=ft.Icon(
                                ft.Icons.APARTMENT, color="#FFFFFF", size=34
                            ),
                        ),
                        ft.Text(
                            "Dairem",
                            size=32,
                            weight=ft.FontWeight.BOLD,
                            color="#FFFFFF",
                        ),
                    ],
                ),
            ],
        ),
    )

    # Tema butonu Stack'in en üstünde olmalı. Kaydırılan sütun tüm ekranı kapladığı
    # için, altında kalan buton tıklamayı alamıyordu.
    tema_butonu = ft.Container(
        top=24,
        right=20,
        content=ft.IconButton(
            icon=ft.Icons.LIGHT_MODE if durum["koyu"] else ft.Icons.DARK_MODE,
            icon_color="#FFFFFF",
            on_click=app.tema_degistir,
        ),
    )

    kart_ic = ft.Container(
        width=380,
        margin=16,
        padding=24,
        bgcolor=t["kart"],
        border_radius=26,
        shadow=GOLGE,
        content=ft.Column(
            tight=True,
            spacing=16,
            controls=[
                ft.Text(
                    "Giriş Yap",
                    size=26,
                    weight=ft.FontWeight.BOLD,
                    color=t["yazi"],
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Text(
                    "Lütfen hesap bilgilerinizi veya apartman davet kodunu "
                    "girerek giriş yapın.",
                    size=14,
                    color=t["yazi"],
                    text_align=ft.TextAlign.CENTER,
                ),
                kullanici,
                sifre,
                kod,
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[hatirla_satiri, unuttum],
                ),
                ft.Text(
                    "Yeni kayıtlarda yönetici kodunu girerek hesap "
                    "oluşturabilirsiniz.",
                    size=13,
                    color=t["yazi_soluk"],
                ),
                hata,
                mor_buton(t, "Giriş Yap", dene),
            ],
        ),
    )

    return ft.Container(
        width=430,
        expand=True,
        bgcolor=t["bg"],
        content=ft.Stack(
            expand=True,
            controls=[
                ust_mor(t, baslik),
                ft.Column(
                    left=0,
                    top=0,
                    right=0,
                    bottom=0,
                    scroll=ft.ScrollMode.AUTO,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=0,
                    controls=[
                        ft.Container(height=150),
                        kart_ic,
                        ft.Container(  # firma adı: hafif silik
                            opacity=0.45,
                            padding=ft.Padding(0, 4, 0, 24),
                            content=ft.Text(
                                "LogicWorks",
                                size=13,
                                weight=ft.FontWeight.W_500,
                                color=t["yazi"],
                            ),
                        ),
                    ],
                ),
                tema_butonu,
            ],
        ),
    )