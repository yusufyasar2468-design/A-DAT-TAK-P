# Gider kanıtları: dosya seçme, fotoğrafı küçültme / PDF'e çevirme, ekranda gösterme
#
# Gerekenler (bir kere):  pip install pillow pypdfium2
#  - pillow    : fotoğrafı küçültür ve PDF'e çevirip boyutları karşılaştırır
#  - pypdfium2 : PDF'in sayfalarını ekranda resim olarak gösterir
# Kurulu değilse uygulama çalışmaya devam eder, sadece o özellik kapanır.
import base64
import io
import os

import flet as ft
from veri import kanit_yolu

try:
    from PIL import Image, ImageOps
except ImportError:
    Image = None
    ImageOps = None

try:
    import pypdfium2 as pdfium
except ImportError:
    pdfium = None

RESIM_UZANTILARI = ("jpg", "jpeg", "png", "webp", "bmp")
IZINLI_UZANTILAR = list(RESIM_UZANTILARI) + ["pdf"]
EN_BUYUK_BOYUT = 15 * 1024 * 1024  # 15 MB
RESIM_KENAR = 1600  # fotoğrafın uzun kenarı en fazla bu kadar piksel olur
KALITE = 80


def boyut_yazi(n):
    if n < 1024:
        return f"{n} B"
    if n < 1024 * 1024:
        return f"{n / 1024:.0f} KB"
    return f"{n / 1024 / 1024:.1f} MB".replace(".", ",")


# ====================== HAZIRLAMA (dosya seçilince) ======================
def kanit_hazirla(ad, veri):
    """Seçilen dosyayı kontrol eder. Fotoğrafsa küçültür, PDF'e çevirip iki boyutu
    karşılaştırır ve küçük olanı seçer. Dönüş: {"ad","tur","uzanti","veri","boyut","not"}
    ya da hata varsa {"hata": "..."}."""
    if len(veri) > EN_BUYUK_BOYUT:
        return {"hata": f"Dosya çok büyük (en fazla {boyut_yazi(EN_BUYUK_BOYUT)})."}

    uzanti = ad.rsplit(".", 1)[-1].lower() if "." in ad else ""
    govde = os.path.splitext(ad)[0]

    # ---- PDF ----
    if uzanti == "pdf":
        if veri[:5] != b"%PDF-":
            return {"hata": "Geçerli bir PDF değil."}
        return {
            "ad": ad,
            "tur": "pdf",
            "uzanti": "pdf",
            "veri": veri,
            "boyut": len(veri),
            "not": f"PDF • {boyut_yazi(len(veri))}",
        }

    # ---- fotoğraf ----
    if uzanti not in RESIM_UZANTILARI:
        return {"hata": "Sadece fotoğraf (jpg, png, webp) veya PDF eklenebilir."}

    if Image is None:  # Pillow yok: olduğu gibi sakla
        return {
            "ad": ad,
            "tur": "foto",
            "uzanti": uzanti,
            "veri": veri,
            "boyut": len(veri),
            "not": f"Fotoğraf • {boyut_yazi(len(veri))} (küçültme/PDF için: pip install pillow)",
        }

    try:
        im = Image.open(io.BytesIO(veri))
        im = ImageOps.exif_transpose(im)  # telefon fotoğraflarının yönünü düzelt
        if im.mode in ("RGBA", "LA", "P"):  # saydam zemin -> beyaz
            im = im.convert("RGBA")
            zemin = Image.new("RGB", im.size, "white")
            zemin.paste(im, mask=im.split()[-1])
            im = zemin
        else:
            im = im.convert("RGB")
        im.thumbnail((RESIM_KENAR, RESIM_KENAR))

        jpg = io.BytesIO()
        im.save(jpg, "JPEG", quality=KALITE, optimize=True)
        pdf = io.BytesIO()
        im.save(pdf, "PDF", quality=KALITE, optimize=True, resolution=150.0)
    except Exception:
        return {"hata": "Fotoğraf okunamadı (bozuk ya da desteklenmeyen dosya)."}

    jpg_b, pdf_b = jpg.getvalue(), pdf.getvalue()
    # PDF'i ancak ekranda gösterebiliyorsak seçeriz (pypdfium2 kuruluysa)
    pdf_secildi = pdfium is not None and len(pdf_b) < len(jpg_b)
    karsilastirma = f"Fotoğraf {boyut_yazi(len(jpg_b))} • PDF {boyut_yazi(len(pdf_b))}"
    if pdf_secildi:
        return {
            "ad": govde + ".pdf",
            "tur": "pdf",
            "uzanti": "pdf",
            "veri": pdf_b,
            "boyut": len(pdf_b),
            "not": karsilastirma + " → PDF saklanacak (daha küçük)",
        }
    return {
        "ad": govde + ".jpg",
        "tur": "foto",
        "uzanti": "jpg",
        "veri": jpg_b,
        "boyut": len(jpg_b),
        "not": karsilastirma + " → fotoğraf saklanacak (daha küçük)"
        if len(jpg_b) <= len(pdf_b)
        else karsilastirma + " → fotoğraf saklanacak (PDF önizleme için: pip install pypdfium2)",
    }


