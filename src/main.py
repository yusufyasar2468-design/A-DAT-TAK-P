# Başlatıcı: ekranlar arası geçişi yönetir. Çalıştır:  python main.py
import flet as ft

from veri import ADMIN
from tema import ACIK, KOYU
from bilesenler import ust_bar, alt_bar, yakinda, MENU, ADMIN_SEKME
from ekranlar.giris import giris_ekrani
from ekranlar.kayit import kayit_ekrani
from ekranlar.ana_sayfa import ana_sayfa
from ekranlar.profil import profil
from ekranlar.giderler import giderler
from ekranlar.odeme import odeme_yap
from ekranlar.admin import admin_paneli
from ekranlar.bildirim import bildirim_katmanlari


class Uygulama:
    def __init__(self, page: ft.Page):
        self.page = page
        self.durum = {
            "giris": False,
            "koyu": False,
            "sekme": 0,
            "bildirim_acik": False,
            "ekran": "giris",  # "giris" | "kayit"
            "bekleyen_kod": None,
            "kullanici": dict(ADMIN),
        }

    def tema(self):
        return KOYU if self.durum["koyu"] else ACIK

    # ---------- OLAYLAR ----------
    def tema_degistir(self, e):
        self.durum["koyu"] = not self.durum["koyu"]
        self.ciz()

    def bildirim_ac_kapa(self, e):
        self.durum["bildirim_acik"] = not self.durum["bildirim_acik"]
        self.ciz()

    def sekme_sec(self, i):
        def tikla(e):
            self.durum["sekme"] = i
            self.ciz()

        return tikla

    def cikis_yap(self, e):
        self.durum["giris"] = False
        self.durum["ekran"] = "giris"
        self.durum["sekme"] = 0
        self.durum["bildirim_acik"] = False
        self.durum["yil"] = None  # sonraki kişi bu yıldan başlasın
        self.ciz()

    # ---------- ÇİZİM ----------
    def ciz(self):
        page, durum = self.page, self.durum
        t = self.tema()
        page.theme_mode = ft.ThemeMode.DARK if durum["koyu"] else ft.ThemeMode.LIGHT
        page.bgcolor = t["bg"]
        page.controls.clear()

        if not durum["giris"]:
            if durum["ekran"] == "kayit" and durum["bekleyen_kod"]:
                page.add(kayit_ekrani(t, self))
            else:
                page.add(giris_ekrani(t, self))
            page.update()
            return

        # Yönetici sekmesine sadece admin girebilir (yetkisizse ana sayfaya döner)
        if durum["sekme"] == ADMIN_SEKME and not durum["kullanici"].get("admin"):
            durum["sekme"] = 0

        if durum["sekme"] == 0:
            icerik = ana_sayfa(t, self)
        elif durum["sekme"] == 1:
            icerik = odeme_yap(t, self)
        elif durum["sekme"] == 2:
            icerik = giderler(t, self)
        elif durum["sekme"] == 3:
            icerik = profil(t, self)
        elif durum["sekme"] == ADMIN_SEKME:
            icerik = admin_paneli(t, self)
        else:
            icerik = yakinda(t, MENU[durum["sekme"]][0])

        ana_kolon = ft.Column(
            spacing=0,
            controls=[
                ust_bar(t, self),
                ft.Container(expand=True, padding=16, content=icerik),
                alt_bar(t, self),
            ],
        )

        katmanlar = [ft.Container(content=ana_kolon, left=0, top=0, right=0, bottom=0)]
        if durum["bildirim_acik"]:
            katmanlar += bildirim_katmanlari(t, self)

        page.add(
            ft.Container(
                width=430,
                expand=True,
                bgcolor=t["bg"],
                content=ft.Stack(expand=True, controls=katmanlar),
            )
        )
        page.update()


def main(page: ft.Page):
    page.title = "Aidat Takibi"
    page.padding = 0
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    Uygulama(page).ciz()


ft.run(main)