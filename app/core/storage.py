
import json
import os
from pathlib import Path


def get_app_directory():
    if os.name == "nt":
        base = Path(
            os.environ.get("APPDATA", Path.home())
        )
    else:
        base = Path(
            os.environ.get(
                "XDG_DATA_HOME",
                Path.home() / ".local" / "share"
            )
        )

    directory = base / "Appitcrat"
    directory.mkdir(parents=True, exist_ok=True)

    return directory


APP_DIRECTORY = get_app_directory()
DATA_FILE = APP_DIRECTORY / "data.json"


DEFAULT_DATA = {
    "language": "fa",
    "theme": "dark",
    "selected_project": None,
    "projects": []
}


def load_data():
    if not DATA_FILE.exists():
        save_data(DEFAULT_DATA)
        return DEFAULT_DATA.copy()

    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            return DEFAULT_DATA.copy()

        for key, value in DEFAULT_DATA.items():
            data.setdefault(key, value)

        if not isinstance(data["projects"], list):
            data["projects"] = []

        return data

    except (OSError, json.JSONDecodeError):
        return DEFAULT_DATA.copy()


def save_data(data):
    APP_DIRECTORY.mkdir(parents=True, exist_ok=True)

    temporary = DATA_FILE.with_suffix(".tmp")

    with temporary.open("w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            ensure_ascii=False,
            indent=4
        )
        file.flush()
        os.fsync(file.fileno())

    temporary.replace(DATA_FILE)
