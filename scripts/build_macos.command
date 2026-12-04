
#!/bin/bash
set -e

cd "$(dirname "$0")/.."

echo "================================="
echo "      Appitcrat v1.1.0"
echo "      macOS Build"
echo "================================="

python3 -m pip install --upgrade pyinstaller PySide6

if [ ! -f "main.py" ]; then
    echo "ERROR: main.py not found!"
    exit 1
fi

pyinstaller \
    --noconfirm \
    --clean \
    --windowed \
    --onedir \
    --name Appitcrat \
    --add-data "assets:assets" \
    main.py

echo "BUILD SUCCESSFUL"
echo "Output: dist/Appitcrat.app"
