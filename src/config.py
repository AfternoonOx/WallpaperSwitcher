import json
from pathlib import Path
from dataclasses import dataclass


@dataclass
class AppConfig:
    images_folder: Path
    interval_minutes: int
    default_wallpaper: Path
    base_path: Path


class ConfigLoader:
    def __init__(self, config_path: Path):
        self._config_path = config_path

    def load(self) -> AppConfig:
        with open(self._config_path, 'r') as f:
            data = json.load(f)
        
        base_path = self._config_path.parent
        images_folder = base_path / data['images_folder']
        default_wallpaper = images_folder / data['default_wallpaper']
        
        return AppConfig(
            images_folder=images_folder,
            interval_minutes=data['interval_minutes'],
            default_wallpaper=default_wallpaper,
            base_path=base_path
        )

    def save(self, config: AppConfig) -> None:
        try:
            relative_folder = config.images_folder.relative_to(config.base_path)
        except ValueError:
            relative_folder = config.images_folder

        data = {
            'images_folder': str(relative_folder),
            'interval_minutes': config.interval_minutes,
            'default_wallpaper': config.default_wallpaper.name
        }
        with open(self._config_path, 'w') as f:
            json.dump(data, f, indent=4)
