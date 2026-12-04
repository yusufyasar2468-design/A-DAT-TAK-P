# Başlatıcı: ekranlar arası geçişi yönetir. Çalıştır:  python main.py
import asyncio
import traceback

import flet as ft

import oturum
from veri import ADMIN, oturum_bul, oturum_kapat, verileri_yukle, verileri_kaydet
from tema import ACIK, KOYU
from bilesenler import ust_bar, alt_bar, yakinda, MENU, ADMIN_SEKME, GOSTERGE_MS
from ekranlar.giris import giris_ekrani
from ekranlar.kayit import kayit_ekrani
from ekranlar.sifre_sifirla import sifre_sifirla_ekrani
from ekranlar.ana_sayfa import ana_sayfa
from ekranlar.profil import profil
from ekranlar.giderler import giderler
from ekranlar.odeme import odeme_yap
from ekranlar.admin import admin_paneli
from ekranlar.bildirim import bildirim_katmanlari, bildirim_kapanis_animasyonu

# ---------- karanlık / aydınlık geçiş efekti ayarları ----------
GECIS_MS = 500  # efektin toplam süresi (milisaniye)
DOLU_ORAN = 0.4  # 0-1 arası. Küçüldükçe kenar daha yumuşak / geniş olur, büyüdükçe keskinleşir


