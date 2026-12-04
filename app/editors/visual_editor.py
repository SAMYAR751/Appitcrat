
from __future__ import annotations

import copy
import json
import uuid
from pathlib import Path

import flet as ft


# =========================================================
# APPITCRAT VISUAL EDITOR v1.1.0
# BoxZero
# =========================================================

APP_NAME = "Appitcrat"
VERSION = "1.1.0"

BG = "#090E0B"
PANEL = "#111A14"
PANEL2 = "#17231A"
GREEN = "#B7FF35"
TEXT = "#F0F5EF"
MUTED = "#829087"
RED = "#FF5C64"

DESIGN_FILE = Path("design.json")


# =========================================================
# COMPONENT DEFINITIONS
# =========================================================

COMPONENTS = {
    "Button": {
        "description": "A clickable button that performs an action.",
        "text": "Click Me",
        "width": 150,
        "height": 48,
        "background": GREEN,
        "color": BG,
        "radius": 10,
        "action": "Show message",
    },
    "Text": {
        "description": "Displays text inside the application.",
        "text": "Hello World!",
        "width": 200,
        "height": 40,
        "background": "transparent",
        "color": TEXT,
        "radius": 0,
        "action": "None",
    },
    "Container": {
        "description": "A layout container for grouping components.",
        "text": "Container",
        "width": 220,
        "height": 100,
        "background": PANEL2,
        "color": TEXT,
        "radius": 12,
        "action": "None",
    },
    "List": {
        "description": "Displays a collection of items in a vertical list.",
        "text": "First item\nSecond item\nThird item",
        "width": 250,
        "height": 140,
        "background": PANEL2,
        "color": TEXT,
        "radius": 10,
        "action": "None",
    },
    "Checkbox": {
        "description": "Allows users to select or deselect an option.",
        "text": "Accept terms",
        "width": 220,
        "height": 45,
        "background": "transparent",
        "color": TEXT,
        "radius": 5,
        "action": "Change value",
    },
    "Switch": {
        "description": "A toggle control for enabling or disabling a setting.",
        "text": "Enable notifications",
        "width": 240,
        "height": 45,
        "background": "transparent",
        "color": TEXT,
        "radius": 5,
        "action": "Toggle value",
    },
    "Dropdown": {
        "description": "Allows users to select an option from a list.",
        "text": "Option 1, Option 2, Option 3",
        "width": 230,
        "height": 48,
        "background": PANEL2,
        "color": TEXT,
        "radius": 8,
        "action": "Select option",
    },
    "Slider": {
        "description": "Allows users to select a numeric value.",
        "text": "50",
        "width": 230,
        "height": 55,
        "background": "transparent",
        "color": GREEN,
        "radius": 5,
        "action": "Change value",
    },
    "Image": {
        "description": "Displays an image from a local path or URL.",
        "text": "",
        "width": 180,
        "height": 120,
        "background": PANEL2,
        "color": TEXT,
        "radius": 8,
        "action": "None",
    },
}


# =========================================================
# EDITOR
# =========================================================

