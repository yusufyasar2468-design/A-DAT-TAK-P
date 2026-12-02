import flet as ft
from tema import GOLGE
from bilesenler import kart, alan
from veri import DAVET_KODLARI, KAYITLI, norm


def kucuk_buton(yazi, renk, yazi_renk):
    return ft.Container(
        expand=1,
        bgcolor=renk,
        border_radius=12,
        padding=10,
        alignment=ft.Alignment(0, 0),
        content=ft.Text(yazi, size=14, weight=ft.FontWeight.BOLD, color=yazi_renk),
    )


def daire_satiri(t, page, d):
    """Bir dairenin davet kodu (isim değiştirilebilir) + hesap silme."""
    kutu = alan(t, f"Daire {d['daire']}", "Kod", ft.Icons.VPN_KEY_OUTLINED)
    kutu.value = d["kod"]
    kutu.dense = True
    kutu.expand = True
    durum_yazi = ft.Text(
        f"Kullanıldı • {d['kullanan']}" if d["kullanan"] else "Henüz kullanılmadı",
        size=12,
        color=t["vurgu"] if d["kullanan"] else t["yazi_soluk"],
    )

    # ---------- kod ismini kaydet ----------
    def kaydet(e):
        yeni = (kutu.value or "").strip().replace(" ", "_")
        if not yeni:
            durum_yazi.value = "Kod boş olamaz."
            durum_yazi.color = "#EF4444"
        elif any(x is not d and norm(x["kod"]) == norm(yeni) for x in DAVET_KODLARI):
            durum_yazi.value = "Bu kod başka bir dairede var."
            durum_yazi.color = "#EF4444"
        else:
            d["kod"] = yeni
            kutu.value = yeni
            durum_yazi.value = "Kaydedildi ✓"
            durum_yazi.color = "#22C55E"
        page.update()

    kutu.on_submit = kaydet

    # ---------- hesap silme (önce "emin misin?" diye sorar) ----------
    sil_btn = ft.Container(
        visible=bool(d["kullanan"]),  # sadece hesabı kurulmuş dairelerde görünür
        padding=4,
        content=ft.Row(
            spacing=4,
            tight=True,
            controls=[
                ft.Icon(ft.Icons.DELETE_OUTLINE, color="#EF4444", size=16),
                ft.Text(
                    "Hesabı Sil",
                    size=12,
                    weight=ft.FontWeight.W_500,
                    color="#EF4444",
                ),
            ],
        ),
    )
    onay_yazi = ft.Text("", size=13, color=t["yazi"])
    evet = kucuk_buton("Evet, Sil", "#EF4444", "#FFFFFF")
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

    def sil_sor(e):
        onay_yazi.value = (
            f"Emin misin? “{d['kullanan']}” hesabı silinecek ve bu kod tekrar "
            "kullanılabilir olacak. Bu işlem geri alınamaz."
        )
        onay.visible = True
        page.update()

    def vazgec_tikla(e):
        onay.visible = False
        page.update()

    def sil(e):
        ad = d["kullanan"]
        if ad:
            KAYITLI.pop(norm(ad), None)  # hesabı sil
        d["kullanan"] = None  # kod tekrar kullanılabilir
        durum_yazi.value = "Henüz kullanılmadı"
        durum_yazi.color = t["yazi_soluk"]
        sil_btn.visible = False
        onay.visible = False
        page.update()

    sil_btn.on_click = sil_sor
    vazgec.on_click = vazgec_tikla
    evet.on_click = sil

    return ft.Column(
        spacing=2,
        controls=[
            ft.Row(
                spacing=4,
                controls=[
                    kutu,
                    ft.IconButton(
                        icon=ft.Icons.CHECK_CIRCLE,
                        icon_color=t["vurgu"],
                        on_click=kaydet,
                    ),
                ],
            ),
            ft.Row(controls=[ft.Container(expand=True, content=durum_yazi), sil_btn]),
            onay,
        ],
    )


def kodlar_karti(t, app):
    """Sadece admin görür: her dairenin davet kodu, isim değiştirilebilir, hesap silinebilir."""
    page = app.page
    satirlar = [
        ft.Text(
            "Daire Davet Kodları",
            size=20,
            weight=ft.FontWeight.BOLD,
            color=t["yazi"],
        ),
        ft.Text(
            "Bu kodları daire sakinlerine ver. İsmi değiştirip ✓ ile kaydedebilirsin. "
            "Hesabı kurulmuş dairelerde “Hesabı Sil” ile hesabı kaldırabilirsin.",
            size=13,
            color=t["yazi_soluk"],
        ),
    ]
    for d in DAVET_KODLARI:
        satirlar.append(daire_satiri(t, page, d))
    return kart(t, ft.Column(spacing=10, controls=satirlar))


def profil(t, app):
    kul = app.durum["kullanici"]
    admin = bool(kul.get("admin"))
    cikis = ft.Container(
        on_click=app.cikis_yap,
        bgcolor="#EF4444",
        border_radius=16,
        padding=14,
        shadow=GOLGE,
        alignment=ft.Alignment(0, 0),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.CENTER,
            controls=[
                ft.Icon(ft.Icons.LOGOUT, color="#FFFFFF"),
                ft.Text(
                    "Çıkış Yap", size=16, weight=ft.FontWeight.BOLD, color="#FFFFFF"
                ),
            ],
        ),
    )
    kimlik = kart(
        t,
        ft.Row(
            controls=[
                ft.CircleAvatar(
                    content=ft.Icon(ft.Icons.PERSON, color="#FFFFFF"),
                    bgcolor="#7C3AED",
                    radius=28,
                ),
                ft.Column(
                    spacing=0,
                    controls=[
                        ft.Text(
                            kul["ad"],
                            size=20,
                            weight=ft.FontWeight.BOLD,
                            color=t["yazi"],
                        ),
                        ft.Text(
                            "Yönetici hesabı" if admin else "Daire sakini",
                            size=14,
                            color=t["yazi_soluk"],
                        ),
                    ],
                ),
            ]
        ),
    )
    parcalar = [kimlik]
    if admin:
        parcalar.append(kodlar_karti(t, app))
    parcalar.append(cikis)
    return ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, spacing=16, controls=parcalar)