class Uygulama:
    def __init__(self, page: ft.Page):
        self.page = page
        self.sonra = []  # ciz() bittikten sonra çalışacak animasyon işleri
        self.kok_stack = None  # ekrandaki ana katman (geçiş perdesi buna eklenir)
        self.gecis_suruyor = False  # geçiş efekti sürerken ikinci basışı yok say
        self.kapaniyor = False  # bildirim kapanış animasyonu sürerken ikinci basışı yok say
        self.bildirim_nesneleri = None  # bildirim.py her çizimde doldurur
        self.gosterge = None  # alt menüdeki kayan yuvarlak (alt_bar her çizimde doldurur)
        self.gosterge_oge_w = 0
        self.gosterge_bosluk = 0
        self.alt_ogeler = []
        self.sekme_gecisi = False  # gösterge kayarken ikinci basışı yok say
        self.durum = {
            "giris": False,
            "koyu": False,
            "sekme": 0,
            "bildirim_acik": False,
            "ekran": "giris",  # "giris" | "kayit" | "sifirla"
            "bekleyen_kod": None,
            "kullanici": dict(ADMIN),
            "oturum_token": None,  # "Beni hatırla" ile açılmış oturumun anahtarı
        }

    def tema(self):
        return KOYU if self.durum["koyu"] else ACIK

    # ---------- OLAYLAR ----------
    async def tema_degistir(self, e):
        if self.gecis_suruyor:
            return
        self.gecis_suruyor = True
        try:
            await self._tema_gecisi()
        except Exception:
            # Efekt bir sebeple bozulursa bile tema yine de değişsin.
            traceback.print_exc()
            self.ciz()
        finally:
            self.gecis_suruyor = False

    async def _tema_gecisi(self):
        """Ekranın ortasından kenarlara doğru yeni temanın arka plan rengi yayılır.
        Perde arayüzün ARKASINDA kalır, üst bar / kartlar / alt menü hep görünür."""
        page, durum = self.page, self.durum
        durum["koyu"] = not durum["koyu"]  # artık hedef tema
        if not durum["giris"] or self.kok_stack is None:
            self.ciz()
            return

        yeni_bg = self.tema()["bg"]
        seffaf = "#00" + yeni_bg[1:]  # aynı renk, tamamen saydam

        def gradyan(yaricap):
            return ft.RadialGradient(
                center=ft.Alignment(0, 0),
                radius=yaricap,
                colors=[yeni_bg, yeni_bg, seffaf],
                stops=[0.0, DOLU_ORAN, 1.0],
            )

        genislik = min(page.width or 430, 430)
        yukseklik = page.height or 760
        uzak = ((genislik / 2) ** 2 + (yukseklik / 2) ** 2) ** 0.5 / min(genislik, yukseklik)
        son_yaricap = uzak / DOLU_ORAN + 0.1

        perde = ft.Container(
            left=0,
            top=0,
            right=0,
            bottom=0,
            gradient=gradyan(0.01),  # başta görünmeyecek kadar küçük
            animate=ft.Animation(GECIS_MS, ft.AnimationCurve.EASE_IN_OUT),
        )
        # index 0 => en alta: arayüz (ana_kolon) perdenin üstünde kalır
        self.kok_stack.controls.insert(0, perde)
        page.update()
        await asyncio.sleep(0.05)  # Flet'in başlangıç hâlini çizmesine zaman ver
        perde.gradient = gradyan(son_yaricap)
        page.update()
        await asyncio.sleep(GECIS_MS / 1000 + 0.05)

        # Arka plan tamamen yeni renkte; ekranı yeni temayla çiz.
        self.ciz()

    async def bildirim_ac_kapa(self, e):
        if self.durum["bildirim_acik"]:
            # KAPANIŞ: önce küçülüp solsun, sonra ekran bildirimsiz çizilsin
            if self.kapaniyor:
                return
            self.kapaniyor = True
            try:
                await bildirim_kapanis_animasyonu(self)
            except Exception:
                traceback.print_exc()
            finally:
                self.kapaniyor = False
            self.durum["bildirim_acik"] = False
            self.ciz()
        else:
            # AÇILIŞ: animasyon sadece açılırken oynasın
            self.durum["bildirim_acik"] = True
            self.durum["bildirim_anim"] = True
            self.ciz()

    def sekme_sec(self, i):
        async def tikla(e):
            if self.sekme_gecisi or self.durum["sekme"] == i:
                return
            self.sekme_gecisi = True
            try:
                if self.gosterge is not None and self.kok_stack is not None:
                    t = self.tema()
                    # ikon / yazı renkleri yeni sekmeye geçsin, gösterge oraya kaysın
                    for k, (ikon, yazi) in enumerate(self.alt_ogeler):
                        renk = t["vurgu"] if k == i else t["yazi_soluk"]
                        ikon.color = renk
                        yazi.color = renk
                        yazi.weight = (
                            ft.FontWeight.BOLD if k == i else ft.FontWeight.NORMAL
                        )
                    self.gosterge.left = i * self.gosterge_oge_w + self.gosterge_bosluk
                    self.page.update()
                    await asyncio.sleep(GOSTERGE_MS / 1000 + 0.03)
            except Exception:
                traceback.print_exc()
            finally:
                self.sekme_gecisi = False
            self.durum["sekme"] = i
            self.ciz()

        return tikla

    async def cikis_yap(self, e):
        token = self.durum.get("oturum_token")
        if token:  # çıkış yapınca "beni hatırla" da silinir
            oturum_kapat(token)
            self.durum["oturum_token"] = None
            await oturum.sil(self.page)
        self.durum["giris"] = False
        self.durum["ekran"] = "giris"
        self.durum["sekme"] = 0
        self.durum["bildirim_acik"] = False
        self.durum["yil"] = None  # sonraki kişi bu yıldan başlasın
        self.ciz()

    async def oturum_yukle(self):
        """Bu tarayıcıda "beni hatırla" ile kaydedilmiş geçerli oturum varsa girişi yapar."""
        token = await oturum.oku(self.page)
        kul = oturum_bul(token) if token else None
        if kul:
            self.durum["kullanici"] = kul
            self.durum["oturum_token"] = token
            self.durum["giris"] = True

    # ---------- ÇİZİM ----------
    def ciz(self, ek_katman=None):
        """Ekranı baştan çizer. ek_katman verilirse (tema geçişi kapağı) en üste konur."""
        page, durum = self.page, self.durum
        verileri_kaydet()  # her ekran çiziminde değişen veri varsa diske yaz
        t = self.tema()
        page.theme_mode = ft.ThemeMode.DARK if durum["koyu"] else ft.ThemeMode.LIGHT
        page.bgcolor = t["bg"]
        page.controls.clear()
        self.sonra = []  # önceki çizimden kalan animasyon işleri varsa at
        self.gosterge = None  # alt_bar yeniden dolduracak

        if not durum["giris"]:
            if durum["ekran"] == "kayit" and durum["bekleyen_kod"]:
                page.add(kayit_ekrani(t, self))
            elif durum["ekran"] == "sifirla":
                page.add(sifre_sifirla_ekrani(t, self))
            else:
                page.add(giris_ekrani(t, self))
            page.update()
            return

        katmanlar = self.katmanlar()
        if ek_katman is not None:
            katmanlar.append(ek_katman)
        self.kok_stack = ft.Stack(expand=True, controls=katmanlar)
        page.add(
            ft.Container(
                width=430,
                expand=True,
                bgcolor=t["bg"],
                content=self.kok_stack,
            )
        )
        page.update()

        # Çizim bitti: sıradaki animasyonları (örn. bildirim penceresi açılışı) başlat
        isler, self.sonra = self.sonra, []
        for is_ in isler:
            page.run_task(is_)

    def katmanlar(self):
        """Giriş yapılmış ekranın katmanları: sayfa içeriği + (açıksa) bildirim penceresi."""
        durum = self.durum
        t = self.tema()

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
        return katmanlar


async def otomatik_kaydet():
    """Ekran çizilmese bile (örn. bir kutuya yazıp ✓'ye basınca) değişiklikler
    en geç 2 saniyede diske yazılsın."""
    while True:
        await asyncio.sleep(2)
        try:
            verileri_kaydet()
        except Exception:
            traceback.print_exc()


async def main(page: ft.Page):
    verileri_yukle()  # diskteki kayıtlı veriyi belleğe al (oturum_yukle'den önce)
    page.run_task(otomatik_kaydet)
    page.title = "Dairem"
    page.padding = 0
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    uygulama = Uygulama(page)
    await uygulama.oturum_yukle()
    uygulama.ciz()


ft.run(main, view=ft.AppView.WEB_BROWSER, port=8550)