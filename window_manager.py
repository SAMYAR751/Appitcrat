
from pathlib import Path
import sys
import flet as ft


APP_NAME = "Appitcrat"
APP_VERSION = "1.0.0"
BUILD_NUMBER = "0.25.0"

BG = "#090E0B"
BAR = "#0D130F"
PANEL = "#141D17"
HOVER = "#202D23"
GREEN = "#B7FF35"
TEXT = "#F0F5EF"
MUTED = "#829087"
RED = "#FF5C64"


def resource_path(relative_path: str) -> Path:
    """Find resources in development and packaged EXE."""
    if getattr(sys, "frozen", False):
        base = Path(sys._MEIPASS)
    else:
        base = Path(__file__).resolve().parent

    return base / relative_path


class WindowManager:

    def __init__(self, page: ft.Page):
        self.page = page

    def configure(self):
        window = self.page.window

        window.title_bar_hidden = True
        window.title_bar_buttons_hidden = True
        window.frameless = True

        window.resizable = True
        window.maximizable = True
        window.minimizable = True

        window.min_width = 1080
        window.min_height = 680

        icon_path = resource_path("assets/logo.ico")

        if icon_path.exists():
            window.icon = str(icon_path)

        self.page.update()

    def minimize(self, e):
        self.page.window.minimized = True
        self.page.update()

    def maximize(self, e):
        self.page.window.maximized = not self.page.window.maximized
        self.page.update()

    async def close(self, e):
        await self.page.window.close()

    def logo(self):
        logo_path = resource_path("assets/logo.png")

        if logo_path.exists():
            return ft.Container(
                width=34,
                height=34,
                padding=3,
                border_radius=9,
                bgcolor="#17231A",
                alignment=ft.Alignment.CENTER,
                content=ft.Image(
                    src="logo.png",
                    width=28,
                    height=28,
                    fit=ft.BoxFit.CONTAIN,
                ),
            )

        return ft.Container(
            width=34,
            height=34,
            border_radius=9,
            bgcolor=GREEN,
            alignment=ft.Alignment.CENTER,
            content=ft.Text(
                "A",
                size=21,
                weight=ft.FontWeight.BOLD,
                color=BG,
            ),
        )

    def brand(self):
        return ft.Row(
            spacing=10,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                self.logo(),
                ft.Column(
                    spacing=1,
                    controls=[
                        ft.Row(
                            spacing=0,
                            controls=[
                                ft.Text(
                                    "APPIT",
                                    size=14,
                                    weight=ft.FontWeight.BOLD,
                                    color=TEXT,
                                ),
                                ft.Text(
                                    "CRAT",
                                    size=14,
                                    weight=ft.FontWeight.BOLD,
                                    color=GREEN,
                                ),
                            ],
                        ),
                        ft.Text(
                            "APPLICATION BUILD STUDIO",
                            size=8,
                            color=MUTED,
                            weight=ft.FontWeight.BOLD,
                        ),
                    ],
                ),
            ],
        )

    def environment_badge(self):
        return ft.Container(
            padding=ft.Padding.symmetric(
                horizontal=12,
                vertical=7,
            ),
            border_radius=20,
            bgcolor="#17231A",
            content=ft.Row(
                spacing=7,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Container(
                        width=7,
                        height=7,
                        border_radius=10,
                        bgcolor=GREEN,
                    ),
                    ft.Text(
                        "BUILD ENVIRONMENT",
                        size=9,
                        color=GREEN,
                        weight=ft.FontWeight.BOLD,
                    ),
                ],
            ),
        )

    def window_button(self, icon, callback, color=TEXT, bg=PANEL):
        return ft.Container(
            width=39,
            height=33,
            border_radius=8,
            bgcolor=bg,
            alignment=ft.Alignment.CENTER,
            ink=True,
            tooltip=str(icon),
            on_click=callback,
            content=ft.Icon(
                icon=icon,
                size=16,
                color=color,
            ),
        )

    def title_bar(self):
        drag_area = ft.WindowDragArea(
            expand=True,
            maximizable=True,
            content=ft.Container(
                height=54,
                padding=ft.Padding.symmetric(horizontal=16),
                content=ft.Row(
                    spacing=13,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        self.brand(),

                        ft.Container(
                            width=1,
                            height=25,
                            bgcolor="#29362D",
                        ),

                        self.environment_badge(),

                        ft.Container(expand=True),

                        ft.Text(
                            "v" + APP_VERSION,
                            size=10,
                            color=MUTED,
                        ),

                        ft.Container(
                            padding=ft.Padding.symmetric(
                                horizontal=9,
                                vertical=5,
                            ),
                            border_radius=6,
                            bgcolor="#17231A",
                            content=ft.Text(
                                "BUILD " + BUILD_NUMBER,
                                size=9,
                                color=GREEN,
                                weight=ft.FontWeight.BOLD,
                            ),
                        ),
                    ],
                ),
            ),
        )

        controls = ft.Row(
            spacing=5,
            controls=[
                self.window_button(
                    ft.Icons.REMOVE,
                    self.minimize,
                ),
                self.window_button(
                    ft.Icons.CROP_SQUARE,
                    self.maximize,
                ),
                self.window_button(
                    ft.Icons.CLOSE,
                    self.close,
                    color="#FFFFFF",
                    bg="#57272A",
                ),
            ],
        )

        return ft.Container(
            bgcolor=BAR,
            content=ft.Column(
                spacing=0,
                controls=[
                    ft.Row(
                        spacing=0,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            drag_area,
                            ft.Container(
                                padding=ft.Padding.only(
                                    right=10,
                                ),
                                content=controls,
                            ),
                        ],
                    ),

                    ft.Container(
                        height=2,
                        bgcolor=GREEN,
                    ),
                ],
            ),
        )
