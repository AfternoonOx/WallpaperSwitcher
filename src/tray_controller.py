from typing import Callable, Optional
from PIL import Image
import pystray
from pystray import MenuItem, Icon


class TrayController:
    def __init__(
        self,
        on_enable: Callable[[], None],
        on_disable: Callable[[], None],
        on_exit: Callable[[], None],
        on_settings: Callable[[], None],
        icon_path: Optional[str] = None
    ):
        self._on_enable = on_enable
        self._on_disable = on_disable
        self._on_exit = on_exit
        self._on_settings = on_settings
        self._enabled = True
        self._icon: Optional[Icon] = None
        self._icon_image = self._create_icon_image(icon_path)

    def _create_icon_image(self, icon_path: Optional[str]) -> Image.Image:
        if icon_path:
            try:
                return Image.open(icon_path)
            except Exception:
                pass
        return self._generate_default_icon()

    def _generate_default_icon(self) -> Image.Image:
        size = 64
        image = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        pixels = image.load()
        
        for x in range(size):
            for y in range(size):
                cx, cy = size // 2, size // 2
                if (x - cx) ** 2 + (y - cy) ** 2 <= (size // 2 - 2) ** 2:
                    gradient = int(100 + (x / size) * 100)
                    pixels[x, y] = (gradient, 120, 200, 255)
        
        return image

    def _get_enabled_text(self, item: MenuItem) -> str:
        return "✓ Enabled" if self._enabled else "Enable"

    def _get_disabled_text(self, item: MenuItem) -> str:
        return "✓ Disabled" if not self._enabled else "Disable"

    def _handle_enable(self) -> None:
        if not self._enabled:
            self._enabled = True
            self._on_enable()
            self._update_icon()

    def _handle_disable(self) -> None:
        if self._enabled:
            self._enabled = False
            self._on_disable()
            self._update_icon()

    def _handle_exit(self) -> None:
        self._on_exit()
        if self._icon:
            self._icon.stop()

    def _handle_settings(self) -> None:
        self._on_settings()

    def _update_icon(self) -> None:
        if self._icon:
            self._icon.update_menu()

    def _create_menu(self) -> pystray.Menu:
        return pystray.Menu(
            MenuItem(self._get_enabled_text, self._handle_enable),
            MenuItem(self._get_disabled_text, self._handle_disable),
            pystray.Menu.SEPARATOR,
            MenuItem("Settings", self._handle_settings),
            MenuItem("Exit", self._handle_exit)
        )

    def run(self) -> None:
        self._icon = Icon(
            "WallpaperSwitcher",
            self._icon_image,
            "Wallpaper Switcher",
            self._create_menu()
        )
        self._icon.run()

    def stop(self) -> None:
        if self._icon:
            self._icon.stop()
