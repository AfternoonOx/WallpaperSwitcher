# Wallpaper Switcher

## Features

- 🖼️ Cycles through wallpapers in sequential order
- 🌙 Modern dark-themed settings interface
- ⏱️ Configurable switch interval
- 📥 Minimizes to system tray
- 🚀 Optional Windows autostart (launches hidden in tray)
- 💾 Persistent state - remembers position in wallpaper sequence

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Run Application
```bash
python src/main.py
```

This opens the settings GUI. Configure your preferences and click "Hide to Tray" to minimize.

### Run Hidden (Tray Only)
```bash
python src/main.py --hidden
```

Starts the app directly in the system tray without showing the GUI.

## Settings GUI

The modern settings window allows you to configure:

| Setting | Description |
|---------|-------------|
| **Images Folder** | Folder containing your wallpaper images |
| **Switch Interval** | Time in minutes between wallpaper changes |
| **Default Wallpaper** | Wallpaper shown when switching is disabled |
| **Start with Windows** | Toggle to enable/disable autostart |

## System Tray

Right-click the tray icon for options:

| Option | Description |
|--------|-------------|
| **Enable** | Resume wallpaper cycling |
| **Disable** | Stop cycling and show default wallpaper |
| **Settings** | Open the settings window |
| **Exit** | Close the application |

## Configuration

Settings are stored in `config.json`:

```json
{
    "images_folder": "Images",
    "interval_minutes": 30,
    "default_wallpaper": "default.png"
}
```

## Quick Start

1. Place your wallpaper images in the `Images` folder
2. Add a `default.png` image for the disabled state
3. Run `python src/main.py`
4. Adjust settings as needed
5. Click "Hide to Tray" to minimize
6. (Optional) Enable "Start with Windows" for autostart

## Building Executable

```bash
pyinstaller WallpaperSwitcher.spec
```

The executable will be created in the `dist` folder. Copy the executable to the same folder as the `config.json` file.

Or you can just simply run build.bat.