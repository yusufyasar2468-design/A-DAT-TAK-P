# Ödeme Yap sekmesi: IBAN + hesap sahibi (admin düzenleyebilir),
# daire sakini için salt-okunur ödeme takvimi
from datetime import datetime
import flet as ft
from bilesenler import kart, alan, secili_yil, yil_secici
from veri import (
    HESAP,
    ODEMELER,
    AYLAR,
    AYLAR_UZUN,
    AIDAT_TUTARI,
    KENDI_DAIRE,
    kullanici_dairesi,
)

YESIL = "#22C55E"
KIRMIZI = "#EF4444"


def tl(n):
    """1850 -> '1.850'"""
    return f"{n:,}".replace(",", ".")


async def panoya_yaz(page, metin):
    """Metni panoya kopyalar. Başarılıysa True. Flet sürümüne göre uygun yolu dener."""
    try:  # güncel Flet: Clipboard servisi
        await ft.Clipboard().set(metin)
        return True
    except Exception:
        pass
    try:  # eski Flet
        sonuc = page.set_clipboard(metin)
        if hasattr(sonuc, "__await__"):
            await sonuc
        return True
    except Exception:
        return False


def kopya_butonu(t, tikla):
    return ft.Container(
        width=34,
        height=34,
        shape=ft.BoxShape.CIRCLE,
        bgcolor=t["basari_kart"],
        alignment=ft.Alignment(0, 0),
        on_click=tikla,
        content=ft.Icon(ft.Icons.CONTENT_COPY, color=t["vurgu"], size=18),
    )


def kucuk_buton(yazi, renk, yazi_renk, tikla=None):
    return ft.Container(
        expand=1,
        bgcolor=renk,
        border_radius=12,
        padding=10,
        alignment=ft.Alignment(0, 0),
        on_click=tikla,
        content=ft.Text(yazi, size=14, weight=ft.FontWeight.BOLD, color=yazi_renk),
    )


# ====================== IBAN KARTI ======================
def iban_karti(t, app, admin):
    page = app.page

    sonuc = ft.Text("", size=12, visible=False)

    # ---------- kopyalama ----------
    async def kopyala(metin, ad):
        if await panoya_yaz(page, metin):
            sonuc.value = f"{ad} kopyalandı ✓"
            sonuc.color = YESIL
        else:
            sonuc.value = "Kopyalanamadı. IBAN'ı seçip elle kopyalayabilirsin."
            sonuc.color = KIRMIZI
        sonuc.visible = True
        page.update()

    async def iban_kopyala(e):
        # Boşluksuz kopyalanır (banka uygulamaları genelde böyle ister)
        await kopyala(HESAP["iban"].replace(" ", ""), "IBAN")

    async def isim_kopyala(e):
        await kopyala(HESAP["isim"], "İsim")

    # ---------- admin: IBAN / isim düzenleme paneli ----------
    iban_kutu = alan(t, "IBAN", "TR00 0000 0000 0000 0000 0000 00", ft.Icons.ACCOUNT_BALANCE)
    isim_kutu = alan(t, "Hesap Sahibi (Ad Soyad)", "Ad Soyad", ft.Icons.PERSON_OUTLINE)
    duzenle_hata = ft.Text("", size=12, color=KIRMIZI, visible=False)

    def kaydet(e):
        yeni_iban = (iban_kutu.value or "").upper().replace(" ", "")
        yeni_isim = " ".join((isim_kutu.value or "").split())
        sayilar = yeni_iban[2:]
        if not (
            len(yeni_iban) == 26
            and yeni_iban.startswith("TR")
            and sayilar.isascii()
            and sayilar.isdigit()
        ):
            duzenle_hata.value = "IBAN TR ile başlamalı ve toplam 26 karakter olmalı."
        elif not yeni_isim:
            duzenle_hata.value = "Hesap sahibi adı boş olamaz."
        else:
            HESAP["iban"] = " ".join(yeni_iban[i : i + 4] for i in range(0, 26, 4))
            HESAP["isim"] = yeni_isim
            app.ciz()  # yeni bilgiler karta yansısın
            return
        duzenle_hata.visible = True
        page.update()

    iban_kutu.on_submit = kaydet
    isim_kutu.on_submit = kaydet

    panel = ft.Container(
        visible=False,
        content=ft.Column(
            spacing=10,
            controls=[
                iban_kutu,
                isim_kutu,
                duzenle_hata,
                ft.Row(
                    spacing=8,
                    controls=[
                        kucuk_buton("Kaydet", t["ust"], "#FFFFFF", kaydet),
                        kucuk_buton("Vazgeç", t["bg"], t["yazi"], lambda e: panel_ac_kapa(e)),
                    ],
                ),
            ],
        ),
    )

    def panel_ac_kapa(e):
        panel.visible = not panel.visible
        iban_kutu.value = HESAP["iban"]
        isim_kutu.value = HESAP["isim"]
        duzenle_hata.visible = False
        page.update()

    baslik_sag = []
    if admin:
        baslik_sag.append(
            ft.IconButton(
                icon=ft.Icons.EDIT,
                icon_color=t["vurgu"],
                on_click=panel_ac_kapa,
            )
        )

    return kart(
        t,
        ft.Column(
            spacing=12,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Row(
                            spacing=8,
                            controls=[
                                ft.Icon(ft.Icons.ACCOUNT_BALANCE, color=t["vurgu"]),
                                ft.Text(
                                    "IBAN",
                                    size=20,
                                    weight=ft.FontWeight.BOLD,
                                    color=t["yazi"],
                                ),
                            ],
                        ),
                        ft.Row(spacing=0, controls=baslik_sag),
                    ],
                ),
                ft.Row(
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Text(
                            HESAP["iban"],
                            size=17,
                            weight=ft.FontWeight.W_600,
                            color=t["yazi"],
                            selectable=True,
                            expand=True,
                        ),
                        kopya_butonu(t, iban_kopyala),
                    ],
                ),
                ft.Divider(color="#44" + t["yazi_soluk"][1:], height=1),
                ft.Row(
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Column(
                            expand=True,
                            spacing=2,
                            controls=[
                                ft.Text("Hesap Sahibi", size=12, color=t["yazi_soluk"]),
                                ft.Text(
                                    HESAP["isim"],
                                    size=20,
                                    weight=ft.FontWeight.BOLD,
                                    color=t["yazi"],
                                ),
                            ],
                        ),
                        kopya_butonu(t, isim_kopyala),
                    ],
                ),
                sonuc,
                panel,
            ],
        ),
    )


