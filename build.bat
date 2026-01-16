@echo off
echo Building Wallpaper Switcher...
pyinstaller --onefile --windowed --name WallpaperSwitcher src/main.py
echo.
copy /Y dist\WallpaperSwitcher.exe WallpaperSwitcher.exe
echo Build complete! WallpaperSwitcher.exe is ready in root directory.
pause
