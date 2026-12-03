
# Appitcrat

One App. Multiple Platforms.

Appitcrat is a Python and Flet application builder.

## Features

- Flet project management
- Create new projects
- Add existing projects
- Windows application building
- Android APK building
- Build logs
- Persian and English interface
- Dark and light themes
- JSON-based project storage

## Requirements

- Python 3.13 recommended
- Flet CLI
- Visual Studio with Desktop development with C++ for Windows builds
- JDK 17 and Android SDK for Android builds

## Installation

```bash
python -m venv .venv
```

Windows:

```bat
.venv\Scripts\activate
```

Install dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run

```bash
python -m flet run main.py
```

## Build Windows

```bash
python -m flet build windows
```

## Build Android APK

```bash
python -m flet build apk
```

## Version

1.0.0
