
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import threading
from datetime import datetime
from pathlib import Path

import flet as ft
from window_manager import WindowManager


APP_NAME = "Appitcrat"
APP_VERSION = "1.0.0"
BUILD_NUMBER = "0.25.0"

if getattr(sys, "frozen", False):
    ROOT = Path(sys.executable).resolve().parent
    RESOURCE_ROOT = Path(getattr(sys, "_MEIPASS", ROOT))
else:
    ROOT = Path(__file__).resolve().parent
    RESOURCE_ROOT = ROOT

DATA_DIR = ROOT / "data"
PROJECTS_DIR = ROOT / "Projects"
SETTINGS_FILE = DATA_DIR / "settings.json"

BG = "#090E0B"
PANEL = "#111914"
PANEL_2 = "#17221B"
BORDER = "#26352B"
GREEN = "#B7FF35"
TEXT = "#F0F5EF"
MUTED = "#91A096"
RED = "#FF6B6B"
YELLOW = "#FFD166"


def resource_path(relative_path: str) -> Path:
    return RESOURCE_ROOT / relative_path


def ensure_dirs():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    PROJECTS_DIR.mkdir(parents=True, exist_ok=True)


def slugify(value: str) -> str:
    value = re.sub(r"[^a-zA-Z0-9_-]+", "-", value.strip()).strip("-").lower()
    return value or "untitled-project"


def default_design():
    return {
        "name": "My First App",
        "width": 420,
        "height": 760,
        "background": "#FFFFFF",
        "components": [
            {
                "id": "component_1",
                "type": "Text",
                "text": "Welcome to Appitcrat",
                "size": 26,
                "color": "#202020",
                "width": 360,
                "height": 60,
                "background": "transparent",
            },
            {
                "id": "component_2",
                "type": "TextField",
                "text": "Enter your name",
                "size": 14,
                "color": "#202020",
                "width": 340,
                "height": 54,
                "background": "#F1F3F1",
            },
            {
                "id": "component_3",
                "type": "Button",
                "text": "Get Started",
                "size": 16,
                "color": "#101510",
                "width": 220,
                "height": 52,
                "background": "#B7FF35",
            },
        ],
    }


def read_json(path: Path, fallback):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return fallback


def write_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def make_generated_code(design: dict) -> str:
    components = design.get("components", [])

    lines = [
        "import flet as ft",
        "",
        "",
        "def main(page: ft.Page):",
        f"    page.title = {design.get('name', 'Appitcrat Project')!r}",
        f"    page.bgcolor = {design.get('background', '#FFFFFF')!r}",
        "    page.padding = 24",
        "    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER",
        "    controls = []",
    ]

    for item in components:
        kind = item.get("type", "Text")
        text_value = item.get("text", kind)
        color = item.get("color", "#202020")
        bg = item.get("background", "transparent")
        width = item.get("width", 300)
        height = item.get("height", 50)
        size = item.get("size", 16)

        if kind == "Text":
            lines.append(
                f"    controls.append(ft.Container(width={width}, height={height}, "
                f"alignment=ft.Alignment.CENTER, content=ft.Text({text_value!r}, "
                f"size={size}, color={color!r})))"
            )

        elif kind == "Button":
            lines.append(
                f"    controls.append(ft.Container(width={width}, height={height}, "
                f"content=ft.Button(content=ft.Text({text_value!r}, color={color!r}), "
                f"style=ft.ButtonStyle(bgcolor={bg!r}))))"
            )

        elif kind == "TextField":
            lines.append(
                f"    controls.append(ft.Container(width={width}, height={height}, "
                f"content=ft.TextField(label={text_value!r}, text_size={size})))"
            )

        elif kind == "Container":
            lines.append(
                f"    controls.append(ft.Container(width={width}, height={height}, "
                f"bgcolor={bg!r}, alignment=ft.Alignment.CENTER, "
                f"content=ft.Text({text_value!r}, color={color!r}, size={size})))"
            )

        elif kind == "Image":
            lines.append(
                f"    controls.append(ft.Container(width={width}, height={height}, "
                f"bgcolor={bg!r}, alignment=ft.Alignment.CENTER, "
                f"content=ft.Text('Image placeholder: {text_value}', color={color!r})))"
            )

    lines += [
        "    page.add(ft.Column(controls=controls, spacing=12, scroll=ft.ScrollMode.AUTO))",
        "",
        "",
        "if __name__ == '__main__':",
        "    ft.run(main)",
        "",
    ]

    return "\n".join(lines)


