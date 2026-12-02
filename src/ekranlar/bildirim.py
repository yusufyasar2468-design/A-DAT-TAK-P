# Bildirim penceresi: ortada beyaz kart, arkası bulanık, zil yerinde beyaz daire
import flet as ft
from tema import MOR_GOLGE
from veri import BILDIRIMLER


def bildirim_katmanlari(t, app):
    page, durum = app.page, app.durum
    yukseklik = (page.height or 760) * 0.6
    genislik = min(page.width or 430, 430) * 0.86
    beyaz = t["kart"] if durum["koyu"] else "#FFFFFF"

    if BILDIRIMLER:
        satirlar = [
            ft.Row(
                controls=[
                    ft.Icon(ft.Icons.WARNING_AMBER, color="#F59E0B", size=20),
                    ft.Text(b, color=t["yazi"], size=14, expand=True),
                ]
            )
            for b in BILDIRIMLER
        ]
    else:
        satirlar = [
            ft.Container(
                expand=True,
                alignment=ft.Alignment(0, 0),
                content=ft.Column(
                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Icon(
                            ft.Icons.NOTIFICATIONS_NONE, size=48, color=t["yazi_soluk"]
                        ),
                        ft.Text("Yeni bildirim yok.", color=t["yazi_soluk"]),
                    ],
                ),
            )
        ]

    pencere = ft.Container(
        width=genislik,
        height=yukseklik,
        bgcolor=beyaz,
        border_radius=30,
        padding=20,
        shadow=MOR_GOLGE,
        on_click=lambda e: None,
        content=ft.Column(
            spacing=12,
            controls=[
                ft.Text(
                    "Bildirimler", size=22, weight=ft.FontWeight.BOLD, color=t["yazi"]
                ),
                ft.Divider(color=t["yazi_soluk"], height=1),
                ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, controls=satirlar),
            ],
        ),
    )

    arka_plan = ft.Container(
        left=0,
        top=0,
        right=0,
        bottom=0,
        blur=ft.Blur(12, 12),
        bgcolor="#55000000",
        alignment=ft.Alignment(0, 0),
        on_click=app.bildirim_ac_kapa,
        content=pencere,
    )

    zil_dairesi = ft.Container(
        right=28,
        top=28,
        width=48,
        height=48,
        shape=ft.BoxShape.CIRCLE,
        bgcolor=beyaz,
        shadow=MOR_GOLGE,
        alignment=ft.Alignment(0, 0),
        on_click=app.bildirim_ac_kapa,
        content=ft.Icon(ft.Icons.NOTIFICATIONS, color=t["vurgu"], size=24),
    )
    return [arka_plan, zil_dairesi]