# ====================== ÖDEME TAKVİMİ (daire sakini, salt okunur) ======================
def takvim_karti(t, app):
    kul = app.durum["kullanici"]
    daire = KENDI_DAIRE["daire"] if kul.get("admin") else kullanici_dairesi(kul["ad"])
    tum = ODEMELER.get(daire, set()) if daire is not None else set()
    yil = secili_yil(app)
    odenenler = {ay for (y, ay) in tum if y == yil}  # seçili yılda ödenen aylar
    simdi = datetime.now()
    bu_ay = simdi.month if yil == simdi.year else None  # vurgu sadece bu yılda

    def hucre(ay):
        odendi = ay in odenenler
        return ft.Container(
            expand=1,
            padding=8,
            border_radius=14,
            bgcolor=t["basari_kart"] if ay == bu_ay else None,
            content=ft.Column(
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
                        size=30,
                    ),
                ],
            ),
        )

    hucreler = [hucre(ay) for ay in range(1, 13)]
    satirlar = [ft.Row(spacing=0, controls=hucreler[i : i + 4]) for i in (0, 4, 8)]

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
                            "Ödeme Takvimim",
                            size=20,
                            weight=ft.FontWeight.BOLD,
                            color=t["yazi"],
                        ),
                        yil_secici(t, app),
                    ],
                ),
                ft.Text(
                    "Aidat her ayın 1'inde ödenir.", size=12, color=t["yazi_soluk"]
                ),
                ft.Text(
                    f"{len(odenenler)} / 12 ay ödendi • "
                    f"{tl(len(odenenler) * AIDAT_TUTARI)} TL",
                    size=15,
                    weight=ft.FontWeight.W_600,
                    color=t["vurgu"],
                ),
                ft.Divider(color="#44" + t["yazi_soluk"][1:], height=1),
            ]
            + satirlar
            + [
                ft.Text(
                    (
                        "Yönetici panelinde Gelirler listesindeki kendi adının "
                        "satırından işaretlediğin aylar yeşil olur. Buradan "
                        "değişiklik yapılamaz."
                        if kul.get("admin")
                        else "Ödemen yönetici tarafından onaylandığında ay yeşil olur. "
                        "Buradan değişiklik yapılamaz."
                    ),
                    size=12,
                    color=t["yazi_soluk"],
                )
            ],
        ),
    )


# ====================== ANA FONKSİYON ======================
def odeme_yap(t, app):
    admin = bool(app.durum["kullanici"].get("admin"))

    bilgi = ft.Container(
        bgcolor=t["basari_kart"],
        border_radius=16,
        padding=14,
        content=ft.Row(
            spacing=10,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Icon(ft.Icons.INFO_OUTLINE, color=t["vurgu"]),
                ft.Text(
                    "Yakında IBAN ile ödeme gelecek.",
                    size=15,
                    color=t["yazi"],
                    expand=True,
                ),
            ],
        ),
    )

    parcalar = [bilgi, iban_karti(t, app, admin), takvim_karti(t, app)]

    return ft.Column(
        expand=True,
        scroll=ft.ScrollMode.AUTO,
        spacing=16,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        controls=parcalar,
    )