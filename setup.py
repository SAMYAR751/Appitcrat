
from __future__ import annotations

import asyncio
import os
import shutil
import subprocess
import sys
from pathlib import Path

import flet as ft
from window_manager import WindowManager


# =====================================================
# APP INFORMATION
# =====================================================

APP_NAME = "Appitcrat"
APP_VERSION = "1.0.0"
BUILD_NUMBER = "0.25.0"

ROOT = Path(__file__).resolve().parent

# در حالت توسعه، فایل‌ها از dist خوانده می‌شوند.
# در نسخه EXE نصب‌کننده، فایل‌ها از payload خوانده می‌شوند.
if getattr(sys, "frozen", False):
    PAYLOAD = Path(sys._MEIPASS) / "payload"
else:
    PAYLOAD = ROOT / "dist"


# =====================================================
# THEME
# =====================================================

BG = "#090E0B"
PANEL = "#111A14"
PANEL2 = "#17231A"
GREEN = "#B7FF35"
TEXT = "#F0F5EF"
MUTED = "#829087"
BORDER = "#26362A"
RED = "#FF5C64"


# =====================================================
# INSTALLER
# =====================================================

class AppitcratSetup:

    def __init__(self, page: ft.Page):

        self.page = page

        # Window Manager
        self.window_manager = WindowManager(page)
        self.window_manager.configure()

        # Window settings
        self.page.title = "Appitcrat Setup"
        self.page.bgcolor = BG
        self.page.padding = 0
        self.page.spacing = 0
        self.page.theme_mode = ft.ThemeMode.DARK

        self.page.window.width = 1100
        self.page.window.height = 720

        # Installer state
        self.step = 0
        self.installing = False

        self.install_path = (
            Path(os.environ.get("LOCALAPPDATA", str(Path.home())))
            / "Programs"
            / APP_NAME
        )

        self.desktop_shortcut = True
        self.launch_after = True

        # Progress
        self.progress = ft.ProgressBar(
            value=0,
            color=GREEN,
            bgcolor=PANEL2,
            height=8,
        )

        self.progress_label = ft.Text(
            "Preparing installation...",
            color=MUTED,
            size=12,
        )

        self.percent_label = ft.Text(
            "0%",
            color=GREEN,
            size=15,
            weight=ft.FontWeight.BOLD,
        )

        # Installation path
        self.path_field = ft.TextField(
            value=str(self.install_path),
            read_only=True,
            expand=True,
            bgcolor=PANEL2,
            color=TEXT,
            border_color=BORDER,
            focused_border_color=GREEN,
            text_size=13,
        )

        # Inline message (instead of SnackBar)
        self.message = ft.Text(
            "",
            size=12,
            color=RED,
        )

        self.message_container = ft.Container(
            content=self.message,
            padding=ft.Padding.symmetric(
                horizontal=20,
                vertical=8,
            ),
            bgcolor=BG,
        )

        # Main body
        self.body = ft.Column(
            expand=True,
            spacing=0,
            scroll=ft.ScrollMode.AUTO,
        )

        # Root
        self.root = ft.Column(
            controls=[
                self.window_manager.title_bar(),
                self.body,
                self.message_container,
            ],
            spacing=0,
            expand=True,
        )

        self.page.add(self.root)
        self.render()

    # =================================================
    # UI HELPERS
    # =================================================

    def text(
        self,
        value,
        size=13,
        color=TEXT,
        bold=False,
    ):
        return ft.Text(
            value,
            size=size,
            color=color,
            weight=(
                ft.FontWeight.BOLD
                if bold
                else ft.FontWeight.NORMAL
            ),
        )

    def button(
        self,
        label,
        callback,
        primary=False,
        disabled=False,
    ):
        return ft.Container(
            content=ft.Text(
                label,
                color=BG if primary else TEXT,
                weight=ft.FontWeight.BOLD,
                size=13,
            ),
            padding=ft.Padding.symmetric(
                horizontal=27,
                vertical=14,
            ),
            bgcolor=GREEN if primary else PANEL2,
            border_radius=10,
            alignment=ft.Alignment.CENTER,
            ink=True,
            on_click=callback if not disabled else None,
            opacity=0.5 if disabled else 1,
        )

    def card(self, content):
        return ft.Container(
            content=content,
            padding=22,
            bgcolor=PANEL,
            border_radius=14,
            width=float("inf"),
        )

    def heading(self, title, description):
        return ft.Column(
            controls=[
                self.text(title, 25, TEXT, True),
                self.text(description, 13, MUTED),
            ],
            spacing=9,
        )

    def show_message(self, message, color=RED):
        self.message.value = str(message)
        self.message.color = color
        self.page.update()

    def clear_message(self):
        self.message.value = ""

    # =================================================
    # RENDER
    # =================================================

    def render(self):

        self.body.controls.clear()

        if self.step == 0:
            self.show_welcome()

        elif self.step == 1:
            self.show_location()

        elif self.step == 2:
            self.show_installation()

        elif self.step == 3:
            self.show_complete()

        self.page.update()

    def shell(self, content):

        self.body.controls = [
            ft.Container(
                content=content,
                padding=35,
                expand=True,
            )
        ]

    # =================================================
    # STEP 1 - WELCOME
    # =================================================

    def show_welcome(self):

        content = ft.Column(
            controls=[
                ft.Container(height=25),

                self.text(
                    "WELCOME TO",
                    12,
                    GREEN,
                    True,
                ),

                self.text(
                    "Appitcrat Setup",
                    34,
                    TEXT,
                    True,
                ),

                self.text(
                    "Your development workspace starts here.",
                    15,
                    MUTED,
                ),

                ft.Container(height=25),

                self.card(
                    ft.Column(
                        controls=[
                            self.text(
                                "APPITCRAT",
                                12,
                                GREEN,
                                True,
                            ),

                            self.text(
                                "A powerful application development environment.",
                                16,
                                TEXT,
                                True,
                            ),

                            self.text(
                                "Create projects, design interfaces, edit code "
                                "and prepare your applications for distribution.",
                                12,
                                MUTED,
                            ),

                            ft.Divider(color=BORDER),

                            self.text(
                                f"Version: {APP_VERSION}",
                                12,
                                TEXT,
                            ),

                            self.text(
                                f"Build: {BUILD_NUMBER}",
                                12,
                                MUTED,
                            ),

                            self.text(
                                "Publisher: BoxZero",
                                12,
                                MUTED,
                            ),
                        ],
                        spacing=12,
                    )
                ),

                ft.Container(height=20),

                self.text(
                    "Click Next to configure your installation.",
                    12,
                    MUTED,
                ),

                ft.Container(expand=True),

                ft.Row(
                    controls=[
                        ft.Container(expand=True),

                        self.button(
                            "Next  →",
                            self.next_step,
                            primary=True,
                        ),
                    ]
                ),
            ],
            expand=True,
            spacing=8,
        )

        self.shell(content)

    # =================================================
    # STEP 2 - LOCATION
    # =================================================

    def browse_location(self, e):

        import tkinter as tk
        from tkinter import filedialog

        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)

        selected = filedialog.askdirectory(
            title="Select Appitcrat Installation Folder",
            initialdir=str(self.install_path.parent),
        )

        root.destroy()

        if selected:

            self.install_path = Path(selected) / APP_NAME

            self.path_field.value = str(self.install_path)

            self.clear_message()
            self.page.update()

    def show_location(self):

        self.path_field.value = str(self.install_path)

        content = ft.Column(
            controls=[
                ft.Container(height=20),

                self.heading(
                    "Installation Location",
                    "Choose where you want to install Appitcrat.",
                ),

                ft.Container(height=25),

                self.card(
                    ft.Column(
                        controls=[
                            self.text(
                                "DESTINATION FOLDER",
                                11,
                                GREEN,
                                True,
                            ),

                            ft.Row(
                                controls=[
                                    self.path_field,

                                    self.button(
                                        "Browse",
                                        self.browse_location,
                                    ),
                                ],
                                spacing=10,
                            ),

                            self.text(
                                "The installer will copy the complete "
                                "application package to this folder.",
                                11,
                                MUTED,
                            ),
                        ],
                        spacing=15,
                    )
                ),

                ft.Container(height=20),

                self.card(
                    ft.Column(
                        controls=[
                            self.text(
                                "ADDITIONAL OPTIONS",
                                11,
                                GREEN,
                                True,
                            ),

                            ft.Checkbox(
                                label="Create a desktop shortcut",
                                value=self.desktop_shortcut,
                                active_color=GREEN,
                                check_color=BG,
                                on_change=lambda e: setattr(
                                    self,
                                    "desktop_shortcut",
                                    e.control.value,
                                ),
                            ),

                            ft.Checkbox(
                                label="Launch Appitcrat after installation",
                                value=self.launch_after,
                                active_color=GREEN,
                                check_color=BG,
                                on_change=lambda e: setattr(
                                    self,
                                    "launch_after",
                                    e.control.value,
                                ),
                            ),
                        ],
                        spacing=10,
                    )
                ),

                ft.Container(expand=True),

                ft.Row(
                    controls=[
                        self.button(
                            "← Back",
                            self.previous_step,
                        ),

                        ft.Container(expand=True),

                        self.button(
                            "Install  →",
                            self.start_install,
                            primary=True,
                        ),
                    ]
                ),
            ],
            expand=True,
            spacing=8,
        )

        self.shell(content)

    # =================================================
    # STEP 3 - INSTALLATION
    # =================================================

    def show_installation(self):

        content = ft.Column(
            controls=[
                ft.Container(height=35),

                self.text(
                    "Installing Appitcrat",
                    26,
                    TEXT,
                    True,
                ),

                self.text(
                    "Please wait while the application files are copied.",
                    13,
                    MUTED,
                ),

                ft.Container(height=45),

                self.card(
                    ft.Column(
                        controls=[
                            ft.Row(
                                controls=[
                                    self.text(
                                        "INSTALLATION PROGRESS",
                                        11,
                                        GREEN,
                                        True,
                                    ),

                                    ft.Container(expand=True),

                                    self.percent_label,
                                ]
                            ),

                            self.progress,

                            self.progress_label,

                            ft.Divider(color=BORDER),

                            self.text(
                                f"Destination: {self.install_path}",
                                11,
                                MUTED,
                            ),
                        ],
                        spacing=16,
                    )
                ),

                ft.Container(expand=True),

                self.text(
                    "Do not close the installer while installation is running.",
                    11,
                    MUTED,
                ),
            ],
            expand=True,
            spacing=10,
        )

        self.shell(content)

    async def start_install(self, e):

        if self.installing:
            return

        # Check payload
        if not (PAYLOAD / "Appitcrat.exe").is_file():

            self.show_message(
                f"Appitcrat.exe was not found. Checked folder: {PAYLOAD}"
            )

            return

        # Check installation directory
        if self.install_path.exists():

            if any(self.install_path.iterdir()):

                self.show_message(
                    "The selected folder is not empty. Choose an empty folder."
                )

                return

        self.clear_message()

        self.installing = True
        self.step = 2

        self.progress.value = 0
        self.percent_label.value = "0%"
        self.progress_label.value = "Preparing installation..."

        self.render()

        try:

            await self.perform_install()

        except Exception as error:

            self.installing = False

            self.step = 1
            self.render()

            self.show_message(
                f"Installation failed: {error}"
            )

    async def perform_install(self):

        files = [
            item
            for item in PAYLOAD.rglob("*")
            if item.is_file()
        ]

        if not files:
            raise RuntimeError("The dist folder is empty.")

        total = len(files)

        self.install_path.mkdir(
            parents=True,
            exist_ok=True,
        )

        for index, source in enumerate(files, start=1):

            relative = source.relative_to(PAYLOAD)
            destination = self.install_path / relative

            destination.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            shutil.copy2(source, destination)

            percentage = index / total

            self.progress.value = percentage
            self.percent_label.value = f"{int(percentage * 100)}%"
            self.progress_label.value = f"Installing: {relative}"

            self.page.update()

            await asyncio.sleep(0.001)

        installed_exe = self.install_path / "Appitcrat.exe"

        if not installed_exe.is_file():
            raise RuntimeError("Appitcrat.exe was not installed.")

        # Start Menu shortcut
        start_menu = (
            Path(os.environ["APPDATA"])
            / "Microsoft"
            / "Windows"
            / "Start Menu"
            / "Programs"
        )

        self.create_shortcut(
            installed_exe,
            start_menu / "Appitcrat.lnk",
        )

        # Desktop shortcut
        if self.desktop_shortcut:

            desktop = Path.home() / "Desktop"

            self.create_shortcut(
                installed_exe,
                desktop / "Appitcrat.lnk",
            )

        # Uninstaller
        self.create_uninstaller()

        self.installing = False
        self.step = 3

        self.render()

    # =================================================
    # SHORTCUTS
    # =================================================

    def create_shortcut(self, target, shortcut):

        shortcut.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        def quote(value):
            return "'" + str(value).replace("'", "''") + "'"

        script = (
            "$ws = New-Object -ComObject WScript.Shell; "
            f"$s = $ws.CreateShortcut({quote(shortcut)}); "
            f"$s.TargetPath = {quote(target)}; "
            f"$s.WorkingDirectory = {quote(target.parent)}; "
            "$s.Save()"
        )

        subprocess.run(
            [
                "powershell",
                "-NoProfile",
                "-ExecutionPolicy",
                "Bypass",
                "-Command",
                script,
            ],
            check=True,
            creationflags=getattr(
                subprocess,
                "CREATE_NO_WINDOW",
                0,
            ),
        )

    # =================================================
    # UNINSTALLER
    # =================================================

    def create_uninstaller(self):

        uninstall_script = self.install_path / "uninstall.bat"

        install_path_for_bat = str(self.install_path).replace('"', "")

        content = f"""@echo off
title Appitcrat Uninstaller

echo Removing Appitcrat...
timeout /t 2 /nobreak >nul

reg delete "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\Appitcrat" /f >nul 2>&1

del "%USERPROFILE%\\Desktop\\Appitcrat.lnk" >nul 2>&1
del "%APPDATA%\\Microsoft\\Windows\\Start Menu\\Programs\\Appitcrat.lnk" >nul 2>&1

cd /d "%TEMP%"
rmdir /s /q "{install_path_for_bat}"
"""

        uninstall_script.write_text(
            content,
            encoding="utf-8",
        )

        import winreg

        key_path = (
            r"Software\Microsoft\Windows\CurrentVersion"
            r"\Uninstall\Appitcrat"
        )

        with winreg.CreateKey(
            winreg.HKEY_CURRENT_USER,
            key_path,
        ) as key:

            winreg.SetValueEx(
                key,
                "DisplayName",
                0,
                winreg.REG_SZ,
                APP_NAME,
            )

            winreg.SetValueEx(
                key,
                "DisplayVersion",
                0,
                winreg.REG_SZ,
                APP_VERSION,
            )

            winreg.SetValueEx(
                key,
                "Publisher",
                0,
                winreg.REG_SZ,
                "BoxZero",
            )

            winreg.SetValueEx(
                key,
                "InstallLocation",
                0,
                winreg.REG_SZ,
                str(self.install_path),
            )

            winreg.SetValueEx(
                key,
                "UninstallString",
                0,
                winreg.REG_SZ,
                f'"{uninstall_script}"',
            )

    # =================================================
    # STEP 4 - COMPLETE
    # =================================================

    def show_complete(self):

        content = ft.Column(
            controls=[
                ft.Container(height=50),

                self.text(
                    "✓",
                    65,
                    GREEN,
                    True,
                ),

                self.text(
                    "Installation Complete!",
                    27,
                    TEXT,
                    True,
                ),

                self.text(
                    "Appitcrat has been installed successfully.",
                    13,
                    MUTED,
                ),

                ft.Container(height=25),

                self.card(
                    ft.Column(
                        controls=[
                            self.text(
                                "INSTALLED VERSION",
                                10,
                                GREEN,
                                True,
                            ),

                            self.text(
                                f"Appitcrat {APP_VERSION}",
                                17,
                                TEXT,
                                True,
                            ),

                            self.text(
                                str(self.install_path),
                                11,
                                MUTED,
                            ),
                        ],
                        spacing=10,
                    )
                ),

                ft.Container(expand=True),

                ft.Row(
                    controls=[
                        ft.Container(expand=True),

                        self.button(
                            "Finish",
                            self.finish,
                            primary=True,
                        ),
                    ]
                ),
            ],
            expand=True,
            spacing=10,
        )

        self.shell(content)

    def finish(self, e):

        if self.launch_after:

            exe = self.install_path / "Appitcrat.exe"

            try:

                subprocess.Popen(
                    [str(exe)],
                    cwd=str(self.install_path),
                )

            except Exception as error:

                self.show_message(
                    f"Could not launch Appitcrat: {error}"
                )

                return

        self.page.window.close()

    # =================================================
    # NAVIGATION
    # =================================================

    def next_step(self, e):

        self.clear_message()

        self.step = 1
        self.render()

    def previous_step(self, e):

        if not self.installing:

            self.clear_message()

            self.step = 0
            self.render()


# =====================================================
# FLET ENTRY POINT
# =====================================================

def main(page: ft.Page):

    AppitcratSetup(page)


if __name__ == "__main__":

    ft.run(main)
