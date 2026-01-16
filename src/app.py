import threading
import time
from pathlib import Path
from typing import Optional

from config import AppConfig
from wallpaper_service import IWallpaperService
from image_provider import IImageProvider


class WallpaperSwitcherApp:
    def __init__(
        self,
        config: AppConfig,
        wallpaper_service: IWallpaperService,
        image_provider: IImageProvider
    ):
        self._config = config
        self._wallpaper_service = wallpaper_service
        self._image_provider = image_provider
        self._enabled = True
        self._running = True
        self._switch_thread: Optional[threading.Thread] = None
        self._switch_event = threading.Event()

    def start(self) -> None:
        self._switch_thread = threading.Thread(target=self._switching_loop, daemon=True)
        self._switch_thread.start()

    def stop(self) -> None:
        self._running = False
        self._switch_event.set()
        if self._switch_thread:
            self._switch_thread.join(timeout=2)

    def enable(self) -> None:
        self._enabled = True
        self._image_provider.reset()
        self._switch_next_wallpaper()
        self._switch_event.set()

    def disable(self) -> None:
        self._enabled = False
        self._set_default_wallpaper()
        self._switch_event.set()

    def _switching_loop(self) -> None:
        interval_seconds = self._config.interval_minutes * 60
        
        while self._running:
            if self._enabled:
                self._switch_next_wallpaper()
            
            self._switch_event.clear()
            self._switch_event.wait(timeout=interval_seconds)

    def _switch_next_wallpaper(self) -> None:
        next_image = self._image_provider.get_next_image()
        if next_image:
            self._wallpaper_service.set_wallpaper(next_image)

    def _set_default_wallpaper(self) -> None:
        default_path = self._config.default_wallpaper
        if default_path.exists():
            self._wallpaper_service.set_wallpaper(default_path)

    def update_config(self, config: AppConfig, image_provider: IImageProvider) -> None:
        self._config = config
        self._image_provider = image_provider
        self._switch_event.set()