class VisualEditor:

    def __init__(self, page: ft.Page):

        self.page = page

        self.page.title = "Appitcrat Visual Editor"
        self.page.bgcolor = BG
        self.page.padding = 0
        self.page.theme_mode = ft.ThemeMode.DARK

        self.components = []
        self.selected_id = None

        self.history = []
        self.history_index = -1

        self.clipboard = None

        self.active_tab = "General"
        self.show_grid = True

        self.status = ft.Text(
            "Ready",
            color=MUTED,
            size=11,
        )

        self.canvas = ft.Column(
            spacing=12,
            scroll=ft.ScrollMode.AUTO,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        )

        self.tree = ft.Column(
            spacing=4,
            scroll=ft.ScrollMode.AUTO,
        )

        self.properties = ft.Column(
            spacing=12,
            scroll=ft.ScrollMode.AUTO,
        )

        self.component_panel = ft.Column(
            spacing=7,
            scroll=ft.ScrollMode.AUTO,
        )

        self.canvas_width = 650

        self.save_history()

        self.build_interface()
        self.render_all()

    # =====================================================
    # HELPERS
    # =====================================================

    def uid(self):
        return str(uuid.uuid4())[:8]

    def get_selected(self):

        for component in self.components:

            if component["id"] == self.selected_id:
                return component

        return None

    def set_status(self, message):

        self.status.value = message
        self.page.update()

    def create_component(self, component_type):

        if component_type not in COMPONENTS:
            return

        data = copy.deepcopy(COMPONENTS[component_type])

        data.update({
            "id": self.uid(),
            "type": component_type,
            "name": component_type,
        })

        self.components.append(data)

        self.selected_id = data["id"]

        self.save_history()
        self.render_all()

        self.set_status(f"{component_type} added")

    # =====================================================
    # HISTORY
    # =====================================================

    def save_history(self):

        snapshot = copy.deepcopy(self.components)

        self.history = self.history[:self.history_index + 1]

        self.history.append(snapshot)

        self.history_index += 1

        if len(self.history) > 60:

            self.history.pop(0)
            self.history_index -= 1

    def undo(self, e=None):

        if self.history_index <= 0:
            return

        self.history_index -= 1

        self.components = copy.deepcopy(
            self.history[self.history_index]
        )

        if self.selected_id not in [
            item["id"] for item in self.components
        ]:
            self.selected_id = None

        self.render_all()
        self.set_status("Undo completed")

    def redo(self, e=None):

        if self.history_index >= len(self.history) - 1:
            return

        self.history_index += 1

        self.components = copy.deepcopy(
            self.history[self.history_index]
        )

        self.render_all()
        self.set_status("Redo completed")

    # =====================================================
    # CLIPBOARD
    # =====================================================

    def copy_component(self, e=None):

        selected = self.get_selected()

        if not selected:
            return

        self.clipboard = copy.deepcopy(selected)

        self.set_status("Component copied")

    def paste_component(self, e=None):

        if not self.clipboard:
            return

        item = copy.deepcopy(self.clipboard)

        item["id"] = self.uid()
        item["name"] = item["name"] + " Copy"

        self.components.append(item)
        self.selected_id = item["id"]

        self.save_history()
        self.render_all()

        self.set_status("Component pasted")

    def duplicate_component(self, e=None):

        selected = self.get_selected()

        if not selected:
            return

        item = copy.deepcopy(selected)

        item["id"] = self.uid()
        item["name"] = item["name"] + " Copy"

        self.components.append(item)
        self.selected_id = item["id"]

        self.save_history()
        self.render_all()

        self.set_status("Component duplicated")

    def delete_component(self, e=None):

        if not self.selected_id:
            return

        self.components = [
            item
            for item in self.components
            if item["id"] != self.selected_id
        ]

        self.selected_id = None

        self.save_history()
        self.render_all()

        self.set_status("Component deleted")

    # =====================================================
    # SAVE / LOAD
    # =====================================================

    def save_design(self, e=None):

        data = {
            "app": APP_NAME,
            "version": VERSION,
            "components": self.components,
        }

        try:

            DESIGN_FILE.write_text(
                json.dumps(
                    data,
                    indent=4,
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )

            self.set_status(
                f"Design saved: {DESIGN_FILE.resolve()}"
            )

        except Exception as error:

            self.set_status(f"Save failed: {error}")

    def load_design(self, e=None):

        if not DESIGN_FILE.exists():

            self.set_status("design.json not found")
            return

        try:

            data = json.loads(
                DESIGN_FILE.read_text(encoding="utf-8")
            )

            loaded = data.get("components", [])

            if not isinstance(loaded, list):
                raise ValueError("Invalid components data")

            self.components = loaded
            self.selected_id = None

            self.save_history()
            self.render_all()

            self.set_status("Design loaded")

        except Exception as error:

            self.set_status(f"Load failed: {error}")

    # =====================================================
    # PROPERTIES
    # =====================================================

    def update_property(self, key, value):

        selected = self.get_selected()

        if not selected:
            return

        selected[key] = value

        self.render_canvas()
        self.render_tree()

    def property_field(
        self,
        label,
        key,
        value,
        numeric=False,
    ):

        field = ft.TextField(
            label=label,
            value=str(value),
            dense=True,
            text_size=12,
            bgcolor=PANEL2,
            border_color=PANEL2,
            focused_border_color=GREEN,
        )

        def changed(e):

            new_value = e.control.value

            if numeric:

                try:
                    new_value = float(new_value)

                    if new_value.is_integer():
                        new_value = int(new_value)

                except ValueError:
                    return

            self.update_property(key, new_value)

        field.on_change = changed

        return field

    def property_tabs(self):

        return ft.Row(
            controls=[
                ft.TextButton(
                    "General",
                    on_click=lambda e: self.change_tab("General"),
                ),
                ft.TextButton(
                    "Style",
                    on_click=lambda e: self.change_tab("Style"),
                ),
                ft.TextButton(
                    "Behavior",
                    on_click=lambda e: self.change_tab("Behavior"),
                ),
                ft.TextButton(
                    "Description",
                    on_click=lambda e: self.change_tab("Description"),
                ),
            ],
            spacing=0,
            wrap=True,
        )

    def change_tab(self, tab):

        self.active_tab = tab
        self.render_properties()

    def render_properties(self):

        self.properties.controls.clear()

        selected = self.get_selected()

        if not selected:

            self.properties.controls.append(
                ft.Text(
                    "Select a component to edit its properties.",
                    color=MUTED,
                    size=12,
                )
            )

            return

        self.properties.controls.extend([
            ft.Text(
                f"{selected['type']} Properties",
                size=18,
                weight=ft.FontWeight.BOLD,
                color=GREEN,
            ),
            self.property_tabs(),
            ft.Divider(color=PANEL2),
        ])

        tab = self.active_tab

        if tab == "General":

            self.properties.controls.extend([
                self.property_field(
                    "Component Name",
                    "name",
                    selected.get("name", ""),
                ),
                self.property_field(
                    "Component ID",
                    "id",
                    selected["id"],
                ),
                self.property_field(
                    "Text / Content",
                    "text",
                    selected.get("text", ""),
                ),
                self.property_field(
                    "Width",
                    "width",
                    selected.get("width", 200),
                    True,
                ),
                self.property_field(
                    "Height",
                    "height",
                    selected.get("height", 50),
                    True,
                ),
            ])

        elif tab == "Style":

            self.properties.controls.extend([
                self.property_field(
                    "Background Color",
                    "background",
                    selected.get("background", PANEL2),
                ),
                self.property_field(
                    "Text Color",
                    "color",
                    selected.get("color", TEXT),
                ),
                self.property_field(
                    "Border Radius",
                    "radius",
                    selected.get("radius", 8),
                    True,
                ),
            ])

        elif tab == "Behavior":

            self.properties.controls.extend([
                ft.Text(
                    "On Interaction",
                    color=GREEN,
                    size=12,
                    weight=ft.FontWeight.BOLD,
                ),
                self.property_field(
                    "Action",
                    "action",
                    selected.get("action", "None"),
                ),
                ft.Text(
                    "Available actions: None, Show message, "
                    "Change value, Toggle value, Select option.",
                    color=MUTED,
                    size=11,
                ),
            ])

        elif tab == "Description":

            self.properties.controls.extend([
                ft.Text(
                    "Component Description",
                    color=GREEN,
                    size=12,
                    weight=ft.FontWeight.BOLD,
                ),
                ft.TextField(
                    value=selected.get("description", ""),
                    multiline=True,
                    min_lines=4,
                    max_lines=8,
                    text_size=12,
                    bgcolor=PANEL2,
                    border_color=PANEL2,
                    on_change=lambda e: self.update_property(
                        "description",
                        e.control.value,
                    ),
                ),
                ft.Text(
                    "This description is saved with the design.",
                    color=MUTED,
                    size=11,
                ),
            ])

    # =====================================================
    # COMPONENT TREE
    # =====================================================

    def render_tree(self):

        self.tree.controls.clear()

        for item in self.components:

            selected = item["id"] == self.selected_id

            self.tree.controls.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Text(
                                "◈",
                                color=GREEN,
                                size=14,
                            ),
                            ft.Text(
                                item.get("name", item["type"]),
                                color=TEXT,
                                size=12,
                                expand=True,
                            ),
                            ft.Text(
                                item["type"],
                                color=MUTED,
                                size=10,
                            ),
                        ],
                    ),
                    padding=9,
                    bgcolor=PANEL2 if selected else BG,
                    border_radius=7,
                    on_click=lambda e, cid=item["id"]: self.select_component(cid),
                )
            )

    def select_component(self, component_id):

        self.selected_id = component_id

        self.render_all()

    # =====================================================
    # LIVE PREVIEW
    # =====================================================

    def preview_control(self, item):

        component_type = item["type"]

        content = None

        if component_type == "Button":

            content = ft.ElevatedButton(
                item.get("text", "Button"),
                on_click=lambda e: self.preview_action(item),
            )

        elif component_type == "Text":

            content = ft.Text(
                item.get("text", ""),
                color=item.get("color", TEXT),
                size=16,
            )

        elif component_type == "Container":

            content = ft.Text(
                item.get("text", "Container"),
                color=item.get("color", TEXT),
            )

        elif component_type == "List":

            content = ft.Column(
                controls=[
                    ft.Text(
                        "• " + line,
                        color=item.get("color", TEXT),
                        size=13,
                    )
                    for line in item.get("text", "").splitlines()
                    if line.strip()
                ],
                spacing=8,
            )

        elif component_type == "Checkbox":

            content = ft.Checkbox(
                label=item.get("text", ""),
                active_color=GREEN,
                value=False,
            )

        elif component_type == "Switch":

            content = ft.Switch(
                label=item.get("text", ""),
                active_color=GREEN,
                value=False,
            )

        elif component_type == "Dropdown":

            options = [
                line.strip()
                for line in item.get("text", "").split(",")
                if line.strip()
            ]

            content = ft.Column(
                controls=[
                    ft.Text(
                        "▼ " + (
                            options[0]
                            if options
                            else "Select an option"
                        ),
                        color=item.get("color", TEXT),
                    ),
                    ft.Text(
                        "Options: " + ", ".join(options),
                        color=MUTED,
                        size=10,
                    ),
                ],
                spacing=5,
            )

        elif component_type == "Slider":

            try:
                slider_value = float(item.get("text", "50"))
            except ValueError:
                slider_value = 50

            content = ft.Slider(
                min=0,
                max=100,
                value=max(0, min(100, slider_value)),
                active_color=GREEN,
            )

        elif component_type == "Image":

            image_source = item.get("text", "").strip()

            if image_source.startswith(("http://", "https://")):

                content = ft.Image(
                    src=image_source,
                    width=160,
                    height=100,
                    fit=ft.ImageFit.CONTAIN,
                )

            elif image_source and Path(image_source).is_file():

                content = ft.Image(
                    src=image_source,
                    width=160,
                    height=100,
                    fit=ft.ImageFit.CONTAIN,
                )

            else:

                content = ft.Column(
                    controls=[
                        ft.Text("▧", size=35, color=GREEN),
                        ft.Text(
                            "Image placeholder",
                            color=MUTED,
                            size=11,
                        ),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                )

        else:

            content = ft.Text(
                item.get("text", ""),
                color=TEXT,
            )

        width = self.safe_number(item.get("width"), 200)
        height = self.safe_number(item.get("height"), 50)
        radius = self.safe_number(item.get("radius"), 8)

        background = item.get("background", PANEL2)

        selected = item["id"] == self.selected_id

        return ft.Container(
            content=content,
            width=width,
            height=height,
            bgcolor=(
                None
                if background == "transparent"
                else background
            ),
            border_radius=radius,
            padding=10,
            alignment=ft.Alignment.CENTER,
            border=(
                ft.Border.all(2, GREEN)
                if selected
                else None
            ),
            on_click=lambda e, cid=item["id"]: self.select_component(cid),
        )

    def safe_number(self, value, default):

        try:
            return max(1, float(value))
        except (ValueError, TypeError):
            return default

    def preview_action(self, item):

        action = item.get("action", "None")

        if action == "Show message":

            self.set_status(
                f"Preview: {item.get('text', 'Button')} clicked"
            )

        else:

            self.set_status(
                f"Preview action: {action}"
            )

    def render_canvas(self):

        self.canvas.controls.clear()

        for item in self.components:

            self.canvas.controls.append(
                self.preview_control(item)
            )

        if not self.components:

            self.canvas.controls.append(
                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Text(
                                "＋",
                                color=GREEN,
                                size=45,
                            ),
                            ft.Text(
                                "Your canvas is empty",
                                color=TEXT,
                                size=16,
                                weight=ft.FontWeight.BOLD,
                            ),
                            ft.Text(
                                "Add components from the left panel.",
                                color=MUTED,
                                size=12,
                            ),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=8,
                    ),
                    padding=60,
                )
            )

    # =====================================================
    # COMPONENT PANEL
    # =====================================================

    def render_component_panel(self):

        self.component_panel.controls.clear()

        for name in COMPONENTS:

            self.component_panel.controls.append(
                ft.Container(
                    content=ft.Row(
                        controls=[
                            ft.Text(
                                "+",
                                color=GREEN,
                                size=18,
                            ),
                            ft.Text(
                                name,
                                color=TEXT,
                                size=12,
                            ),
                        ],
                        spacing=10,
                    ),
                    bgcolor=PANEL2,
                    padding=10,
                    border_radius=8,
                    on_click=lambda e, n=name: self.create_component(n),
                )
            )

    # =====================================================
    # TOOLBAR
    # =====================================================

    def toolbar(self):

        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Text(
                        "VISUAL EDITOR",
                        color=GREEN,
                        size=14,
                        weight=ft.FontWeight.BOLD,
                    ),
                    ft.Text(
                        "v1.1.0",
                        color=MUTED,
                        size=11,
                    ),
                    ft.Container(expand=True),

                    ft.TextButton(
                        "Undo",
                        on_click=self.undo,
                    ),
                    ft.TextButton(
                        "Redo",
                        on_click=self.redo,
                    ),
                    ft.TextButton(
                        "Copy",
                        on_click=self.copy_component,
                    ),
                    ft.TextButton(
                        "Paste",
                        on_click=self.paste_component,
                    ),
                    ft.TextButton(
                        "Duplicate",
                        on_click=self.duplicate_component,
                    ),
                    ft.TextButton(
                        "Delete",
                        on_click=self.delete_component,
                    ),
                    ft.TextButton(
                        "Save",
                        on_click=self.save_design,
                    ),
                    ft.TextButton(
                        "Load",
                        on_click=self.load_design,
                    ),
                ],
                wrap=True,
                spacing=4,
            ),
            padding=12,
            bgcolor=PANEL,
        )

    # =====================================================
    # GRID / ALIGNMENT
    # =====================================================

    def toggle_grid(self, e):

        self.show_grid = not self.show_grid

        self.render_all()

    def grid_background(self):

        if not self.show_grid:
            return BG

        return BG

    # =====================================================
    # MAIN INTERFACE
    # =====================================================

    def build_interface(self):

        left_panel = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text(
                        "COMPONENTS",
                        color=GREEN,
                        size=12,
                        weight=ft.FontWeight.BOLD,
                    ),
                    self.component_panel,
                    ft.Divider(color=PANEL2),
                    ft.Text(
                        "COMPONENT TREE",
                        color=GREEN,
                        size=12,
                        weight=ft.FontWeight.BOLD,
                    ),
                    self.tree,
                ],
                spacing=12,
                scroll=ft.ScrollMode.AUTO,
            ),
            width=220,
            padding=12,
            bgcolor=PANEL,
        )

        center_panel = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Text(
                                "DESIGN CANVAS",
                                color=GREEN,
                                size=12,
                                weight=ft.FontWeight.BOLD,
                            ),
                            ft.Container(expand=True),
                            ft.TextButton(
                                "Grid",
                                on_click=self.toggle_grid,
                            ),
                        ]
                    ),
                    ft.Container(
                        content=self.canvas,
                        bgcolor=BG,
                        padding=25,
                        expand=True,
                        border_radius=12,
                    ),
                ],
                expand=True,
                spacing=10,
            ),
            expand=True,
            padding=15,
        )

        right_panel = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Text(
                        "PROPERTIES",
                        color=GREEN,
                        size=12,
                        weight=ft.FontWeight.BOLD,
                    ),
                    self.properties,
                ],
                spacing=12,
                scroll=ft.ScrollMode.AUTO,
            ),
            width=285,
            padding=14,
            bgcolor=PANEL,
        )

        self.main_layout = ft.Row(
            controls=[
                left_panel,
                center_panel,
                right_panel,
            ],
            expand=True,
            spacing=0,
        )

        self.page.add(
            ft.Column(
                controls=[
                    self.toolbar(),
                    self.main_layout,
                    ft.Container(
                        content=self.status,
                        padding=8,
                        bgcolor=PANEL,
                    ),
                ],
                expand=True,
                spacing=0,
            )
        )

    # =====================================================
    # REFRESH
    # =====================================================

    def render_all(self):

        self.render_component_panel()
        self.render_tree()
        self.render_canvas()
        self.render_properties()

        self.page.update()


# =========================================================
# FLET ENTRY POINT
# =========================================================

def main(page: ft.Page):

    VisualEditor(page)


if __name__ == "__main__":

    ft.run(main)
