
from __future__ import annotations

import json
import os
import re
import sys
import shutil
import subprocess
import threading
from datetime import datetime
from pathlib import Path
from copy import deepcopy

import flet as ft

from window_manager import WindowManager


# ============================================================
# APPITCRAT
# VERSION 1.1.0
# BUILD 0.36.0
# ============================================================

APP_NAME = "Appitcrat"
APP_VERSION = "1.1.0"
BUILD_NUMBER = "0.36.0"

BG = "#090E0B"
BAR = "#0D130F"
PANEL = "#141D17"
PANEL2 = "#19241C"
HOVER = "#202D23"
GREEN = "#B7FF35"
TEXT = "#F0F5EF"
MUTED = "#829087"
RED = "#FF5C64"

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
PROJECTS_DIR = ROOT / "Projects"
SETTINGS_FILE = DATA_DIR / "settings.json"

for folder in (DATA_DIR, PROJECTS_DIR):
    folder.mkdir(parents=True, exist_ok=True)


# ============================================================
# UTILITIES
# ============================================================

def safe_name(value: str) -> str:
    value = re.sub(r'[<>:"/\\|?*]', "", value)
    value = re.sub(r"\s+", "_", value.strip())
    return value or "NewProject"


def load_json(path: Path, default):
    try:
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        pass
    return default


def save_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=4),
        encoding="utf-8",
    )


# ============================================================
# COMPONENT TEMPLATES
# ============================================================

COMPONENTS = {
    "Text": {
        "type": "Text",
        "name": "Text",
        "content": "Hello World",
        "width": 220,
        "height": 45,
        "color": TEXT,
        "bgcolor": "transparent",
        "font_size": 18,
        "bold": False,
        "visible": True,
        "padding": 8,
        "radius": 0,
    },
    "Button": {
        "type": "Button",
        "name": "Button",
        "content": "Click Me",
        "width": 160,
        "height": 45,
        "color": BG,
        "bgcolor": GREEN,
        "font_size": 14,
        "bold": True,
        "visible": True,
        "padding": 8,
        "radius": 10,
    },
    "TextField": {
        "type": "TextField",
        "name": "TextField",
        "content": "Enter text...",
        "width": 260,
        "height": 48,
        "color": TEXT,
        "bgcolor": PANEL,
        "font_size": 14,
        "bold": False,
        "visible": True,
        "padding": 10,
        "radius": 9,
    },
    "Container": {
        "type": "Container",
        "name": "Container",
        "content": "Container",
        "width": 250,
        "height": 140,
        "color": TEXT,
        "bgcolor": PANEL2,
        "font_size": 15,
        "bold": False,
        "visible": True,
        "padding": 12,
        "radius": 12,
    },
    "Card": {
        "type": "Card",
        "name": "Card",
        "content": "Card content",
        "width": 260,
        "height": 150,
        "color": TEXT,
        "bgcolor": PANEL2,
        "font_size": 15,
        "bold": False,
        "visible": True,
        "padding": 14,
        "radius": 14,
    },
    "Checkbox": {
        "type": "Checkbox",
        "name": "Checkbox",
        "content": "Accept",
        "width": 220,
        "height": 40,
        "color": TEXT,
        "bgcolor": "transparent",
        "font_size": 14,
        "bold": False,
        "visible": True,
        "padding": 5,
        "radius": 0,
    },
    "Switch": {
        "type": "Switch",
        "name": "Switch",
        "content": "Enable option",
        "width": 220,
        "height": 45,
        "color": TEXT,
        "bgcolor": "transparent",
        "font_size": 14,
        "bold": False,
        "visible": True,
        "padding": 5,
        "radius": 0,
    },
    "Divider": {
        "type": "Divider",
        "name": "Divider",
        "content": "",
        "width": 260,
        "height": 10,
        "color": GREEN,
        "bgcolor": "transparent",
        "font_size": 14,
        "bold": False,
        "visible": True,
        "padding": 0,
        "radius": 0,
    },
    "Image": {
        "type": "Image",
        "name": "Image",
        "content": "assets/image.png",
        "width": 220,
        "height": 140,
        "color": TEXT,
        "bgcolor": PANEL,
        "font_size": 14,
        "bold": False,
        "visible": True,
        "padding": 5,
        "radius": 10,
    },
}


# ============================================================
# MAIN APPLICATION
# ============================================================

