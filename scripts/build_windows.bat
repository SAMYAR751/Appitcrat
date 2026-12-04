
@echo off
setlocal
cd /d "%~dp0\.."

echo =================================
echo       Appitcrat v1.1.0
echo       Windows Build
echo =================================

python -m pip install --upgrade pyinstaller PySide6

if not exist "main.py" (
    echo ERROR: main.py not found!
    pause
    exit /b 1
)

pyinstaller ^
 --noconfirm ^
 --clean ^
 --windowed ^
 --onedir ^
 --name Appitcrat ^
 --add-data "assets;assets" ^
 main.py

if errorlevel 1 (
    echo BUILD FAILED
    pause
    exit /b 1
)

echo BUILD SUCCESSFUL
echo Output: dist\Appitcrat\
pause
