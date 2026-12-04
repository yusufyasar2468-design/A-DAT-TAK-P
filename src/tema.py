import flet as ft

ACIK = {
    "bg": "#E9E6F5",
    "kart": "#F6F4FC",
    "yazi": "#1B1B2F",
    "yazi_soluk": "#6B6880",
    "vurgu": "#5B21B6",
    "ust": "#4C1D95",
    "basari_kart": "#C9C3EE",
    "alt_bar": "#F6F4FC",
    "anahtar_kapali": "#D5D0EA",  # aç/kapa anahtarının kapalıyken arka rengi
}
KOYU = {
    "bg": "#12101C",
    "kart": "#1E1B2E",
    "yazi": "#F2F0FA",
    "yazi_soluk": "#A19EB8",
    "vurgu": "#A78BFA",
    "ust": "#2E1065",
    "basari_kart": "#3B2F6B",
    "alt_bar": "#1A1727",
    "anahtar_kapali": "#322D4A",  # aç/kapa anahtarının kapalıyken arka rengi
}

# Kartlarda gölge yok (düz görünüm). Gölge istersen None yerine eski BoxShadow'u yaz.
GOLGE = None
MOR_GOLGE = ft.BoxShadow(
    spread_radius=2,
    blur_radius=50,
    color="#996D28D9",
    offset=ft.Offset(0, 14),
)