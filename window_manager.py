
from pathlib import Path
import sys
import flet as ft


# ============================================================
# APPITCRAT WINDOW MANAGER
# Version: 1.1.0
# Build: 0.36.0
# ============================================================

APP_NAME = "Appitcrat"
APP_VERSION = "1.1.0"
BUILD_NUMBER = "0.36.0"

BG = "#090E0B"
BAR = "#0D130F"
PANEL = "#141D17"
HOVER = "#202D23"
GREEN = "#B7FF35"
TEXT = "#F0F5EF"
MUTED = "#829087"
RED = "#FF5C64"


# ============================================================
# RESOURCE PATH
# ============================================================

def resource_path(relative_path: str) -> Path:
    """Find resources in development and packaged applications."""

    if getattr(sys, "frozen", False):
        base = Path(
            getattr(
                sys,
                "_MEIPASS",
                Path(sys.executable).resolve().parent
            )
        )
    else:
        base = Path(__file__).resolve().parent

    return base / relative_path


# ============================================================
# WINDOW MANAGER
# ============================================================

class WindowManager:

    def __init__(self, page: ft.Page):
        self.page = page
        self.window = page.window

        self.maximized = False
        self._title_bar = None
        self._maximize_button = None

    # --------------------------------------------------------
    # CONFIGURE WINDOW
    # --------------------------------------------------------

    def configure(self):
        window = self.window

        # Custom window frame
        window.title_bar_hidden = True
        window.title_bar_buttons_hidden = True
        window.frameless = True

        # Window behavior
        window.resizable = True
        window.maximizable = True
        window.minimizable = True

        # Initial dimensions
        window.width = 1440
        window.height = 900

        # Minimum dimensions
        window.min_width = 1080
        window.min_height = 680

        # Application title
        window.title = f"{APP_NAME} - Application Build Studio"

        # Application icon
        icon_path = resource_path("assets/logo.ico")

        if icon_path.exists():
            window.icon = str(icon_path)

        # Page appearance
        self.page.bgcolor = BG
        self.page.padding = 0
        self.page.spacing = 0

        self.page.update()

    # --------------------------------------------------------
    # MINIMIZE
    # --------------------------------------------------------

    def minimize(self, e=None):
        self.window.minimized = True

    # --------------------------------------------------------
    # MAXIMIZE / RESTORE
    # --------------------------------------------------------

    def maximize(self, e=None):
        try:
            self.maximized = not self.maximized
            self.window.maximized = self.maximized

            self._update_maximize_icon()

            self.page.update()

        except Exception as error:
            print(f"[WindowManager] Maximize error: {error}")

    def _update_maximize_icon(self):
        if self._maximize_button is None:
            return

        if self.maximized:
            self._maximize_button.content.icon = ft.Icons.FULLSCREEN_EXIT
            self._maximize_button.tooltip = "Restore"
        else:
            self._maximize_button.content.icon = ft.Icons.CROP_SQUARE
            self._maximize_button.tooltip = "Maximize"

    # --------------------------------------------------------
    # CLOSE
    # --------------------------------------------------------

    async def close(self, e=None):
        try:
            await self.window.close()
        except Exception as error:
            print(f"[WindowManager] Close error: {error}")

    # --------------------------------------------------------
    # LOGO
    # --------------------------------------------------------

    def logo(self):

        logo_path = resource_path("assets/logo.png")

        if logo_path.exists():
            logo_content = ft.Image(
                src=str(logo_path),
                width=28,
                height=28,
                fit=ft.BoxFit.CONTAIN,
            )
        else:
            logo_content = ft.Text(
                "A",
                size=21,
                weight=ft.FontWeight.BOLD,
                color=BG,
            )

        return ft.Container(
            width=36,
            height=36,
            padding=3,
            border_radius=9,
            bgcolor="#17231A" if logo_path.exists() else GREEN,
            alignment=ft.Alignment.CENTER,
            content=logo_content,
        )

    # --------------------------------------------------------
    # BRAND
    # --------------------------------------------------------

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

    # --------------------------------------------------------
    # ENVIRONMENT BADGE
    # --------------------------------------------------------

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

    # --------------------------------------------------------
    # WINDOW CONTROL BUTTON
    # --------------------------------------------------------

    def window_button(
        self,
        icon,
        callback,
        color=TEXT,
        bg=PANEL,
        tooltip="",
    ):

        return ft.Container(
            width=40,
            height=34,
            border_radius=8,
            bgcolor=bg,
            alignment=ft.Alignment.CENTER,
            ink=True,
            tooltip=tooltip,
            on_click=callback,
            content=ft.Icon(
                icon=icon,
                size=16,
                color=color,
            ),
        )

    # --------------------------------------------------------
    # WINDOW CONTROLS
    # --------------------------------------------------------

    def window_controls(self):

        minimize_button = self.window_button(
            ft.Icons.REMOVE,
            self.minimize,
            tooltip="Minimize",
        )

        self._maximize_button = self.window_button(
            ft.Icons.CROP_SQUARE,
            self.maximize,
            tooltip="Maximize",
        )

        close_button = self.window_button(
            ft.Icons.CLOSE,
            self.close,
            color="#FFFFFF",
            bg="#57272A",
            tooltip="Close",
        )

        return ft.Row(
            spacing=5,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                minimize_button,
                self._maximize_button,
                close_button,
            ],
        )

    # --------------------------------------------------------
    # TITLE BAR
    # --------------------------------------------------------

    def title_bar(self):

        drag_area = ft.WindowDragArea(
            expand=True,
            maximizable=True,
            content=ft.Container(
                height=56,
                padding=ft.Padding.symmetric(
                    horizontal=16,
                ),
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

        controls = self.window_controls()

        self._title_bar = ft.Container(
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

        return self._title_bar

    # --------------------------------------------------------
    # WINDOW STATE
    # --------------------------------------------------------

    def is_maximized(self):
        return self.maximized

    def set_maximized(self, value: bool):
        self.maximized = bool(value)
        self.window.maximized = self.maximized
        self._update_maximize_icon()
        self.page.update()

    # --------------------------------------------------------
    # CLEANUP / REBUILD
    # --------------------------------------------------------

    def refresh(self):
        self._update_maximize_icon()
        self.page.update()
