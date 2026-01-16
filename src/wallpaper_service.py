import ctypes
from pathlib import Path
from abc import ABC, abstractmethod


class IWallpaperService(ABC):
    @abstractmethod
    def set_wallpaper(self, image_path: Path) -> bool:
        pass


class WindowsWallpaperService(IWallpaperService):
    SPI_SETDESKWALLPAPER = 0x0014
    SPIF_UPDATEINIFILE = 0x01
    SPIF_SENDCHANGE = 0x02

    def set_wallpaper(self, image_path: Path) -> bool:
        if not image_path.exists():
            return False
        
        result = ctypes.windll.user32.SystemParametersInfoW(
            self.SPI_SETDESKWALLPAPER,
            0,
            str(image_path.absolute()),
            self.SPIF_UPDATEINIFILE | self.SPIF_SENDCHANGE
        )
        return bool(result)