# ====================== PDF ÖNİZLEME ======================
_ONIZLEME = {}  # dosya adı -> (sayfa resimleri, toplam sayfa)


def sayfa_resimleri(dosya, veri, en_cok=3):
    """PDF'in ilk sayfalarını JPEG baytları olarak döndürür: (liste, toplam_sayfa)."""
    if dosya in _ONIZLEME:
        return _ONIZLEME[dosya]
    sonuc = ([], 0)
    if pdfium is not None and Image is not None:
        try:
            pdf = pdfium.PdfDocument(veri)
            toplam = len(pdf)
            resimler = []
            for i in range(min(toplam, en_cok)):
                pil = pdf[i].render(scale=1.3).to_pil().convert("RGB")
                b = io.BytesIO()
                pil.save(b, "JPEG", quality=75)
                resimler.append(b.getvalue())
            pdf.close()
            sonuc = (resimler, toplam)
        except Exception:
            sonuc = ([], 0)
    _ONIZLEME[dosya] = sonuc
    return sonuc


# ====================== DOSYA SEÇİCİ ======================
async def dosya_sec():
    """Cihazdan fotoğraf / PDF seçtirir. [(ad, bayt), ...] döndürür (iptalse boş liste)."""
    secici = ft.FilePicker()
    ortak = dict(
        dialog_title="Kanıt seç (fotoğraf veya PDF)",
        file_type=ft.FilePickerFileType.CUSTOM,
        allowed_extensions=IZINLI_UZANTILAR,
        allow_multiple=True,
    )
    try:
        secilenler = await secici.pick_files(with_data=True, **ortak)
    except TypeError:  # bu Flet sürümünde with_data yok
        secilenler = await secici.pick_files(**ortak)

    sonuc = []
    for f in secilenler or []:
        veri = getattr(f, "bytes", None)
        if not veri and getattr(f, "path", None):
            with open(f.path, "rb") as dosya:
                veri = dosya.read()
        if not veri:
            raise RuntimeError("Dosyanın içeriği okunamadı.")
        sonuc.append((f.name, veri))
    return sonuc


# ====================== EKRANDA GÖSTERME ======================
def resim_kontrolu(veri, **kw):
    b64 = base64.b64encode(veri).decode()
    try:
        return ft.Image(src_base64=b64, **kw)  # eski Flet
    except TypeError:
        return ft.Image(src=b64, **kw)  # yeni Flet


def kanit_goster(t, kayit):
    """Kayıtlı bir kanıtı (fotoğraf ya da PDF) gösteren kutu."""
    foto = kayit["tur"] == "foto"
    ust = ft.Row(
        spacing=8,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            ft.Icon(
                ft.Icons.IMAGE if foto else ft.Icons.PICTURE_AS_PDF,
                color=t["vurgu"],
                size=20,
            ),
            ft.Text(kayit["ad"], size=14, color=t["yazi"], expand=True),
            ft.Text(boyut_yazi(kayit["boyut"]), size=12, color=t["yazi_soluk"]),
        ],
    )
    try:
        with open(kanit_yolu(kayit), "rb") as f:
            veri = f.read()
    except OSError:
        return ft.Column(
            spacing=6,
            controls=[ust, ft.Text("Dosya bulunamadı.", size=12, color="#EF4444")],
        )

    if foto:
        govde = [resim_kontrolu(veri, border_radius=12)]
    else:
        resimler, toplam = sayfa_resimleri(kayit["dosya"], veri)
        if resimler:
            govde = [resim_kontrolu(b, border_radius=12) for b in resimler]
            if toplam > len(resimler):
                govde.append(
                    ft.Text(
                        f"PDF {toplam} sayfa, ilk {len(resimler)} sayfa gösteriliyor.",
                        size=12,
                        color=t["yazi_soluk"],
                    )
                )
        else:
            govde = [
                ft.Text(
                    "PDF önizlemesi için: pip install pypdfium2 pillow",
                    size=12,
                    color=t["yazi_soluk"],
                )
            ]
    return ft.Container(
        bgcolor=t["bg"],
        border_radius=16,
        padding=10,
        content=ft.Column(spacing=8, controls=[ust] + govde),
    )