class Appitcrat:

    def __init__(self, page: ft.Page):
        ensure_dirs()

        # Page must be assigned before creating WindowManager.
        self.page = page

        self.page.title = f"{APP_NAME} {APP_VERSION}"
        self.page.theme_mode = ft.ThemeMode.DARK
        self.page.bgcolor = BG
        self.page.padding = 0
        self.page.spacing = 0

        self.page.window.min_width = 1080
        self.page.window.min_height = 680
        self.page.window.width = 1440
        self.page.window.height = 900

        # Custom window setup.
        self.window_manager = WindowManager(self.page)
        self.window_manager.configure()

        self.current_view = "Dashboard"
        self.current_project: Path | None = None
        self.design = default_design()
        self.selected_id: str | None = None
        self.code_file: Path | None = None

        self.log_lines = [
            "[Appitcrat] Environment initialized.",
            f"[Appitcrat] Version {APP_VERSION} · Build {BUILD_NUMBER}",
            "[Ready] Create a project to get started.",
        ]

        self.project_name_input = ft.TextField(
            label="Project name",
            value="My Awesome App",
            dense=True,
        )

        self.code_editor = ft.TextField(
            value="# Select a project file to start editing",
            multiline=True,
            min_lines=24,
            max_lines=50,
            expand=True,
            text_size=13,
            border_color=BORDER,
            focused_border_color=GREEN,
            cursor_color=GREEN,
        )

        self.search_input = ft.TextField(
            label="Search in project",
            dense=True,
            on_submit=self.search_project,
        )

        self.status_text = ft.Text("Ready", color=MUTED, size=11)
        self.main_area = ft.Container(expand=True)

        self.render()

    def log(self, message: str):
        stamp = datetime.now().strftime("%H:%M:%S")
        self.log_lines.append(f"[{stamp}] {message}")
        self.log_lines = self.log_lines[-250:]

    def card(self, content, padding=16, expand=False):
        return ft.Container(
            content=content,
            bgcolor=PANEL,
            padding=padding,
            border_radius=14,
            border=ft.Border.all(1, BORDER),
            expand=expand,
        )

    def text(self, value, size=14, color=TEXT, weight=None):
        return ft.Text(
            value,
            size=size,
            color=color,
            weight=weight,
        )

    def action_button(self, label, callback, primary=False):
        return ft.Button(
            content=ft.Text(
                label,
                color=BG if primary else TEXT,
                weight=ft.FontWeight.BOLD,
            ),
            on_click=callback,
            bgcolor=GREEN if primary else PANEL_2,
            color=BG if primary else TEXT,
        )

    def nav_button(self, label: str):
        active = self.current_view == label

        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Container(
                        width=4,
                        height=22,
                        bgcolor=GREEN if active else "transparent",
                        border_radius=4,
                    ),
                    ft.Text(
                        label,
                        size=13,
                        color=GREEN if active else MUTED,
                        weight=(
                            ft.FontWeight.BOLD
                            if active
                            else ft.FontWeight.NORMAL
                        ),
                    ),
                ],
                spacing=10,
            ),
            padding=ft.Padding.symmetric(horizontal=12, vertical=10),
            bgcolor=PANEL_2 if active else "transparent",
            border_radius=9,
            on_click=lambda e, name=label: self.navigate(name),
        )

    def render(self):
        # Rebuild only the content below the custom title bar.
        self.page.controls.clear()

        sidebar = ft.Container(
            width=220,
            bgcolor="#0D130F",
            padding=14,
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Container(
                                content=ft.Text(
                                    "A",
                                    size=22,
                                    color=BG,
                                    weight=ft.FontWeight.BOLD,
                                ),
                                width=40,
                                height=40,
                                bgcolor=GREEN,
                                border_radius=11,
                                alignment=ft.Alignment.CENTER,
                            ),
                            ft.Column(
                                controls=[
                                    ft.Text(
                                        "APPITCRAT",
                                        size=16,
                                        color=TEXT,
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                    ft.Text(
                                        "BUILD STUDIO",
                                        size=9,
                                        color=GREEN,
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                ],
                                spacing=0,
                            ),
                        ],
                        spacing=10,
                    ),
                    ft.Container(height=14),
                    ft.Text(
                        "WORKSPACE",
                        size=10,
                        color=MUTED,
                        weight=ft.FontWeight.BOLD,
                    ),
                    *[
                        self.nav_button(x)
                        for x in [
                            "Dashboard",
                            "Visual Editor",
                            "Code Editor",
                            "Preview",
                        ]
                    ],
                    ft.Container(height=10),
                    ft.Text(
                        "DEVELOPMENT",
                        size=10,
                        color=MUTED,
                        weight=ft.FontWeight.BOLD,
                    ),
                    *[
                        self.nav_button(x)
                        for x in [
                            "Projects",
                            "Terminal",
                            "Problems",
                            "Dependencies",
                            "Assets",
                            "Build",
                        ]
                    ],
                    ft.Container(expand=True),
                    ft.Container(
                        content=ft.Column(
                            controls=[
                                ft.Text(
                                    "APPITCRAT",
                                    size=10,
                                    color=GREEN,
                                    weight=ft.FontWeight.BOLD,
                                ),
                                ft.Text(
                                    f"v{APP_VERSION}",
                                    size=12,
                                    color=TEXT,
                                ),
                                ft.Text(
                                    f"Build {BUILD_NUMBER}",
                                    size=10,
                                    color=MUTED,
                                ),
                            ],
                            spacing=3,
                        ),
                        padding=12,
                        bgcolor=PANEL,
                        border_radius=10,
                    ),
                    self.nav_button("Settings"),
                ],
                spacing=6,
                expand=True,
            ),
        )

        header = ft.Container(
            padding=ft.Padding.symmetric(horizontal=22, vertical=13),
            bgcolor="#0D130F",
            content=ft.Row(
                controls=[
                    ft.Column(
                        controls=[
                            ft.Text(
                                self.current_view,
                                size=19,
                                color=TEXT,
                                weight=ft.FontWeight.BOLD,
                            ),
                            ft.Text(
                                (
                                    self.current_project.name
                                    if self.current_project
                                    else "No project selected"
                                ),
                                size=11,
                                color=MUTED,
                            ),
                        ],
                        spacing=1,
                        expand=True,
                    ),
                    ft.Container(
                        content=ft.Row(
                            controls=[
                                ft.Container(
                                    width=7,
                                    height=7,
                                    bgcolor=GREEN,
                                    border_radius=9,
                                ),
                                ft.Text(
                                    "SYSTEM READY",
                                    size=10,
                                    color=GREEN,
                                    weight=ft.FontWeight.BOLD,
                                ),
                            ],
                            spacing=7,
                        ),
                        padding=10,
                        bgcolor=PANEL,
                        border_radius=20,
                    ),
                    self.action_button(
                        "＋ New Project",
                        lambda e: self.create_project(),
                        primary=True,
                    ),
                ],
            ),
        )

        body = self.build_view()

        footer = ft.Container(
            padding=ft.Padding.symmetric(horizontal=18, vertical=7),
            bgcolor="#0D130F",
            content=ft.Row(
                controls=[
                    ft.Text("●", color=GREEN, size=10),
                    ft.Text("Appitcrat", color=MUTED, size=10),
                    ft.Container(expand=True),
                    self.status_text,
                    ft.Text(
                        f"v{APP_VERSION}  |  Build {BUILD_NUMBER}",
                        color=MUTED,
                        size=10,
                    ),
                ],
            ),
        )

        # IMPORTANT:
        # The custom title bar is the first control in the root Column.
        # It stays visible when render() rebuilds the selected page.
        workspace = ft.Row(
            controls=[
                sidebar,
                ft.Column(
                    controls=[
                        header,
                        ft.Container(
                            content=body,
                            padding=20,
                            expand=True,
                        ),
                        footer,
                    ],
                    expand=True,
                    spacing=0,
                ),
            ],
            expand=True,
            spacing=0,
        )

        self.page.add(
            ft.Column(
                controls=[
                    self.window_manager.title_bar(),
                    workspace,
                ],
                expand=True,
                spacing=0,
            )
        )

        self.page.update()

    def navigate(self, view):
        self.current_view = view
        self.render()

    def build_view(self):
        builders = {
            "Dashboard": self.dashboard_view,
            "Visual Editor": self.visual_editor_view,
            "Code Editor": self.code_editor_view,
            "Preview": self.preview_view,
            "Projects": self.projects_view,
            "Terminal": self.terminal_view,
            "Problems": self.problems_view,
            "Dependencies": self.dependencies_view,
            "Assets": self.assets_view,
            "Build": self.build_view_page,
            "Settings": self.settings_view,
        }

        return builders.get(
            self.current_view,
            self.dashboard_view,
        )()

    def dashboard_view(self):
        projects = [
            p for p in PROJECTS_DIR.iterdir()
            if p.is_dir()
        ]

        top = ft.Row(
            controls=[
                self.stat_card(
                    "PROJECTS",
                    str(len(projects)),
                    "Created workspaces",
                ),
                self.stat_card(
                    "CURRENT VERSION",
                    APP_VERSION,
                    f"Build {BUILD_NUMBER}",
                ),
                self.stat_card(
                    "PLATFORM",
                    "WINDOWS",
                    "Desktop application",
                ),
                self.stat_card(
                    "ENGINE",
                    "FLET",
                    "Python powered",
                ),
            ],
            spacing=12,
        )

        recent = []

        for folder in sorted(
            projects,
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )[:5]:
            recent.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Text("▣", size=20, color=GREEN),
                            ft.Column(
                                controls=[
                                    ft.Text(
                                        folder.name,
                                        color=TEXT,
                                        weight=ft.FontWeight.BOLD,
                                        size=13,
                                    ),
                                    ft.Text(
                                        str(folder),
                                        color=MUTED,
                                        size=10,
                                    ),
                                ],
                                spacing=2,
                                expand=True,
                            ),
                            self.action_button(
                                "Open",
                                lambda e, p=folder: self.open_project(p),
                            ),
                        ],
                    ),
                    padding=10,
                    bgcolor=PANEL_2,
                    border_radius=9,
                )
            )

        if not recent:
            recent = [
                ft.Text(
                    "No projects yet. Create your first project to begin.",
                    color=MUTED,
                )
            ]

        return ft.Column(
            controls=[
                ft.Container(
                    padding=24,
                    border_radius=16,
                    bgcolor="#142019",
                    content=ft.Row(
                        controls=[
                            ft.Column(
                                controls=[
                                    ft.Text(
                                        "BUILD SOMETHING GREAT.",
                                        size=11,
                                        color=GREEN,
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                    ft.Text(
                                        "Your app-building workspace.",
                                        size=25,
                                        color=TEXT,
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                    ft.Text(
                                        "Design visually, edit code, preview and package Windows apps.",
                                        size=12,
                                        color=MUTED,
                                    ),
                                    self.action_button(
                                        "Create New Project  →",
                                        lambda e: self.create_project(),
                                        True,
                                    ),
                                ],
                                spacing=10,
                                expand=True,
                            ),
                            ft.Container(
                                content=ft.Text(
                                    "</>",
                                    size=54,
                                    color=GREEN,
                                    weight=ft.FontWeight.BOLD,
                                ),
                                width=130,
                                height=130,
                                alignment=ft.Alignment.CENTER,
                                bgcolor="#1D2B21",
                                border_radius=20,
                            ),
                        ],
                    ),
                ),
                top,
                ft.Row(
                    controls=[
                        ft.Container(
                            content=ft.Column(
                                controls=[
                                    ft.Text(
                                        "RECENT PROJECTS",
                                        size=12,
                                        color=TEXT,
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                    *recent,
                                ],
                                spacing=10,
                            ),
                            expand=True,
                        ),
                        self.card(
                            ft.Column(
                                controls=[
                                    ft.Text(
                                        "QUICK START",
                                        size=12,
                                        color=GREEN,
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                    self.quick_action(
                                        "＋  New project",
                                        lambda e: self.create_project(),
                                    ),
                                    self.quick_action(
                                        "▤  Visual editor",
                                        lambda e: self.navigate("Visual Editor"),
                                    ),
                                    self.quick_action(
                                        "</>  Code editor",
                                        lambda e: self.navigate("Code Editor"),
                                    ),
                                    self.quick_action(
                                        "▶  Build EXE",
                                        lambda e: self.navigate("Build"),
                                    ),
                                ],
                                spacing=10,
                            ),
                            padding=16,
                        ),
                    ],
                    spacing=12,
                    expand=True,
                ),
            ],
            spacing=14,
            expand=True,
            scroll=ft.ScrollMode.AUTO,
        )

    def stat_card(self, label, value, description):
        return self.card(
            ft.Column(
                controls=[
                    ft.Text(
                        label,
                        size=10,
                        color=MUTED,
                        weight=ft.FontWeight.BOLD,
                    ),
                    ft.Text(
                        value,
                        size=23,
                        color=GREEN,
                        weight=ft.FontWeight.BOLD,
                    ),
                    ft.Text(
                        description,
                        size=10,
                        color=MUTED,
                    ),
                ],
                spacing=5,
            ),
            padding=15,
            expand=True,
        )

    def quick_action(self, label, callback):
        return ft.Container(
            content=ft.Text(label, color=TEXT, size=12),
            bgcolor=PANEL_2,
            padding=11,
            border_radius=8,
            on_click=callback,
        )

    def create_project(self):
        name = (
            self.project_name_input.value.strip()
            or "My Awesome App"
        )

        folder = PROJECTS_DIR / slugify(name)

        if folder.exists():
            self.log(f"Project already exists: {folder.name}")
            self.status_text.value = "Project already exists"
            self.render()
            return

        folder.mkdir(parents=True, exist_ok=True)

        self.design = default_design()
        self.design["name"] = name

        write_json(folder / "design.json", self.design)

        write_json(
            folder / "project.json",
            {
                "name": name,
                "version": APP_VERSION,
                "build": BUILD_NUMBER,
                "created": datetime.now().isoformat(timespec="seconds"),
                "framework": "Flet",
            },
        )

        (folder / "main.py").write_text(
            make_generated_code(self.design),
            encoding="utf-8",
        )

        (folder / "README.md").write_text(
            f"# {name}\n\nCreated with Appitcrat {APP_VERSION}.\n",
            encoding="utf-8",
        )

        (folder / "assets").mkdir(exist_ok=True)

        self.open_project(folder)

    def open_project(self, folder: Path):
        self.current_project = folder

        self.design = read_json(
            folder / "design.json",
            default_design(),
        )

        self.selected_id = (
            self.design.get("components", [{}])[0].get("id")
            if self.design.get("components")
            else None
        )

        self.log(f"Opened project: {folder.name}")
        self.status_text.value = f"Project: {folder.name}"

        self.navigate("Visual Editor")

    def save_project(self):
        if not self.current_project:
            self.status_text.value = "Create or open a project first"
            self.render()
            return

        write_json(
            self.current_project / "design.json",
            self.design,
        )

        project_info = read_json(
            self.current_project / "project.json",
            {},
        )

        project_info.update(
            {
                "name": self.design.get(
                    "name",
                    self.current_project.name,
                ),
                "version": APP_VERSION,
                "build": BUILD_NUMBER,
            }
        )

        write_json(
            self.current_project / "project.json",
            project_info,
        )

        self.status_text.value = "All changes saved"
        self.log("Project design saved.")
        self.page.update()

    def add_component(self, kind):
        if not self.current_project:
            self.status_text.value = "Create a project first"
            self.render()
            return

        number = len(self.design["components"]) + 1

        defaults = {
            "Text": {
                "text": "New Text",
                "size": 20,
                "color": "#202020",
                "background": "transparent",
            },
            "Button": {
                "text": "Click Me",
                "size": 16,
                "color": "#101510",
                "background": GREEN,
            },
            "TextField": {
                "text": "Enter text...",
                "size": 14,
                "color": "#202020",
                "background": "#F1F3F1",
            },
            "Container": {
                "text": "Container",
                "size": 16,
                "color": "#202020",
                "background": "#E8EEE9",
            },
            "Image": {
                "text": "Image placeholder",
                "size": 14,
                "color": "#202020",
                "background": "#DDE5DE",
            },
        }

        item = {
            "id": f"component_{number}",
            "type": kind,
            **defaults[kind],
            "width": 320,
            "height": 58,
        }

        self.design["components"].append(item)
        self.selected_id = item["id"]

        self.save_project()
        self.render()

    def selected_component(self):
        for item in self.design.get("components", []):
            if item.get("id") == self.selected_id:
                return item

        return None

    def update_selected(self, key, value):
        item = self.selected_component()

        if item is not None:
            if key in ("size", "width", "height"):
                try:
                    value = int(value)
                except (TypeError, ValueError):
                    return

            item[key] = value

    def visual_editor_view(self):
        if not self.current_project:
            return self.empty_project_prompt()

        components = self.design.get("components", [])

        palette = ft.Column(
            controls=[
                ft.Text(
                    "COMPONENTS",
                    size=11,
                    color=GREEN,
                    weight=ft.FontWeight.BOLD,
                ),
                *[
                    self.palette_button(name)
                    for name in [
                        "Text",
                        "Button",
                        "TextField",
                        "Container",
                        "Image",
                    ]
                ],
                ft.Divider(color=BORDER),
                ft.Text(
                    "CANVAS",
                    size=11,
                    color=GREEN,
                    weight=ft.FontWeight.BOLD,
                ),
                ft.TextField(
                    label="Width",
                    value=str(self.design.get("width", 420)),
                    dense=True,
                    on_change=lambda e: self.set_canvas_value(
                        "width",
                        e.control.value,
                    ),
                ),
                ft.TextField(
                    label="Height",
                    value=str(self.design.get("height", 760)),
                    dense=True,
                    on_change=lambda e: self.set_canvas_value(
                        "height",
                        e.control.value,
                    ),
                ),
                ft.TextField(
                    label="Background",
                    value=self.design.get("background", "#FFFFFF"),
                    dense=True,
                    on_change=lambda e: self.set_canvas_value(
                        "background",
                        e.control.value,
                    ),
                ),
                self.action_button(
                    "Save Design",
                    lambda e: self.save_project(),
                    True,
                ),
            ],
            spacing=8,
        )

        canvas_items = []

        for item in components:
            canvas_items.append(
                self.preview_component(
                    item,
                    selectable=True,
                )
            )

        canvas = ft.Container(
            content=ft.Column(
                controls=(
                    canvas_items
                    or [
                        ft.Text(
                            "Add components from the left panel.",
                            color=MUTED,
                        )
                    ]
                ),
                spacing=10,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                scroll=ft.ScrollMode.AUTO,
            ),
            width=470,
            bgcolor=self.design.get("background", "#FFFFFF"),
            padding=18,
            border_radius=12,
            border=ft.Border.all(1, BORDER),
            alignment=ft.Alignment.TOP_CENTER,
        )

        selected = self.selected_component()
        props = self.properties_panel(selected)

        return ft.Row(
            controls=[
                self.card(palette, padding=14),
                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Text(
                                        "DESIGN CANVAS",
                                        size=11,
                                        color=TEXT,
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                    ft.Container(expand=True),
                                    self.action_button(
                                        "Save",
                                        lambda e: self.save_project(),
                                        True,
                                    ),
                                ]
                            ),
                            ft.Container(
                                content=canvas,
                                expand=True,
                                alignment=ft.Alignment.TOP_CENTER,
                            ),
                        ],
                        expand=True,
                    ),
                    expand=True,
                ),
                self.card(props, padding=14),
            ],
            spacing=12,
            expand=True,
            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
        )

    def set_canvas_value(self, key, value):
        if key in ("width", "height"):
            try:
                self.design[key] = max(
                    100,
                    min(1600, int(value)),
                )
            except ValueError:
                return
        else:
            self.design[key] = value

    def palette_button(self, name):
        return ft.Button(
            content=ft.Text(
                "＋  " + name,
                color=TEXT,
                size=12,
            ),
            on_click=lambda e, n=name: self.add_component(n),
            bgcolor=PANEL_2,
        )

    def preview_component(self, item, selectable=False):
        kind = item.get("type", "Text")
        value = item.get("text", "")
        color = item.get("color", "#202020")
        bg = item.get("background", "transparent")
        size = item.get("size", 16)

        width = min(int(item.get("width", 320)), 420)
        height = min(int(item.get("height", 58)), 300)

        if kind == "Text":
            child = ft.Text(
                value,
                size=size,
                color=color,
                text_align=ft.TextAlign.CENTER,
            )

        elif kind == "Button":
            child = ft.Button(
                content=ft.Text(value, color=color),
                bgcolor=bg,
            )

        elif kind == "TextField":
            child = ft.TextField(
                label=value,
                width=width,
                dense=True,
            )

        elif kind == "Image":
            child = ft.Column(
                controls=[
                    ft.Text("▧", size=30, color=color),
                    ft.Text(value, color=color, size=11),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=0,
            )

        else:
            child = ft.Text(
                value,
                color=color,
                size=size,
            )

        return ft.Container(
            content=child,
            width=width,
            height=height,
            bgcolor=None if bg == "transparent" else bg,
            alignment=ft.Alignment.CENTER,
            border=(
                ft.Border.all(2, GREEN)
                if selectable and item.get("id") == self.selected_id
                else ft.Border.all(1, "#D8DED9")
            ),
            border_radius=8,
            on_click=(
                lambda e, cid=item.get("id"): self.select_component(cid)
            ) if selectable else None,
        )

    def select_component(self, component_id):
        self.selected_id = component_id
        self.render()

    def properties_panel(self, item):
        if not item:
            return ft.Column(
                controls=[
                    ft.Text(
                        "PROPERTIES",
                        size=11,
                        color=GREEN,
                        weight=ft.FontWeight.BOLD,
                    ),
                    ft.Text(
                        "Select a component on the canvas.",
                        size=12,
                        color=MUTED,
                    ),
                ],
            )

        fields = []

        for key, label in [
            ("text", "Text / Label"),
            ("size", "Font size"),
            ("width", "Width"),
            ("height", "Height"),
            ("color", "Text color"),
            ("background", "Background"),
        ]:
            fields.append(
                ft.TextField(
                    label=label,
                    value=str(item.get(key, "")),
                    dense=True,
                    on_change=lambda e, k=key: self.update_selected(
                        k,
                        e.control.value,
                    ),
                )
            )

        return ft.Column(
            controls=[
                ft.Text(
                    "PROPERTIES",
                    size=11,
                    color=GREEN,
                    weight=ft.FontWeight.BOLD,
                ),
                ft.Text(
                    f"{item.get('type')}  ·  {item.get('id')}",
                    size=10,
                    color=MUTED,
                ),
                *fields,
                self.action_button(
                    "Apply Changes",
                    lambda e: self.save_and_refresh(),
                    True,
                ),
                self.action_button(
                    "Delete Component",
                    lambda e: self.delete_selected(),
                ),
            ],
            spacing=9,
            scroll=ft.ScrollMode.AUTO,
        )

    def save_and_refresh(self):
        self.save_project()
        self.render()

    def delete_selected(self):
        self.design["components"] = [
            x for x in self.design["components"]
            if x.get("id") != self.selected_id
        ]

        self.selected_id = (
            self.design["components"][0]["id"]
            if self.design["components"]
            else None
        )

        self.save_project()
        self.render()

    def empty_project_prompt(self):
        return self.card(
            ft.Column(
                controls=[
                    ft.Text(
                        "No project is open",
                        size=22,
                        color=TEXT,
                        weight=ft.FontWeight.BOLD,
                    ),
                    ft.Text(
                        "Create a project or open one from Projects to use this workspace.",
                        color=MUTED,
                    ),
                    self.action_button(
                        "Create Project",
                        lambda e: self.create_project(),
                        True,
                    ),
                    self.action_button(
                        "Browse Projects",
                        lambda e: self.navigate("Projects"),
                    ),
                ],
                spacing=12,
            ),
            padding=24,
        )

    def code_editor_view(self):
        if not self.current_project:
            return self.empty_project_prompt()

        files = sorted(
            [
                p for p in self.current_project.rglob("*")
                if p.is_file()
                and len(p.relative_to(self.current_project).parts) < 4
            ]
        )

        file_buttons = [
            ft.Container(
                content=ft.Text(
                    str(p.relative_to(self.current_project)),
                    size=11,
                    color=TEXT,
                ),
                padding=8,
                bgcolor=PANEL_2,
                border_radius=6,
                on_click=lambda e, path=p: self.load_code_file(path),
            )
            for p in files
        ]

        return ft.Row(
            controls=[
                self.card(
                    ft.Column(
                        controls=[
                            ft.Text(
                                "EXPLORER",
                                size=11,
                                color=GREEN,
                                weight=ft.FontWeight.BOLD,
                            ),
                            self.action_button(
                                "＋ New Python File",
                                lambda e: self.new_python_file(),
                            ),
                            *file_buttons,
                        ],
                        spacing=8,
                        scroll=ft.ScrollMode.AUTO,
                    ),
                    padding=12,
                ),
                ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Text(
                                    (
                                        str(self.code_file.relative_to(self.current_project))
                                        if self.code_file
                                        else "No file selected"
                                    ),
                                    color=TEXT,
                                    size=12,
                                ),
                                ft.Container(expand=True),
                                self.action_button(
                                    "Save File",
                                    lambda e: self.save_code_file(),
                                    True,
                                ),
                                self.action_button(
                                    "Generate from Design",
                                    lambda e: self.generate_code(),
                                ),
                            ]
                        ),
                        self.code_editor,
                    ],
                    expand=True,
                ),
            ],
            expand=True,
            spacing=12,
        )

    def load_code_file(self, path):
        self.code_file = path

        try:
            self.code_editor.value = path.read_text(
                encoding="utf-8"
            )
        except Exception as exc:
            self.code_editor.value = f"# Could not open file: {exc}"

        self.render()

    def save_code_file(self):
        if not self.code_file:
            return

        self.code_file.write_text(
            self.code_editor.value or "",
            encoding="utf-8",
        )

        self.log(f"Saved {self.code_file.name}")
        self.status_text.value = "File saved"
        self.page.update()

    def new_python_file(self):
        if not self.current_project:
            return

        path = self.current_project / "new_module.py"
        index = 1

        while path.exists():
            path = self.current_project / f"new_module_{index}.py"
            index += 1

        path.write_text(
            "# New Python module\n",
            encoding="utf-8",
        )

        self.load_code_file(path)

    def generate_code(self):
        if not self.current_project:
            return

        target = self.current_project / "main.py"

        target.write_text(
            make_generated_code(self.design),
            encoding="utf-8",
        )

        self.load_code_file(target)
        self.log("Generated main.py from visual design.")

    def preview_view(self):
        if not self.current_project:
            return self.empty_project_prompt()

        return ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text(
                            "LIVE DESIGN PREVIEW",
                            size=12,
                            color=GREEN,
                            weight=ft.FontWeight.BOLD,
                        ),
                        ft.Container(expand=True),
                        self.action_button(
                            "Refresh",
                            lambda e: self.render(),
                        ),
                    ]
                ),
                ft.Container(
                    content=ft.Column(
                        controls=[
                            self.preview_component(item)
                            for item in self.design.get("components", [])
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=12,
                        scroll=ft.ScrollMode.AUTO,
                    ),
                    width=500,
                    expand=True,
                    bgcolor=self.design.get("background", "#FFFFFF"),
                    padding=22,
                    border_radius=14,
                    alignment=ft.Alignment.TOP_CENTER,
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            expand=True,
        )

    def projects_view(self):
        folders = sorted(
            [
                p for p in PROJECTS_DIR.iterdir()
                if p.is_dir()
            ],
            key=lambda p: p.name.lower(),
        )

        rows = []

        for folder in folders:
            info = read_json(folder / "project.json", {})

            rows.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Text("▣", size=24, color=GREEN),
                            ft.Column(
                                controls=[
                                    ft.Text(
                                        info.get("name", folder.name),
                                        color=TEXT,
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                    ft.Text(
                                        f"Flet · {info.get('version', APP_VERSION)} · {folder}",
                                        size=10,
                                        color=MUTED,
                                    ),
                                ],
                                spacing=3,
                                expand=True,
                            ),
                            self.action_button(
                                "Open",
                                lambda e, p=folder: self.open_project(p),
                            ),
                            self.action_button(
                                "Delete",
                                lambda e, p=folder: self.delete_project(p),
                            ),
                        ],
                    ),
                    bgcolor=PANEL,
                    padding=13,
                    border_radius=10,
                )
            )

        return ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text(
                            "PROJECT LIBRARY",
                            size=13,
                            color=GREEN,
                            weight=ft.FontWeight.BOLD,
                        ),
                        ft.Container(expand=True),
                        self.action_button(
                            "＋ New Project",
                            lambda e: self.create_project(),
                            True,
                        ),
                    ]
                ),
                self.project_name_input,
                *(
                    rows
                    if rows
                    else [
                        ft.Text(
                            "Your projects will appear here.",
                            color=MUTED,
                        )
                    ]
                ),
            ],
            spacing=10,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        )

    def delete_project(self, folder):
        # Move projects to a recoverable archive.
        archive = PROJECTS_DIR / "_Archive"
        archive.mkdir(exist_ok=True)

        target = archive / (
            f"{folder.name}_"
            f"{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        )

        try:
            folder.rename(target)

            if self.current_project == folder:
                self.current_project = None

            self.log(f"Moved project to archive: {target.name}")
            self.render()

        except Exception as exc:
            self.log(f"Could not archive project: {exc}")

    def terminal_view(self):
        return ft.Column(
            controls=[
                ft.Text(
                    "OUTPUT CONSOLE",
                    size=12,
                    color=GREEN,
                    weight=ft.FontWeight.BOLD,
                ),
                self.card(
                    ft.Column(
                        controls=[
                            ft.Text(
                                line,
                                size=11,
                                color=GREEN if "Ready" in line else MUTED,
                            )
                            for line in self.log_lines[-100:]
                        ],
                        spacing=5,
                        scroll=ft.ScrollMode.AUTO,
                    ),
                    padding=14,
                    expand=True,
                ),
                ft.Text(
                    "Quick commands",
                    size=11,
                    color=MUTED,
                ),
                ft.Row(
                    controls=[
                        self.action_button(
                            "Python Version",
                            lambda e: self.run_command(
                                [sys.executable, "--version"]
                            ),
                        ),
                        self.action_button(
                            "Flet Version",
                            lambda e: self.run_command(
                                [sys.executable, "-m", "flet", "--version"]
                            ),
                        ),
                        self.action_button(
                            "List Files",
                            lambda e: self.run_command(
                                ["cmd", "/c", "dir"]
                            ),
                        ),
                    ],
                    wrap=True,
                ),
            ],
            expand=True,
        )

    def run_command(self, command):
        def worker():
            try:
                cwd = (
                    self.current_project
                    if self.current_project
                    else ROOT
                )

                result = subprocess.run(
                    command,
                    cwd=cwd,
                    capture_output=True,
                    text=True,
                    timeout=30,
                    shell=False,
                )

                output = (
                    result.stdout or ""
                ) + (
                    result.stderr or ""
                )

                self.log("$ " + " ".join(command))

                for line in output.strip().splitlines()[-35:]:
                    self.log(line)

                self.log(
                    f"Process finished with exit code {result.returncode}"
                )

            except Exception as exc:
                self.log(f"Command error: {exc}")

            self.page.call_from_thread(self.render)

        threading.Thread(
            target=worker,
            daemon=True,
        ).start()

    def problems_view(self):
        problems = []

        if self.current_project:
            for path in self.current_project.glob("*.py"):
                try:
                    compile(
                        path.read_text(encoding="utf-8"),
                        str(path),
                        "exec",
                    )

                except SyntaxError as exc:
                    problems.append(
                        f"{path.name}:{exc.lineno} — {exc.msg}"
                    )

                except Exception as exc:
                    problems.append(
                        f"{path.name} — {exc}"
                    )

        return self.card(
            ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Text(
                                "PROBLEMS",
                                size=12,
                                color=GREEN,
                                weight=ft.FontWeight.BOLD,
                            ),
                            ft.Container(expand=True),
                            self.action_button(
                                "Run Syntax Check",
                                lambda e: self.render(),
                            ),
                        ]
                    ),
                    ft.Text(
                        f"{len(problems)} issue(s) found",
                        color=TEXT,
                        size=14,
                    ),
                    *(
                        [
                            ft.Text(x, color=RED, size=12)
                            for x in problems
                        ]
                        if problems
                        else [
                            ft.Text(
                                "No Python syntax errors found in the project's root files.",
                                color=GREEN,
                                size=12,
                            )
                        ]
                    ),
                ],
                spacing=12,
            ),
            padding=18,
        )

    def search_project(self, e=None):
        if not self.current_project:
            self.log("Open a project before searching.")
            self.render()
            return

        query = self.search_input.value.strip()

        if not query:
            return

        matches = []

        for path in self.current_project.rglob("*"):
            if path.is_file() and path.stat().st_size < 1_000_000:
                try:
                    lines = path.read_text(
                        encoding="utf-8"
                    ).splitlines()

                    for number, line in enumerate(lines, 1):
                        if query.lower() in line.lower():
                            matches.append(
                                f"{path.relative_to(self.current_project)}:"
                                f"{number}: {line.strip()}"
                            )

                except Exception:
                    pass

        self.log(
            f"Search '{query}': {len(matches)} match(es)"
        )

        for match in matches[:50]:
            self.log(match)

        self.navigate("Terminal")

    def dependencies_view(self):
        return self.card(
            ft.Column(
                controls=[
                    ft.Text(
                        "DEPENDENCIES",
                        size=12,
                        color=GREEN,
                        weight=ft.FontWeight.BOLD,
                    ),
                    ft.Text(
                        "Project package list",
                        size=18,
                        color=TEXT,
                        weight=ft.FontWeight.BOLD,
                    ),
                    ft.Text(
                        "Add package names to requirements.txt. "
                        "Install them in your own Python environment.",
                        size=11,
                        color=MUTED,
                    ),
                    self.action_button(
                        "Create requirements.txt",
                        lambda e: self.create_requirements(),
                        True,
                    ),
                    ft.Text(
                        "Recommended base dependency: flet==0.86.5",
                        size=12,
                        color=TEXT,
                    ),
                ],
                spacing=12,
            ),
            padding=18,
        )

    def create_requirements(self):
        if not self.current_project:
            return

        (
            self.current_project / "requirements.txt"
        ).write_text(
            "flet==0.86.5\n",
            encoding="utf-8",
        )

        self.log("Created requirements.txt")
        self.status_text.value = "requirements.txt created"
        self.page.update()

    def assets_view(self):
        if not self.current_project:
            return self.empty_project_prompt()

        assets = self.current_project / "assets"
        assets.mkdir(exist_ok=True)

        files = [
            p for p in assets.rglob("*")
            if p.is_file()
        ]

        return self.card(
            ft.Column(
                controls=[
                    ft.Text(
                        "ASSET LIBRARY",
                        size=12,
                        color=GREEN,
                        weight=ft.FontWeight.BOLD,
                    ),
                    ft.Text(
                        str(assets),
                        size=10,
                        color=MUTED,
                    ),
                    ft.Text(
                        f"{len(files)} asset file(s)",
                        color=TEXT,
                    ),
                    *[
                        ft.Text(
                            str(p.relative_to(self.current_project)),
                            color=MUTED,
                            size=11,
                        )
                        for p in files
                    ],
                    ft.Text(
                        "Place images, icons, fonts and other resources in the assets folder.",
                        color=MUTED,
                        size=11,
                    ),
                ],
                spacing=9,
            ),
            padding=18,
        )

    def build_view_page(self):
        if not self.current_project:
            return self.empty_project_prompt()

        return self.card(
            ft.Column(
                controls=[
                    ft.Text(
                        "WINDOWS BUILD MANAGER",
                        size=12,
                        color=GREEN,
                        weight=ft.FontWeight.BOLD,
                    ),
                    ft.Text(
                        "Package your project as a Windows executable.",
                        size=19,
                        color=TEXT,
                        weight=ft.FontWeight.BOLD,
                    ),
                    ft.Text(
                        "Build configuration",
                        color=MUTED,
                        size=11,
                    ),
                    ft.Text(
                        f"Project: {self.current_project.name}",
                        color=TEXT,
                        size=12,
                    ),
                    ft.Text(
                        f"Version: {APP_VERSION}  ·  Build: {BUILD_NUMBER}",
                        color=TEXT,
                        size=12,
                    ),
                    ft.Text(
                        "Build command: flet pack main.py",
                        color=GREEN,
                        size=12,
                    ),
                    self.action_button(
                        "Generate main.py from Visual Editor",
                        lambda e: self.generate_code(),
                    ),
                    self.action_button(
                        "Build Windows EXE",
                        lambda e: self.build_exe(),
                        True,
                    ),
                    ft.Text(
                        "The build requires Flet Pack / PyInstaller "
                        "to be installed in this Python environment.",
                        color=MUTED,
                        size=11,
                    ),
                ],
                spacing=12,
            ),
            padding=20,
        )

    def build_exe(self):
        if not self.current_project:
            return

        main_file = self.current_project / "main.py"

        if not main_file.exists():
            main_file.write_text(
                make_generated_code(self.design),
                encoding="utf-8",
            )

        self.log("Starting Windows EXE build...")
        self.navigate("Terminal")

        command = [
            "flet",
            "pack",
            "main.py",
            "--name",
            slugify(self.current_project.name),
            "--yes",
            "--product-name",
            self.current_project.name,
            "--product-version",
            APP_VERSION,
            "--company-name",
            "Appitcrat",
        ]

        assets = self.current_project / "assets"

        if assets.exists():
            command.extend(
                [
                    "--add-data",
                    "assets;assets",
                ]
            )

            icon = assets / "logo.ico"

            if icon.exists():
                command.extend(
                    [
                        "--icon",
                        str(icon),
                    ]
                )

        self.run_command(command)

    def settings_view(self):
        return self.card(
            ft.Column(
                controls=[
                    ft.Text(
                        "SETTINGS",
                        size=12,
                        color=GREEN,
                        weight=ft.FontWeight.BOLD,
                    ),
                    ft.Text(
                        "Appitcrat preferences",
                        size=19,
                        color=TEXT,
                        weight=ft.FontWeight.BOLD,
                    ),
                    ft.Text(
                        "Appearance: Dark / Neon Green",
                        color=TEXT,
                    ),
                    ft.Text(
                        f"Application version: {APP_VERSION}",
                        color=TEXT,
                    ),
                    ft.Text(
                        f"Build number: {BUILD_NUMBER}",
                        color=TEXT,
                    ),
                    ft.Text(
                        f"Python: {sys.version.split()[0]}",
                        color=MUTED,
                        size=11,
                    ),
                    ft.Text(
                        f"Flet: {getattr(ft, '__version__', 'installed')}",
                        color=MUTED,
                        size=11,
                    ),
                    self.action_button(
                        "Open Appitcrat Data Folder",
                        lambda e: self.open_data_folder(),
                    ),
                ],
                spacing=12,
            ),
            padding=18,
        )

    def open_data_folder(self):
        try:
            os.startfile(str(DATA_DIR))
        except Exception as exc:
            self.log(f"Could not open data folder: {exc}")


def main(page: ft.Page):
    Appitcrat(page)


if __name__ == "__main__":
    ft.run(main)
