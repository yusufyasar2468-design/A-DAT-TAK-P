# Şifre sıfırlama ekranı: yöneticinin verdiği 6 haneli kodla yeni şifre belirlenir.
import asyncio

import flet as ft
from tema import GOLGE
from bilesenler import alan, mor_buton, ust_mor, sifre_gucu
from veri import sifre_sifirla


def sifre_sifirla_ekrani(t, app):
    durum, page = app.durum, app.page
    mesgul = {"deger": False}  # çift basışı engeller

    kullanici = alan(t, "Kullanıcı Adı", "Kullanıcı adın", ft.Icons.PERSON_OUTLINE)
    kod = alan(
        t,
        "Sıfırlama Kodu",
        "6 haneli kod",
        ft.Icons.VPN_KEY_OUTLINED,
        keyboard_type=ft.KeyboardType.NUMBER,
        max_length=6,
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
    mesaj = ft.Text("", color="#EF4444", size=13, visible=False)

    # ---------- şifre gücü + eşleşme göstergesi (kayıt ekranındaki gibi) ----------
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

    def hata_goster(yazi):
        mesaj.value = yazi
        mesaj.color = "#EF4444"
        mesaj.visible = True
        page.update()

    def girise_don():
        durum["ekran"] = "giris"
        app.ciz()

    async def tamamla(e):
        if mesgul["deger"]:
            return
        s = sifre.value or ""
        if not (kullanici.value or "").strip():
            hata_goster("Kullanıcı adını yaz.")
        elif len((kod.value or "").strip()) != 6:
            hata_goster("Sıfırlama kodu 6 haneli olmalı.")
        elif len(s) < 6:
            hata_goster("Şifre en az 6 karakter olmalı.")
        elif s != (sifre2.value or ""):
            hata_goster("Şifreler eşleşmiyor.")
        else:
            ok, yazi = sifre_sifirla(kullanici.value, kod.value, s)
            if not ok:
                hata_goster(yazi)
                return
            mesgul["deger"] = True
            mesaj.value = yazi
            mesaj.color = "#22C55E"
            mesaj.visible = True
            page.update()
            await asyncio.sleep(1.4)
            girise_don()

    sifre2.on_submit = tamamla

    def geri(e):
        girise_don()

    baslik = ft.Container(
        padding=ft.Padding(12, 24, 20, 0),
        content=ft.Column(
            spacing=14,
            controls=[
                ft.Row(
                    controls=[
                        ft.Container(width=48, height=48),  # geri butonuna yer
                        ft.Text(
                            "Şifre Sıfırla",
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
                            ft.Icon(ft.Icons.INFO_OUTLINE, color="#C4B5FD"),
                            ft.Container(
                                expand=True,
                                content=ft.Text(
                                    "Sıfırlama kodunu yöneticiden al.",
                                    size=14,
                                    color="#FFFFFF",
                                ),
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
                    "Yeni Şifre Belirle",
                    size=26,
                    weight=ft.FontWeight.BOLD,
                    color=t["yazi"],
                ),
                ft.Text(
                    "Kullanıcı adını, yöneticinin verdiği kodu ve yeni şifreni gir.",
                    size=14,
                    color=t["yazi"],
                ),
                kullanici,
                kod,
                sifre,
                ft.Row(spacing=6, controls=parcalar),
                guc_yazi,
                ft.Row(
                    spacing=8,
                    controls=[ft.Container(expand=True, content=sifre2), eslesme],
                ),
                mesaj,
                mor_buton(t, "Şifreyi Değiştir", tamamla),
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
