# "Beni hatırla": oturum anahtarını tarayıcıda saklar / okur / siler.
# Flet sürümüne göre uygun yolu dener (yeni: SharedPreferences, eski: client_storage).
# Saklanamazsa uygulama çalışmaya devam eder, sadece hatırlama olmaz.
import asyncio

import flet as ft

ANAHTAR = "aidat_oturum"
ZAMAN_ASIMI = 3  # saniye: depo cevap vermezse giriş ekranını bekletme


async def _al(page):
    try:
        return await ft.SharedPreferences().get(ANAHTAR)
    except Exception:
        pass
    sonuc = page.client_storage.get(ANAHTAR)
    if hasattr(sonuc, "__await__"):
        sonuc = await sonuc
    return sonuc


async def _yaz(page, token):
    try:
        await ft.SharedPreferences().set(ANAHTAR, token)
        return
    except Exception:
        pass
    sonuc = page.client_storage.set(ANAHTAR, token)
    if hasattr(sonuc, "__await__"):
        await sonuc


async def _sil(page):
    try:
        await ft.SharedPreferences().remove(ANAHTAR)
        return
    except Exception:
        pass
    sonuc = page.client_storage.remove(ANAHTAR)
    if hasattr(sonuc, "__await__"):
        await sonuc


async def oku(page):
    """Kayıtlı oturum anahtarı (yoksa / okunamazsa None)."""
    try:
        return await asyncio.wait_for(_al(page), ZAMAN_ASIMI)
    except Exception:
        return None


async def kaydet(page, token):
    """Anahtarı saklar. Başarılıysa True."""
    try:
        await asyncio.wait_for(_yaz(page, token), ZAMAN_ASIMI)
        return True
    except Exception:
        return False


async def sil(page):
    try:
        await asyncio.wait_for(_sil(page), ZAMAN_ASIMI)
        return True
    except Exception:
        return False