class Appitcrat:

    def __init__(self, page: ft.Page):

        self.page = page
        self.window_manager = WindowManager(page)

        self.window_manager.configure()

        self.current_view = "Dashboard"
        self.current_project = None
        self.current_project_path = None

        self.components = []
        self.selected_component = None

        self.undo_stack = []
        self.redo_stack = []

        self.console_lines = []
        self.problems = []
        self.assets = []

        self.project_name_input = None
        self.search_input = None
        self.code_editor = None
        self.preview_area = None
        self.component_list = None
        self.properties_area = None
        self.terminal_output = None

        self.settings = load_json(
            SETTINGS_FILE,
            {
                "theme": "dark",
                "autosave": True,
                "show_grid": True,
                "default_width": 1440,
                "default_height": 900,
            },
        )

        self.navigate("Dashboard")

    # ========================================================
    # PAGE HELPERS
    # ========================================================

    def notify(self, message, color=GREEN):
        self.page.snack_bar = ft.SnackBar(
            content=ft.Text(message, color=TEXT),
            bgcolor=PANEL2,
        )
        self.page.snack_bar.open = True
        self.page.update()

    def panel(self, controls, padding=16, expand=False):
        return ft.Container(
            expand=expand,
            padding=padding,
            bgcolor=PANEL,
            border_radius=12,
            content=ft.Column(
                spacing=12,
                controls=controls,
                scroll=ft.ScrollMode.AUTO,
            ),
        )

    def heading(self, title, subtitle=None):
        items = [
            ft.Text(
                title,
                size=25,
                weight=ft.FontWeight.BOLD,
                color=TEXT,
            )
        ]

        if subtitle:
            items.append(
                ft.Text(
                    subtitle,
                    size=12,
                    color=MUTED,
                )
            )

        return ft.Column(
            spacing=4,
            controls=items,
        )

    def action_button(
        self,
        label,
        callback,
        icon=None,
        primary=False,
    ):
        return ft.Button(
            content=label,
            icon=icon,
            on_click=callback,
            style=ft.ButtonStyle(
                bgcolor=GREEN if primary else PANEL2,
                color=BG if primary else TEXT,
                shape=ft.RoundedRectangleBorder(radius=8),
                padding=12,
            ),
        )

    def field(self, label, value="", on_change=None):
        return ft.Column(
            spacing=5,
            controls=[
                ft.Text(
                    label,
                    size=11,
                    color=MUTED,
                ),
                ft.TextField(
                    value=str(value),
                    on_change=on_change,
                    dense=True,
                    border_radius=8,
                    bgcolor=BG,
                    color=TEXT,
                    border_color="#29362D",
                    focused_border_color=GREEN,
                ),
            ],
        )

    # ========================================================
    # NAVIGATION
    # ========================================================

    def navigate(self, view):

        self.current_view = view

        self.page.controls.clear()

        content = self.get_view(view)

        self.page.add(
            ft.Column(
                spacing=0,
                expand=True,
                controls=[
                    self.window_manager.title_bar(),
                    self.navigation_bar(),
                    ft.Container(
                        expand=True,
                        padding=18,
                        content=content,
                    ),
                ],
            )
        )

        self.page.update()

    def navigation_bar(self):

        items = [
            ("Dashboard", ft.Icons.DASHBOARD_OUTLINED),
            ("Projects", ft.Icons.FOLDER_OUTLINED),
            ("Visual Editor", ft.Icons.DESIGN_SERVICES_OUTLINED),
            ("Code Editor", ft.Icons.CODE),
            ("Preview", ft.Icons.PREVIEW),
            ("Build", ft.Icons.BUILD),
        ]

        buttons = []

        for name, icon in items:

            active = self.current_view == name

            buttons.append(
                ft.Container(
                    padding=ft.Padding.symmetric(
                        horizontal=12,
                        vertical=9,
                    ),
                    border_radius=8,
                    bgcolor=GREEN if active else None,
                    ink=True,
                    on_click=lambda e, n=name: self.navigate(n),
                    content=ft.Row(
                        spacing=7,
                        controls=[
                            ft.Icon(
                                icon,
                                size=15,
                                color=BG if active else MUTED,
                            ),
                            ft.Text(
                                name,
                                size=11,
                                color=BG if active else MUTED,
                                weight=ft.FontWeight.BOLD if active else None,
                            ),
                        ],
                    ),
                )
            )

        return ft.Container(
            bgcolor=BAR,
            padding=ft.Padding.symmetric(
                horizontal=15,
                vertical=9,
            ),
            content=ft.Row(
                spacing=6,
                scroll=ft.ScrollMode.AUTO,
                controls=buttons,
            ),
        )

    def get_view(self, name):

        views = {
            "Dashboard": self.dashboard_view,
            "Projects": self.projects_view,
            "Visual Editor": self.visual_editor_view,
            "Code Editor": self.code_editor_view,
            "Preview": self.preview_view,
            "Build": self.build_view,
            "Terminal": self.terminal_view,
            "Problems": self.problems_view,
            "Dependencies": self.dependencies_view,
            "Assets": self.assets_view,
            "Settings": self.settings_view,
        }

        return views.get(name, self.dashboard_view)()

    # ========================================================
    # DASHBOARD
    # ========================================================

    def dashboard_view(self):

        project_count = len(
            [p for p in PROJECTS_DIR.iterdir() if p.is_dir()]
        )

        return ft.Column(
            expand=True,
            spacing=20,
            scroll=ft.ScrollMode.AUTO,
            controls=[
                self.heading(
                    "Welcome to Appitcrat",
                    "Application Build Studio",
                ),

                ft.Container(
                    padding=25,
                    border_radius=16,
                    bgcolor=PANEL,
                    content=ft.Column(
                        spacing=12,
                        controls=[
                            ft.Text(
                                "BUILD YOUR NEXT APPLICATION",
                                size=11,
                                color=GREEN,
                                weight=ft.FontWeight.BOLD,
                            ),
                            ft.Text(
                                "Create. Design. Build.",
                                size=31,
                                weight=ft.FontWeight.BOLD,
                                color=TEXT,
                            ),
                            ft.Text(
                                "A visual development environment for desktop applications.",
                                color=MUTED,
                                size=13,
                            ),
                            self.action_button(
                                "Create New Project",
                                self.create_project,
                                ft.Icons.ADD,
                                True,
                            ),
                        ],
                    ),
                ),

                ft.Row(
                    spacing=12,
                    controls=[
                        self.stat_card(
                            "PROJECTS",
                            str(project_count),
                            ft.Icons.FOLDER,
                        ),
                        self.stat_card(
                            "COMPONENTS",
                            str(len(self.components)),
                            ft.Icons.WIDGETS,
                        ),
                        self.stat_card(
                            "VERSION",
                            APP_VERSION,
                            ft.Icons.INFO_OUTLINE,
                        ),
                    ],
                ),

                self.panel([
                    ft.Text(
                        "Quick Access",
                        size=16,
                        weight=ft.FontWeight.BOLD,
                        color=TEXT,
                    ),
                    ft.Row(
                        wrap=True,
                        controls=[
                            self.action_button(
                                "Visual Editor",
                                lambda e: self.navigate("Visual Editor"),
                                ft.Icons.DESIGN_SERVICES,
                            ),
                            self.action_button(
                                "Projects",
                                lambda e: self.navigate("Projects"),
                                ft.Icons.FOLDER,
                            ),
                            self.action_button(
                                "Build",
                                lambda e: self.navigate("Build"),
                                ft.Icons.BUILD,
                            ),
                            self.action_button(
                                "Settings",
                                lambda e: self.navigate("Settings"),
                                ft.Icons.SETTINGS,
                            ),
                        ],
                    ),
                ]),
            ],
        )

    def stat_card(self, label, value, icon):

        return ft.Container(
            expand=True,
            padding=18,
            bgcolor=PANEL,
            border_radius=12,
            content=ft.Column(
                spacing=8,
                controls=[
                    ft.Icon(icon, color=GREEN, size=22),
                    ft.Text(
                        value,
                        size=22,
                        weight=ft.FontWeight.BOLD,
                        color=TEXT,
                    ),
                    ft.Text(
                        label,
                        size=10,
                        color=MUTED,
                    ),
                ],
            ),
        )

    # ========================================================
    # PROJECT MANAGEMENT
    # ========================================================

    def create_project(self, e=None):

        self.project_name_input = ft.TextField(
            label="Project name",
            value="MyApplication",
            autofocus=True,
            border_color=GREEN,
        )

        def create(e):

            name = safe_name(self.project_name_input.value)

            path = PROJECTS_DIR / name

            if path.exists():
                self.notify("Project already exists", RED)
                return

            path.mkdir(parents=True)

            (path / "assets").mkdir()
            (path / "src").mkdir()

            self.current_project = name
            self.current_project_path = path

            self.components = []
            self.selected_component = None

            self.undo_stack.clear()
            self.redo_stack.clear()

            self.save_project()

            self.page.pop_dialog()
            self.navigate("Visual Editor")

        self.page.show_dialog(
            ft.AlertDialog(
                title=ft.Text("Create Project"),
                content=self.project_name_input,
                actions=[
                    ft.TextButton(
                        "Cancel",
                        on_click=lambda e: self.page.pop_dialog(),
                    ),
                    ft.Button(
                        "Create",
                        on_click=create,
                    ),
                ],
            )
        )

    def open_project(self, name):

        path = PROJECTS_DIR / name
        file = path / "project.json"

        if not file.exists():
            self.notify("Project data not found", RED)
            return

        data = load_json(file, {})

        self.current_project = name
        self.current_project_path = path

        self.components = data.get("components", [])
        self.selected_component = None

        self.undo_stack.clear()
        self.redo_stack.clear()

        self.navigate("Visual Editor")

    def projects_view(self):

        projects = [
            p for p in PROJECTS_DIR.iterdir()
            if p.is_dir()
        ]

        cards = []

        for project in projects:

            cards.append(
                ft.Container(
                    padding=15,
                    border_radius=10,
                    bgcolor=PANEL,
                    content=ft.Row(
                        controls=[
                            ft.Icon(
                                ft.Icons.FOLDER,
                                color=GREEN,
                                size=25,
                            ),
                            ft.Column(
                                expand=True,
                                spacing=3,
                                controls=[
                                    ft.Text(
                                        project.name,
                                        color=TEXT,
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                    ft.Text(
                                        "Appitcrat Project",
                                        color=MUTED,
                                        size=10,
                                    ),
                                ],
                            ),
                            self.action_button(
                                "Open",
                                lambda e, n=project.name: self.open_project(n),
                            ),
                            self.action_button(
                                "Archive",
                                lambda e, n=project.name: self.archive_project(n),
                            ),
                        ],
                    ),
                )
            )

        return ft.Column(
            expand=True,
            spacing=15,
            controls=[
                self.heading(
                    "Projects",
                    "Manage your application projects",
                ),
                self.action_button(
                    "New Project",
                    self.create_project,
                    ft.Icons.ADD,
                    True,
                ),
                *cards,
            ],
        )

    def archive_project(self, name):

        path = PROJECTS_DIR / name
        archive = PROJECTS_DIR / "_Archive"
        archive.mkdir(exist_ok=True)

        destination = archive / (
            name + "_" + datetime.now().strftime("%Y%m%d_%H%M%S")
        )

        try:
            shutil.move(str(path), str(destination))
            self.notify("Project archived")
            self.navigate("Projects")
        except Exception as error:
            self.notify(str(error), RED)

    # ========================================================
    # PROJECT SAVE / HISTORY
    # ========================================================

    def project_data(self):

        return {
            "name": self.current_project,
            "version": APP_VERSION,
            "updated": datetime.now().isoformat(),
            "components": self.components,
        }

    def save_project(self, save_history=True):

        if not self.current_project_path:
            return

        if save_history:
            self.undo_stack.append(deepcopy(self.components))

            if len(self.undo_stack) > 60:
                self.undo_stack.pop(0)

            self.redo_stack.clear()

        save_json(
            self.current_project_path / "project.json",
            self.project_data(),
        )

    def undo(self, e=None):

        if not self.undo_stack:
            self.notify("Nothing to undo")
            return

        self.redo_stack.append(deepcopy(self.components))
        self.components = self.undo_stack.pop()

        self.selected_component = None
        self.save_project(False)
        self.navigate("Visual Editor")

    def redo(self, e=None):

        if not self.redo_stack:
            self.notify("Nothing to redo")
            return

        self.undo_stack.append(deepcopy(self.components))
        self.components = self.redo_stack.pop()

        self.selected_component = None
        self.save_project(False)
        self.navigate("Visual Editor")

    # ========================================================
    # VISUAL EDITOR
    # ========================================================

    def visual_editor_view(self):

        if not self.current_project:
            return ft.Column(
                spacing=15,
                controls=[
                    self.heading(
                        "Visual Editor",
                        "Create a project before editing.",
                    ),
                    self.action_button(
                        "Create Project",
                        self.create_project,
                        ft.Icons.ADD,
                        True,
                    ),
                    self.action_button(
                        "Open Projects",
                        lambda e: self.navigate("Projects"),
                    ),
                ],
            )

        return ft.Column(
            expand=True,
            spacing=12,
            controls=[
                ft.Row(
                    controls=[
                        ft.Column(
                            expand=True,
                            spacing=3,
                            controls=[
                                ft.Text(
                                    self.current_project,
                                    size=20,
                                    color=TEXT,
                                    weight=ft.FontWeight.BOLD,
                                ),
                                ft.Text(
                                    "Visual Editor",
                                    color=MUTED,
                                    size=11,
                                ),
                            ],
                        ),
                        self.action_button(
                            "Undo",
                            self.undo,
                            ft.Icons.UNDO,
                        ),
                        self.action_button(
                            "Redo",
                            self.redo,
                            ft.Icons.REDO,
                        ),
                        self.action_button(
                            "Save",
                            lambda e: self.save_and_notify(),
                            ft.Icons.SAVE,
                            True,
                        ),
                    ],
                ),

                ft.Row(
                    expand=True,
                    spacing=12,
                    vertical_alignment=ft.CrossAxisAlignment.START,
                    controls=[
                        ft.Container(
                            width=210,
                            content=self.components_panel(),
                        ),

                        ft.Container(
                            expand=True,
                            content=self.canvas_view(),
                        ),

                        ft.Container(
                            width=260,
                            content=self.properties_panel(),
                        ),
                    ],
                ),
            ],
        )

    def save_and_notify(self):

        self.save_project()
        self.notify("Project saved successfully")

    # ========================================================
    # COMPONENTS PANEL
    # ========================================================

    def components_panel(self):

        controls = [
            ft.Text(
                "COMPONENTS",
                size=12,
                color=GREEN,
                weight=ft.FontWeight.BOLD,
            )
        ]

        for category in (
            "Basic",
            "Input",
            "Layout",
            "Media",
        ):

            controls.append(
                ft.Text(
                    category,
                    color=MUTED,
                    size=10,
                    weight=ft.FontWeight.BOLD,
                )
            )

            category_items = {
                "Basic": ["Text", "Button", "Divider"],
                "Input": ["TextField", "Checkbox", "Switch"],
                "Layout": ["Container", "Card"],
                "Media": ["Image"],
            }

            for name in category_items[category]:

                controls.append(
                    ft.Container(
                        padding=10,
                        border_radius=7,
                        bgcolor=PANEL2,
                        ink=True,
                        on_click=lambda e, n=name: self.add_component(n),
                        content=ft.Row(
                            spacing=8,
                            controls=[
                                ft.Icon(
                                    ft.Icons.ADD_CIRCLE_OUTLINE,
                                    size=15,
                                    color=GREEN,
                                ),
                                ft.Text(
                                    name,
                                    color=TEXT,
                                    size=11,
                                ),
                            ],
                        ),
                    )
                )

        controls.extend([
            ft.Divider(color="#29362D"),
            ft.Text(
                "LAYERS",
                size=11,
                color=GREEN,
                weight=ft.FontWeight.BOLD,
            ),
        ])

        for index, component in enumerate(self.components):

            selected = (
                self.selected_component == component.get("id")
            )

            controls.append(
                ft.Container(
                    padding=8,
                    border_radius=7,
                    bgcolor=HOVER if selected else PANEL2,
                    ink=True,
                    on_click=lambda e, c=component: self.select_component(c),
                    content=ft.Row(
                        spacing=6,
                        controls=[
                            ft.Icon(
                                ft.Icons.WIDGETS_OUTLINED,
                                size=14,
                                color=GREEN,
                            ),
                            ft.Text(
                                component.get("name", "Component"),
                                size=10,
                                color=TEXT,
                                expand=True,
                            ),
                        ],
                    ),
                )
            )

        return self.panel(
            controls,
            padding=12,
            expand=True,
        )

    def add_component(self, name):

        component = deepcopy(COMPONENTS[name])

        component["id"] = (
            datetime.now().strftime("%H%M%S%f")
        )

        self.components.append(component)

        self.selected_component = component["id"]

        self.save_project()

        self.navigate("Visual Editor")

    # ========================================================
    # CANVAS
    # ========================================================

    def canvas_view(self):

        canvas_items = []

        for component in self.components:

            if not component.get("visible", True):
                continue

            selected = (
                component.get("id") == self.selected_component
            )

            canvas_items.append(
                ft.GestureDetector(
                    on_tap=lambda e, c=component: self.select_component(c),
                    content=ft.Container(
                        width=component.get("width", 200),
                        height=component.get("height", 50),
                        padding=component.get("padding", 8),
                        border_radius=component.get("radius", 0),
                        bgcolor=component.get("bgcolor", PANEL),
                        border=ft.Border.all(
                            2 if selected else 1,
                            GREEN if selected else "#29362D",
                        ),
                        alignment=ft.Alignment.CENTER,
                        content=self.preview_component(component),
                    ),
                )
            )

        if not canvas_items:
            canvas_items.append(
                ft.Container(
                    padding=30,
                    content=ft.Column(
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Icon(
                                ft.Icons.DESIGN_SERVICES,
                                size=40,
                                color=MUTED,
                            ),
                            ft.Text(
                                "Your canvas is empty",
                                color=TEXT,
                                size=16,
                            ),
                            ft.Text(
                                "Add components from the left panel.",
                                color=MUTED,
                                size=11,
                            ),
                        ],
                    ),
                )
            )

        return ft.Container(
            expand=True,
            padding=20,
            border_radius=12,
            bgcolor="#0D130F",
            border=ft.Border.all(1, "#29362D"),
            content=ft.Column(
                scroll=ft.ScrollMode.AUTO,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Text(
                        "DESIGN CANVAS",
                        color=MUTED,
                        size=10,
                    ),
                    ft.Container(
                        width=650,
                        padding=20,
                        bgcolor="#101812",
                        border_radius=12,
                        content=ft.Column(
                            spacing=10,
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            controls=canvas_items,
                        ),
                    ),
                ],
            ),
        )

    # ========================================================
    # COMPONENT PREVIEW
    # ========================================================

    def preview_component(self, component):

        kind = component.get("type", "Text")
        content = component.get("content", "")
        color = component.get("color", TEXT)
        size = component.get("font_size", 14)
        bold = component.get("bold", False)

        if kind == "Text":

            return ft.Text(
                content,
                color=color,
                size=size,
                weight=ft.FontWeight.BOLD if bold else None,
                text_align=ft.TextAlign.CENTER,
            )

        if kind == "Button":

            return ft.Text(
                content,
                color=color,
                size=size,
                weight=ft.FontWeight.BOLD,
            )

        if kind == "TextField":

            return ft.Text(
                content,
                color=MUTED,
                size=size,
            )

        if kind == "Checkbox":

            return ft.Row(
                spacing=6,
                alignment=ft.MainAxisAlignment.CENTER,
                controls=[
                    ft.Icon(
                        ft.Icons.CHECK_BOX_OUTLINE_BLANK,
                        color=GREEN,
                        size=17,
                    ),
                    ft.Text(
                        content,
                        color=color,
                        size=size,
                    ),
                ],
            )

        if kind == "Switch":

            return ft.Row(
                spacing=6,
                alignment=ft.MainAxisAlignment.CENTER,
                controls=[
                    ft.Icon(
                        ft.Icons.TOGGLE_OFF,
                        color=GREEN,
                        size=20,
                    ),
                    ft.Text(
                        content,
                        color=color,
                        size=size,
                    ),
                ],
            )

        if kind == "Divider":

            return ft.Divider(color=color, thickness=2)

        if kind == "Image":

            image_path = Path(content)

            if self.current_project_path:
                image_path = self.current_project_path / content

            if image_path.exists():
                return ft.Image(
                    src=str(image_path),
                    fit=ft.BoxFit.CONTAIN,
                    width=component.get("width", 200),
                    height=component.get("height", 120),
                )

            return ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Icon(
                        ft.Icons.IMAGE_OUTLINED,
                        color=MUTED,
                        size=28,
                    ),
                    ft.Text(
                        "Image",
                        color=MUTED,
                        size=10,
                    ),
                ],
            )

        return ft.Text(
            content,
            color=color,
            size=size,
        )

    # ========================================================
    # SELECT COMPONENT
    # ========================================================

    def select_component(self, component):

        self.selected_component = component.get("id")
        self.navigate("Visual Editor")

    # ========================================================
    # PROPERTIES
    # ========================================================

    def properties_panel(self):

        component = next(
            (
                c for c in self.components
                if c.get("id") == self.selected_component
            ),
            None,
        )

        if not component:

            return self.panel([
                ft.Text(
                    "PROPERTIES",
                    color=GREEN,
                    size=12,
                    weight=ft.FontWeight.BOLD,
                ),
                ft.Icon(
                    ft.Icons.TUNE,
                    color=MUTED,
                    size=30,
                ),
                ft.Text(
                    "Select a component to edit its properties.",
                    color=MUTED,
                    size=11,
                ),
            ], expand=True)

        controls = [
            ft.Text(
                "PROPERTIES",
                color=GREEN,
                size=12,
                weight=ft.FontWeight.BOLD,
            ),
            ft.Text(
                component.get("name", "Component"),
                color=TEXT,
                size=16,
                weight=ft.FontWeight.BOLD,
            ),
        ]

        fields = [
            ("name", "Name"),
            ("content", "Content"),
            ("width", "Width"),
            ("height", "Height"),
            ("font_size", "Font Size"),
            ("color", "Text Color"),
            ("bgcolor", "Background"),
            ("radius", "Radius"),
            ("padding", "Padding"),
        ]

        for key, label in fields:

            controls.append(
                ft.Text(
                    label,
                    color=MUTED,
                    size=10,
                )
            )

            controls.append(
                ft.TextField(
                    value=str(component.get(key, "")),
                    dense=True,
                    text_size=11,
                    bgcolor=BG,
                    color=TEXT,
                    border_color="#29362D",
                    focused_border_color=GREEN,
                    on_submit=lambda e, k=key: self.update_property(
                        k,
                        e.control.value,
                    ),
                )
            )

        controls.extend([
            ft.Switch(
                label="Visible",
                value=component.get("visible", True),
                active_color=GREEN,
                on_change=lambda e: self.update_property(
                    "visible",
                    e.control.value,
                ),
            ),
            ft.Switch(
                label="Bold",
                value=component.get("bold", False),
                active_color=GREEN,
                on_change=lambda e: self.update_property(
                    "bold",
                    e.control.value,
                ),
            ),
            self.action_button(
                "Apply Changes",
                lambda e: self.apply_properties(),
                ft.Icons.CHECK,
                True,
            ),
            self.action_button(
                "Duplicate",
                lambda e: self.duplicate_component(),
                ft.Icons.CONTENT_COPY,
            ),
            self.action_button(
                "Delete",
                lambda e: self.delete_component(),
                ft.Icons.DELETE_OUTLINE,
            ),
            self.action_button(
                "Move Up",
                lambda e: self.move_component(-1),
                ft.Icons.ARROW_UPWARD,
            ),
            self.action_button(
                "Move Down",
                lambda e: self.move_component(1),
                ft.Icons.ARROW_DOWNWARD,
            ),
        ])

        return self.panel(
            controls,
            padding=12,
            expand=True,
        )

    def update_property(self, key, value):

        component = next(
            (
                c for c in self.components
                if c.get("id") == self.selected_component
            ),
            None,
        )

        if not component:
            return

        if key in ("width", "height", "font_size", "radius", "padding"):

            try:
                value = int(value)
            except (TypeError, ValueError):
                return

        component[key] = value

        self.save_project()

    def apply_properties(self):

        self.save_project()
        self.notify("Properties applied")
        self.navigate("Visual Editor")

    def duplicate_component(self):

        component = next(
            (
                c for c in self.components
                if c.get("id") == self.selected_component
            ),
            None,
        )

        if not component:
            return

        duplicate = deepcopy(component)

        duplicate["id"] = datetime.now().strftime("%H%M%S%f")
        duplicate["name"] += "_copy"

        self.components.append(duplicate)
        self.selected_component = duplicate["id"]

        self.save_project()
        self.navigate("Visual Editor")

    def delete_component(self):

        self.components = [
            c for c in self.components
            if c.get("id") != self.selected_component
        ]

        self.selected_component = None

        self.save_project()
        self.navigate("Visual Editor")

    def move_component(self, direction):

        index = next(
            (
                i for i, c in enumerate(self.components)
                if c.get("id") == self.selected_component
            ),
            None,
        )

        if index is None:
            return

        new_index = index + direction

        if 0 <= new_index < len(self.components):

            self.components[index], self.components[new_index] = (
                self.components[new_index],
                self.components[index],
            )

            self.save_project()
            self.navigate("Visual Editor")

    # ========================================================
    # CODE GENERATOR
    # ========================================================

    def generate_code(self):

        lines = [
            "import flet as ft",
            "",
            "",
            "def main(page: ft.Page):",
            "    page.title = 'Generated App'",
            "    page.padding = 20",
            "    page.bgcolor = '#FFFFFF'",
            "",
            "    page.add(",
            "        ft.Column(",
            "            controls=[",
        ]

        for component in self.components:

            if not component.get("visible", True):
                continue

            kind = component.get("type")
            content = str(component.get("content", ""))

            content = content.replace("\\", "\\\\").replace("'", "\\'")

            if kind == "Text":
                lines.append(
                    f"                ft.Text('{content}'),"
                )

            elif kind == "Button":
                lines.append(
                    f"                ft.Button('{content}'),"
                )

            elif kind == "TextField":
                lines.append(
                    f"                ft.TextField(hint_text='{content}'),"
                )

            elif kind == "Checkbox":
                lines.append(
                    f"                ft.Checkbox(label='{content}'),"
                )

            elif kind == "Switch":
                lines.append(
                    f"                ft.Switch(label='{content}'),"
                )

            elif kind == "Divider":
                lines.append(
                    "                ft.Divider(),"
                )

            else:
                lines.append(
                    f"                ft.Container(content=ft.Text('{content}')),"
                )

        lines.extend([
            "            ],",
            "            spacing=12,",
            "        )",
            "    )",
            "",
            "",
            "ft.run(main)",
        ])

        return "\n".join(lines)

    # ========================================================
    # CODE EDITOR
    # ========================================================

    def code_editor_view(self):

        code = self.generate_code()

        self.code_editor = ft.TextField(
            value=code,
            multiline=True,
            min_lines=25,
            max_lines=45,
            expand=True,
            text_size=12,
            color=TEXT,
            bgcolor=BG,
            border_color="#29362D",
            focused_border_color=GREEN,
        )

        return ft.Column(
            expand=True,
            spacing=12,
            controls=[
                self.heading(
                    "Code Editor",
                    "Generated Python source code",
                ),
                ft.Row(
                    controls=[
                        self.action_button(
                            "Refresh Code",
                            lambda e: self.refresh_code(),
                            ft.Icons.REFRESH,
                        ),
                        self.action_button(
                            "Save main.py",
                            lambda e: self.export_code(),
                            ft.Icons.SAVE,
                            True,
                        ),
                    ],
                ),
                self.code_editor,
            ],
        )

    def refresh_code(self):

        if self.code_editor:
            self.code_editor.value = self.generate_code()
            self.page.update()

    def export_code(self):

        if not self.current_project_path:
            self.notify("Open a project first", RED)
            return

        path = self.current_project_path / "main.py"

        path.write_text(
            self.code_editor.value or self.generate_code(),
            encoding="utf-8",
        )

        self.notify("main.py exported")

    # ========================================================
    # PREVIEW
    # ========================================================

    def preview_view(self):

        items = []

        for component in self.components:

            if not component.get("visible", True):
                continue

            items.append(
                ft.Container(
                    width=component.get("width", 200),
                    height=component.get("height", 50),
                    padding=component.get("padding", 8),
                    border_radius=component.get("radius", 0),
                    bgcolor=component.get("bgcolor", PANEL),
                    alignment=ft.Alignment.CENTER,
                    content=self.preview_component(component),
                )
            )

        return ft.Column(
            expand=True,
            spacing=15,
            controls=[
                self.heading(
                    "Preview",
                    "Live project preview",
                ),
                ft.Container(
                    expand=True,
                    alignment=ft.Alignment.TOP_CENTER,
                    padding=20,
                    bgcolor="#101812",
                    border_radius=12,
                    content=ft.Column(
                        spacing=10,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=items or [
                            ft.Text(
                                "Nothing to preview",
                                color=MUTED,
                            )
                        ],
                    ),
                ),
            ],
        )

    # ========================================================
    # TERMINAL
    # ========================================================

    def terminal_view(self):

        self.terminal_output = ft.TextField(
            multiline=True,
            read_only=True,
            expand=True,
            min_lines=20,
            text_size=12,
            bgcolor=BG,
            color=GREEN,
            border_color="#29362D",
        )

        command_input = ft.TextField(
            hint_text="Enter command...",
            expand=True,
            bgcolor=BG,
            color=TEXT,
            border_color="#29362D",
        )

        def run_command(e):

            command = command_input.value.strip()

            if not command:
                return

            command_input.value = ""

            self.run_terminal_command(command)

        return ft.Column(
            expand=True,
            spacing=12,
            controls=[
                self.heading(
                    "Terminal",
                    "Run development commands",
                ),
                self.terminal_output,
                ft.Row(
                    controls=[
                        command_input,
                        self.action_button(
                            "Run",
                            run_command,
                            ft.Icons.PLAY_ARROW,
                            True,
                        ),
                    ],
                ),
            ],
        )

    def run_terminal_command(self, command):

        def worker():

            try:

                result = subprocess.run(
                    command,
                    shell=True,
                    cwd=str(self.current_project_path or ROOT),
                    capture_output=True,
                    text=True,
                    timeout=60,
                )

                output = result.stdout + result.stderr

                if not output:
                    output = f"Exit code: {result.returncode}"

            except Exception as error:
                output = str(error)

            self.console_lines.append(
                f"> {command}\n{output}"
            )

            def update_ui():

                if self.terminal_output:
                    self.terminal_output.value = "\n\n".join(
                        self.console_lines[-100:]
                    )
                    self.page.update()

            self.page.run_thread(update_ui)

        threading.Thread(
            target=worker,
            daemon=True,
        ).start()

    # ========================================================
    # PROBLEMS
    # ========================================================

    def problems_view(self):

        return ft.Column(
            expand=True,
            spacing=15,
            controls=[
                self.heading(
                    "Problems",
                    "Project diagnostics",
                ),
                ft.Container(
                    padding=20,
                    bgcolor=PANEL,
                    border_radius=12,
                    content=ft.Column(
                        controls=[
                            ft.Icon(
                                ft.Icons.CHECK_CIRCLE_OUTLINE,
                                color=GREEN,
                                size=35,
                            ),
                            ft.Text(
                                "No diagnostics have been run.",
                                color=TEXT,
                            ),
                            self.action_button(
                                "Check Project",
                                lambda e: self.check_project(),
                                ft.Icons.SEARCH,
                                True,
                            ),
                        ],
                    ),
                ),
            ],
        )

    def check_project(self):

        problems = []

        if not self.current_project:
            problems.append("No project is open.")

        if self.current_project_path:

            if not (self.current_project_path / "project.json").exists():
                problems.append("Missing project.json")

        self.problems = problems

        if problems:
            self.notify(f"{len(problems)} problem(s) found", RED)
        else:
            self.notify("Project check completed successfully")

    # ========================================================
    # DEPENDENCIES
    # ========================================================

    def dependencies_view(self):

        requirements = [
            "flet==0.86.5",
        ]

        return ft.Column(
            expand=True,
            spacing=15,
            controls=[
                self.heading(
                    "Dependencies",
                    "Manage Python packages",
                ),
                self.panel([
                    ft.Text(
                        "Project requirements",
                        color=TEXT,
                        weight=ft.FontWeight.BOLD,
                    ),
                    *[
                        ft.Text(
                            item,
                            color=MUTED,
                            size=12,
                        )
                        for item in requirements
                    ],
                    self.action_button(
                        "Generate requirements.txt",
                        lambda e: self.create_requirements(),
                        ft.Icons.FILE_DOWNLOAD,
                        True,
                    ),
                ]),
            ],
        )

    def create_requirements(self):

        if not self.current_project_path:
            self.notify("Open a project first", RED)
            return

        path = self.current_project_path / "requirements.txt"

        path.write_text(
            "flet==0.86.5\n",
            encoding="utf-8",
        )

        self.notify("requirements.txt created")

    # ========================================================
    # ASSETS
    # ========================================================

    def assets_view(self):

        if not self.current_project_path:
            return ft.Column(
                controls=[
                    self.heading(
                        "Assets",
                        "Open a project to manage its assets.",
                    )
                ]
            )

        asset_dir = self.current_project_path / "assets"
        asset_dir.mkdir(exist_ok=True)

        files = list(asset_dir.iterdir())

        items = []

        for file in files:

            items.append(
                ft.Container(
                    padding=10,
                    bgcolor=PANEL,
                    border_radius=8,
                    content=ft.Row(
                        controls=[
                            ft.Icon(
                                ft.Icons.INSERT_DRIVE_FILE,
                                color=GREEN,
                            ),
                            ft.Text(
                                file.name,
                                color=TEXT,
                                expand=True,
                            ),
                            ft.Text(
                                f"{file.stat().st_size} bytes",
                                color=MUTED,
                                size=10,
                            ),
                        ],
                    ),
                )
            )

        return ft.Column(
            expand=True,
            spacing=12,
            controls=[
                self.heading(
                    "Assets",
                    "Project resource files",
                ),
                *items,
            ],
        )

    # ========================================================
    # BUILD SYSTEM
    # ========================================================

    def build_view(self):

        return ft.Column(
            expand=True,
            spacing=15,
            controls=[
                self.heading(
                    "Build",
                    "Package your application",
                ),
                self.panel([
                    ft.Text(
                        "Build Configuration",
                        size=16,
                        color=TEXT,
                        weight=ft.FontWeight.BOLD,
                    ),
                    ft.Text(
                        "Target platform",
                        color=MUTED,
                        size=11,
                    ),
                    ft.Dropdown(
                        value="Current OS",
                        options=[
                            ft.dropdown.Option("Current OS"),
                            ft.dropdown.Option("Windows"),
                            ft.dropdown.Option("Linux"),
                            ft.dropdown.Option("macOS"),
                        ],
                        border_color=GREEN,
                        bgcolor=BG,
                    ),
                    self.action_button(
                        "Build Application",
                        self.build_application,
                        ft.Icons.ROCKET_LAUNCH,
                        True,
                    ),
                    ft.Text(
                        "Building for another operating system may require that operating system's build environment.",
                        size=10,
                        color=MUTED,
                    ),
                ]),
            ],
        )

    def build_application(self, e=None):

        if not self.current_project_path:
            self.notify("Open a project first", RED)
            return

        main_file = self.current_project_path / "main.py"

        if not main_file.exists():

            main_file.write_text(
                self.generate_code(),
                encoding="utf-8",
            )

        output_dir = self.current_project_path / "build"
        output_dir.mkdir(exist_ok=True)

        command = [
            sys.executable,
            "-m",
            "flet",
            "pack",
            str(main_file),
            "--name",
            self.current_project,
            "--distpath",
            str(output_dir),
        ]

        self.notify("Build started")

        def worker():

            try:

                result = subprocess.run(
                    command,
                    cwd=str(self.current_project_path),
                    capture_output=True,
                    text=True,
                    timeout=900,
                )

                message = (
                    result.stdout + "\n" + result.stderr
                ).strip()

                if result.returncode == 0:
                    message += "\nBUILD SUCCESS"
                else:
                    message += "\nBUILD FAILED"

            except Exception as error:
                message = str(error)

            self.console_lines.append(message)

            def done():
                self.notify(
                    "Build completed" if "BUILD SUCCESS" in message else "Build failed",
                    GREEN if "BUILD SUCCESS" in message else RED,
                )

            self.page.run_thread(done)

        threading.Thread(
            target=worker,
            daemon=True,
        ).start()

    # ========================================================
    # SETTINGS
    # ========================================================

    def settings_view(self):

        autosave = ft.Switch(
            label="Autosave",
            value=self.settings.get("autosave", True),
            active_color=GREEN,
        )

        grid = ft.Switch(
            label="Show Canvas Grid",
            value=self.settings.get("show_grid", True),
            active_color=GREEN,
        )

        def save_settings(e):

            self.settings["autosave"] = autosave.value
            self.settings["show_grid"] = grid.value

            save_json(SETTINGS_FILE, self.settings)

            self.notify("Settings saved")

        return ft.Column(
            expand=True,
            spacing=15,
            controls=[
                self.heading(
                    "Settings",
                    "Configure Appitcrat",
                ),
                self.panel([
                    ft.Text(
                        "General",
                        color=GREEN,
                        weight=ft.FontWeight.BOLD,
                    ),
                    autosave,
                    grid,
                    self.action_button(
                        "Save Settings",
                        save_settings,
                        ft.Icons.SAVE,
                        True,
                    ),
                ]),
                self.panel([
                    ft.Text(
                        "Application",
                        color=GREEN,
                        weight=ft.FontWeight.BOLD,
                    ),
                    ft.Text(
                        f"{APP_NAME} v{APP_VERSION}",
                        color=TEXT,
                    ),
                    ft.Text(
                        f"Build {BUILD_NUMBER}",
                        color=MUTED,
                    ),
                ]),
            ],
        )


# ============================================================
# APPLICATION ENTRY
# ============================================================

def main(page: ft.Page):

    Appitcrat(page)


if __name__ == "__main__":
    ft.run(main)
