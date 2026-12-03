
import flet as ft

from app.core.storage import load_data, save_data
from app.services.notes_service import NotesService


APP_NAME = "Appitcrat"
APP_VERSION = "1.0.0"

COLORS = {
    "green": "#B7FF35",
    "dark": "#101713",
    "dark_card": "#1B241E",
    "light": "#F4F7F2",
    "white": "#FFFFFF",
    "gray": "#858D88",
}

TEXTS = {
    "fa": {
        "home": "خانه",
        "notes": "یادداشت‌ها",
        "settings": "تنظیمات",
        "about": "درباره برنامه",
        "welcome": "به اپیتکرات خوش آمدید",
        "subtitle": "فضایی ساده برای ثبت ایده‌ها و یادداشت‌ها",
        "new_note": "یادداشت جدید",
        "search": "جستجو در یادداشت‌ها...",
        "title": "عنوان یادداشت",
        "content": "متن یادداشت خود را بنویسید...",
        "save": "ذخیره یادداشت",
        "cancel": "بازگشت",
        "edit": "ویرایش",
        "delete": "حذف",
        "empty": "هنوز یادداشتی ایجاد نکرده‌اید.",
        "settings_title": "تنظیمات برنامه",
        "dark": "حالت تاریک",
        "language": "زبان برنامه",
        "about_title": "درباره Appitcrat",
        "about_text": "Appitcrat یک برنامه چندپلتفرمی با Python و Flet است.",
        "saved": "یادداشت ذخیره شد.",
        "deleted": "یادداشت حذف شد.",
        "all_notes": "همه یادداشت‌ها",
        "count": "تعداد یادداشت‌ها",
        "not_found": "یادداشتی پیدا نشد.",
        "version": "نسخه برنامه",
    },
    "en": {
        "home": "Home",
        "notes": "Notes",
        "settings": "Settings",
        "about": "About",
        "welcome": "Welcome to Appitcrat",
        "subtitle": "A simple space for your ideas and notes",
        "new_note": "New note",
        "search": "Search notes...",
        "title": "Note title",
        "content": "Write your note here...",
        "save": "Save note",
        "cancel": "Back",
        "edit": "Edit",
        "delete": "Delete",
        "empty": "You haven't created any notes yet.",
        "settings_title": "Application settings",
        "dark": "Dark mode",
        "language": "Application language",
        "about_title": "About Appitcrat",
        "about_text": "Appitcrat is a cross-platform application built with Python and Flet.",
        "saved": "Note saved.",
        "deleted": "Note deleted.",
        "all_notes": "All notes",
        "count": "Notes count",
        "not_found": "No notes found.",
        "version": "Application version",
    }
}


