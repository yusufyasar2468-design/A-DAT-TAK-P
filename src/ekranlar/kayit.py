import flet as ft
from tema import GOLGE
from bilesenler import alan, mor_buton, ust_mor, sifre_gucu
from veri import ADMIN_KULLANICI, KAYITLI, norm


def kayit_ekrani(t, app):
    durum, page = app.durum, app.page
    bilgi = durum["bekleyen_kod"]

    kullanici = alan(
        t, "Yeni Kullanıcı Adı Belirle", "Kullanıcı Adı", ft.Icons.PERSON_OUTLINE
    )
    sifre = alan(
        t,
        "Yeni Şifre",
        "En az 6 karakter",
        ft.Icons.LOCK_OUTLINE,
        password=True,
        can_reveal_password=True,
    )
    sifre2 = alan(
        t,
        "Şifre Tekrar",
        "Şifreni tekrar yaz",
        ft.Icons.LOCK_OUTLINE,
        password=True,
        can_reveal_password=True,
    )
    hata = ft.Text("", color="#EF4444", size=13, visible=False)

    parcalar = [
        ft.Container(expand=1, height=6, border_radius=3, bgcolor="#D1D5DB")
        for _ in range(5)
    ]
    guc_yazi = ft.Text("", size=13, color=t["yazi_soluk"])
    eslesme = ft.Icon(ft.Icons.CHECK_CIRCLE, color="#22C55E", size=20, visible=False)

    def eslesme_guncelle(e):
        eslesme.visible = bool(sifre2.value) and sifre2.value == sifre.value
        page.update()

    def guc_guncelle(e):
        s = sifre.value or ""
        p = sifre_gucu(s) if s else 0
        if p <= 1:
            renk, ad = "#EF4444", "Zayıf"
        elif p == 2:
            renk, ad = "#F59E0B", "Orta"
        elif p <= 4:
            renk, ad = "#22C55E", "Güçlü"
        else:
            renk, ad = "#16A34A", "Çok güçlü"
        for i, pr in enumerate(parcalar):
            pr.bgcolor = renk if (s and i < p) else "#D1D5DB"
        guc_yazi.value = ad if s else ""
        eslesme_guncelle(None)

    sifre.on_change = guc_guncelle
    sifre2.on_change = eslesme_guncelle

    def tamamla(e):
        k = (kullanici.value or "").strip()
        s = sifre.value or ""
        if len(k) < 3:
            hata.value = "Kullanıcı adı en az 3 karakter olmalı."
        elif norm(k) == norm(ADMIN_KULLANICI) or norm(k) in KAYITLI:
            hata.value = "Bu kullanıcı adı zaten alınmış."
        elif len(s) < 6:
            hata.value = "Şifre en az 6 karakter olmalı."
        elif s != (sifre2.value or ""):
            hata.value = "Şifreler eşleşmiyor."
        else:
            KAYITLI[norm(k)] = {
                "ad": k,
                "sifre": s,
                "apt": bilgi["apt"],
                "daire": bilgi["daire"],
            }
            bilgi["kullanan"] = k  # kod tek kullanımlık
            durum["kullanici"] = {
                "ad": k,
                "daire": f"Apt: {bilgi['apt']} D: {bilgi['daire']}",
                "admin": False,
            }
            durum["giris"] = True
            durum["ekran"] = "giris"
            durum["bekleyen_kod"] = None
            durum["sekme"] = 0
            app.ciz()
            return
        hata.visible = True
        page.update()

    sifre2.on_submit = tamamla

    def geri(e):
        durum["ekran"] = "giris"
        durum["bekleyen_kod"] = None
        app.ciz()

    baslik = ft.Container(
        padding=ft.Padding(12, 24, 20, 0),
        content=ft.Column(
            spacing=14,
            controls=[
                ft.Row(
                    controls=[
                        ft.Container(width=48, height=48),  # geri butonuna yer (butonun kendisi en üstte çiziliyor)
                        ft.Text(
                            "Hesabını Oluştur",
                            size=26,
                            weight=ft.FontWeight.BOLD,
                            color="#FFFFFF",
                        ),
                    ]
                ),
                ft.Container(
                    margin=ft.Margin(8, 0, 0, 0),
                    padding=ft.Padding(14, 12, 14, 12),
                    border_radius=16,
                    bgcolor="#33FFFFFF",
                    content=ft.Row(
                        spacing=10,
                        controls=[
                            ft.Icon(ft.Icons.CHECK_CIRCLE, color="#C4B5FD"),
                            ft.Text(
                                f"Davet Kodu Doğrulandı • Apt: {bilgi['apt']} "
                                f"D: {bilgi['daire']}",
                                size=14,
                                color="#FFFFFF",
                            ),
                        ],
                    ),
                ),
            ],
        ),
    )

    # Geri butonu Stack'in en üstünde olmalı (kaydırılan sütunun altında kalırsa tıklanmaz)
    geri_butonu = ft.Container(
        left=12,
        top=24,
        content=ft.IconButton(
            icon=ft.Icons.ARROW_BACK_IOS_NEW,
            icon_color="#FFFFFF",
            on_click=geri,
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
            spacing=14,
            controls=[
                ft.Text(
                    "Hesabını Kur",
                    size=26,
                    weight=ft.FontWeight.BOLD,
                    color=t["yazi"],
                ),
                ft.Text(
                    "Dairenize özel giriş bilgilerinizi oluşturun.",
                    size=14,
                    color=t["yazi"],
                ),
                kullanici,
                sifre,
                ft.Row(spacing=6, controls=parcalar),
                guc_yazi,
                ft.Row(
                    spacing=8,
                    controls=[ft.Container(expand=True, content=sifre2), eslesme],
                ),
                hata,
                mor_buton(t, "Hesabı Tamamla ve Giriş Yap", tamamla),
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
                ust_mor(t, baslik, yukseklik=250),
                ft.Column(
                    left=0,
                    top=0,
                    right=0,
                    bottom=0,
                    scroll=ft.ScrollMode.AUTO,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=0,
                    controls=[ft.Container(height=190), kart_ic],
                ),
                geri_butonu,
            ],
        ),
    )