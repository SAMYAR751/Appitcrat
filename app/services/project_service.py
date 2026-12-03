
import re
from pathlib import Path

from app.core.storage import load_data, save_data


def get_projects():
    return load_data().get("projects", [])


def validate_bundle_id(bundle_id):
    pattern = r"^[a-zA-Z][a-zA-Z0-9_]*(\.[a-zA-Z][a-zA-Z0-9_]*)+$"
    return bool(re.fullmatch(pattern, bundle_id))


def validate_project(location):
    path = Path(location).expanduser().resolve()

    if not path.exists():
        return False, "Project directory does not exist."

    if not path.is_dir():
        return False, "Selected path is not a directory."

    if not (path / "main.py").is_file():
        return False, "main.py was not found."

    return True, "Project is valid."


def add_project(project):
    data = load_data()

    project_path = str(
        Path(project["path"]).expanduser().resolve()
    )

    for existing in data["projects"]:
        if str(Path(existing["path"]).resolve()) == project_path:
            raise ValueError("This project already exists.")

    project["path"] = project_path

    data["projects"].append(project)
    save_data(data)

    return project


def remove_project(project_path):
    data = load_data()

    target = str(Path(project_path).expanduser().resolve())

    data["projects"] = [
        project
        for project in data["projects"]
        if str(Path(project["path"]).resolve()) != target
    ]

    if data.get("selected_project") == target:
        data["selected_project"] = None

    save_data(data)


def create_project(name, location, bundle_id):
    name = name.strip()
    bundle_id = bundle_id.strip()

    if not name:
        raise ValueError("Project name is required.")

    if not validate_bundle_id(bundle_id):
        raise ValueError(
            "Invalid application ID. Example: com.example.myapp"
        )

    root = Path(location).expanduser().resolve()

    if root.exists() and any(root.iterdir()):
        raise ValueError(
            "The destination directory must be empty."
        )

    root.mkdir(parents=True, exist_ok=True)

    safe_name = re.sub(
        r"[^a-zA-Z0-9_]",
        "_",
        name
    )

    main_code = '''import flet as ft


def main(page: ft.Page):
    page.title = "My Flet Application"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 25

    page.add(
        ft.Column(
            controls=[
                ft.Text(
                    "My First App",
                    size=28,
                    weight=ft.FontWeight.BOLD
                ),
                ft.Text("Created with Appitcrat"),
                ft.FilledButton(
                    content=ft.Text("Hello!"),
                    on_click=lambda e: page.open(
                        ft.SnackBar(
                            content=ft.Text("Welcome!")
                        )
                    )
                )
            ],
            spacing=15
        )
    )


if __name__ == "__main__":
    ft.run(main)
'''

    requirements = "flet>=0.86.0,<0.87.0\n"

    pyproject = f'''[project]
name = "{safe_name.lower()}"
version = "1.0.0"
description = "Created with Appitcrat"
requires-python = ">=3.10"
dependencies = [
    "flet>=0.86.0,<0.87.0"
]

[tool.flet]
org = "{bundle_id.rsplit('.', 1)[0]}"
product = "{name}"
company = "Appitcrat"
build_number = 1
'''

    (root / "main.py").write_text(
        main_code,
        encoding="utf-8"
    )

    (root / "requirements.txt").write_text(
        requirements,
        encoding="utf-8"
    )

    (root / "pyproject.toml").write_text(
        pyproject,
        encoding="utf-8"
    )

    (root / "README.md").write_text(
        f"# {name}\n\nCreated with Appitcrat.\n",
        encoding="utf-8"
    )

    project = {
        "name": name,
        "path": str(root),
        "bundle_id": bundle_id,
        "version": "1.0.0"
    }

    try:
        add_project(project)
    except Exception:
        # Keep the generated files if registration fails.
        raise

    return project