def main(page: ft.Page):

    data = load_data()
    settings = data["settings"]

    language = settings.get("language", "fa")
    dark_mode = settings.get("dark_mode", True)

    current_view = "home"
    search_query = ""

    page.title = APP_NAME
    page.padding = 20
    page.spacing = 15
    page.theme = ft.Theme(
        color_scheme_seed=COLORS["green"]
    )
    page.dark_theme = ft.Theme(
        color_scheme_seed=COLORS["green"]
    )

    def t(key):
        return TEXTS[language].get(key, key)

    def save_settings():
        current = load_data()
        current["settings"] = {
            "language": language,
            "dark_mode": dark_mode
        }
        save_data(current)

    def apply_theme():
        page.theme_mode = (
            ft.ThemeMode.DARK
            if dark_mode
            else ft.ThemeMode.LIGHT
        )
        page.bgcolor = (
            COLORS["dark"]
            if dark_mode
            else COLORS["light"]
        )

    def notify(message):
        page.open(
            ft.SnackBar(
                content=ft.Text(message)
            )
        )

    def navigate(view):
        nonlocal current_view
        current_view = view
        render()

    def create_header():
        return ft.Row(
            controls=[
                ft.Column(
                    controls=[
                        ft.Text(
                            "Appitcrat",
                            size=27,
                            weight=ft.FontWeight.BOLD,
                            color=COLORS["green"]
                        ),
                        ft.Text(
                            "اپیتکرات",
                            size=12,
                            color=COLORS["gray"]
                        )
                    ],
                    spacing=0
                ),
                ft.Container(expand=True),
                ft.Text(
                    APP_VERSION,
                    size=12,
                    color=COLORS["gray"]
                )
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN
        )

    def create_navigation():
        items = [
            ("home", t("home")),
            ("settings", t("settings")),
            ("about", t("about")),
        ]

        return ft.Row(
            controls=[
                (
                    ft.FilledButton(
                        text=label,
                        on_click=lambda e, v=view: navigate(v)
                    )
                    if current_view == view
                    else ft.OutlinedButton(
                        text=label,
                        on_click=lambda e, v=view: navigate(v)
                    )
                )
                for view, label in items
            ],
            wrap=True,
            spacing=8
        )

    def create_note_card(note):
        title = note.get("title", "بدون عنوان")
        content = note.get("content", "")

        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Text(
                                title,
                                size=17,
                                weight=ft.FontWeight.BOLD,
                                expand=True
                            ),
                            ft.TextButton(
                                t("edit"),
                                on_click=lambda e, n=note: open_editor(n)
                            ),
                            ft.TextButton(
                                t("delete"),
                                on_click=lambda e, n=note: delete_note(n["id"])
                            )
                        ],
                        wrap=True
                    ),
                    ft.Text(
                        content,
                        size=13,
                        color=COLORS["gray"],
                        max_lines=4,
                        overflow=ft.TextOverflow.ELLIPSIS
                    )
                ],
                spacing=8
            ),
            padding=15,
            border=ft.border.all(
                1,
                "#39463C" if dark_mode else "#D9E1D8"
            ),
            border_radius=14
        )

    def delete_note(note_id):
        if NotesService.delete(note_id):
            notify(t("deleted"))
            render()

    def open_editor(note=None):

        title_field = ft.TextField(
            label=t("title"),
            value=note["title"] if note else "",
            autofocus=True
        )

        content_field = ft.TextField(
            label=t("content"),
            value=note["content"] if note else "",
            multiline=True,
            min_lines=8,
            max_lines=15,
            expand=True
        )

        def save_note(e):
            title = title_field.value or ""
            content = content_field.value or ""

            if not title.strip() and not content.strip():
                notify(
                    "ابتدا عنوان یا متن یادداشت را وارد کنید."
                    if language == "fa"
                    else "Enter a title or note content first."
                )
                return

            if note:
                NotesService.update(
                    note["id"],
                    title,
                    content
                )
            else:
                NotesService.create(
                    title,
                    content
                )

            notify(t("saved"))
            navigate("home")

        page.controls.clear()

        page.add(
            ft.Column(
                controls=[
                    create_header(),
                    ft.Divider(),
                    ft.Text(
                        t("edit") if note else t("new_note"),
                        size=23,
                        weight=ft.FontWeight.BOLD
                    ),
                    title_field,
                    content_field,
                    ft.Row(
                        controls=[
                            ft.FilledButton(
                                t("save"),
                                on_click=save_note
                            ),
                            ft.OutlinedButton(
                                t("cancel"),
                                on_click=lambda e: navigate("home")
                            )
                        ],
                        wrap=True
                    )
                ],
                spacing=15,
                expand=True,
                scroll=ft.ScrollMode.AUTO
            )
        )

        page.update()

    def render_home():

        notes = NotesService.get_all()

        filtered = [
            note for note in notes
            if search_query.lower() in (
                note.get("title", "") +
                " " +
                note.get("content", "")
            ).lower()
        ]

        content = [
            ft.Text(
                t("welcome"),
                size=25,
                weight=ft.FontWeight.BOLD
            ),
            ft.Text(
                t("subtitle"),
                color=COLORS["gray"]
            ),
            ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Column(
                            controls=[
                                ft.Text(
                                    t("count"),
                                    size=12,
                                    color=COLORS["gray"]
                                ),
                                ft.Text(
                                    str(len(notes)),
                                    size=28,
                                    weight=ft.FontWeight.BOLD,
                                    color=COLORS["green"]
                                )
                            ],
                            spacing=4
                        )
                    ]
                ),
                bgcolor=COLORS["dark_card"] if dark_mode else "#E7EDE4",
                padding=18,
                border_radius=14
            ),
            ft.Row(
                controls=[
                    ft.Text(
                        t("all_notes"),
                        size=20,
                        weight=ft.FontWeight.BOLD,
                        expand=True
                    ),
                    ft.FilledButton(
                        t("new_note"),
                        on_click=lambda e: open_editor()
                    )
                ],
                wrap=True
            )
        ]

        search_field = ft.TextField(
            hint_text=t("search"),
            value=search_query,
            on_change=lambda e: update_search(e.control.value)
        )

        content.append(search_field)

        if not filtered:
            content.append(
                ft.Container(
                    content=ft.Text(
                        t("empty") if not notes else t("not_found"),
                        color=COLORS["gray"],
                        text_align=ft.TextAlign.CENTER
                    ),
                    padding=30,
                    alignment=ft.Alignment.CENTER
                )
            )
        else:
            for note in filtered:
                content.append(create_note_card(note))

        return content

    def update_search(value):
        nonlocal search_query
        search_query = value
        render()

    def render_settings():

        def change_theme(e):
            nonlocal dark_mode
            dark_mode = e.control.value
            save_settings()
            apply_theme()
            render()

        def change_language(lang):
            nonlocal language
            language = lang
            save_settings()
            render()

        return [
            ft.Text(
                t("settings_title"),
                size=24,
                weight=ft.FontWeight.BOLD
            ),
            ft.Switch(
                label=t("dark"),
                value=dark_mode,
                on_change=change_theme
            ),
            ft.Text(
                t("language"),
                size=17,
                weight=ft.FontWeight.BOLD
            ),
            ft.Row(
                controls=[
                    ft.OutlinedButton(
                        "فارسی",
                        on_click=lambda e: change_language("fa")
                    ),
                    ft.OutlinedButton(
                        "English",
                        on_click=lambda e: change_language("en")
                    )
                ],
                wrap=True
            )
        ]

    def render_about():

        return [
            ft.Text(
                t("about_title"),
                size=25,
                weight=ft.FontWeight.BOLD
            ),
            ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text(
                            "Appitcrat",
                            size=30,
                            weight=ft.FontWeight.BOLD,
                            color=COLORS["green"]
                        ),
                        ft.Text(t("about_text")),
                        ft.Divider(),
                        ft.Text(
                            f"{t('version')}: {APP_VERSION}"
                        ),
                        ft.Text(
                            "Python + Flet",
                            color=COLORS["gray"]
                        ),
                        ft.Text(
                            "com.appitcrat.app",
                            color=COLORS["gray"]
                        )
                    ],
                    spacing=12
                ),
                padding=22,
                border_radius=16,
                border=ft.border.all(
                    1,
                    "#39463C" if dark_mode else "#D9E1D8"
                )
            )
        ]

    def render():

        apply_theme()
        page.controls.clear()

        body = [
            create_header(),
            ft.Divider(),
            create_navigation(),
            ft.Divider()
        ]

        if current_view == "home":
            body.extend(render_home())

        elif current_view == "settings":
            body.extend(render_settings())

        elif current_view == "about":
            body.extend(render_about())

        page.add(
            ft.Column(
                controls=body,
                spacing=16,
                expand=True,
                scroll=ft.ScrollMode.AUTO
            )
        )

        page.update()

    render()


if __name__ == "__main__":
    ft.run(main)
