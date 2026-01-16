import sys
import threading
import queue
from pathlib import Path
from typing import Optional, TYPE_CHECKING

from config import ConfigLoader, AppConfig
from wallpaper_service import WindowsWallpaperService
from image_provider import SequentialImageProvider
from app import WallpaperSwitcherApp
from tray_controller import TrayController
from autostart_service import WindowsAutostartService

if TYPE_CHECKING:
    from settings_window import SettingsWindow


class ApplicationCoordinator:
    def __init__(self, base_path: Path, start_hidden: bool = False):
        self._base_path = base_path
        self._start_hidden = start_hidden
        self._config_path = base_path / "config.json"
        self._state_file = base_path / "state.json"

        self._config_loader = ConfigLoader(self._config_path)
        self._config = self._config_loader.load()

        self._wallpaper_service = WindowsWallpaperService()
        self._image_provider = self._create_image_provider()
        self._app = WallpaperSwitcherApp(self._config, self._wallpaper_service, self._image_provider)

        self._autostart_service = WindowsAutostartService(self._get_executable_path())

        self._settings_window: Optional["SettingsWindow"] = None
        self._tray: Optional[TrayController] = None
        self._gui_command_queue: queue.Queue = queue.Queue()
        self._gui_thread: Optional[threading.Thread] = None

    def _get_executable_path(self) -> Path:
        if getattr(sys, 'frozen', False):
            return Path(sys.executable)
        return self._base_path

    def _create_image_provider(self) -> SequentialImageProvider:
        return SequentialImageProvider(
            self._config.images_folder,
            exclude_files={'default.png'},
            state_file=self._state_file
        )

    def run(self) -> None:
        self._app.start()

        self._tray = TrayController(
            on_enable=self._app.enable,
            on_disable=self._app.disable,
            on_exit=self._on_exit,
            on_settings=self._on_show_settings
        )

        self._gui_thread = threading.Thread(target=self._gui_thread_loop, daemon=True)
        self._gui_thread.start()

        if not self._start_hidden:
            self._gui_command_queue.put("show")

        self._tray.run()

    def _gui_thread_loop(self) -> None:
        from settings_window import SettingsWindow

        self._settings_window = SettingsWindow(
            config=self._config,
            autostart_service=self._autostart_service,
            on_save=self._on_settings_save,
            on_hide=self._on_gui_hidden
        )

        self._settings_window.schedule_callback(100, self._process_gui_commands)
        self._settings_window.run_mainloop()

    def _process_gui_commands(self) -> None:
        if not self._settings_window:
            return

        try:
            while True:
                command = self._gui_command_queue.get_nowait()
                if command == "show":
                    self._settings_window.show()
                elif command == "exit":
                    self._settings_window.request_exit()
                    return
        except queue.Empty:
            pass

        self._settings_window.schedule_callback(100, self._process_gui_commands)

    def _on_gui_hidden(self) -> None:
        pass

    def _on_settings_save(self, new_config: AppConfig) -> None:
        self._config_loader.save(new_config)
        self._config = new_config

        self._image_provider = self._create_image_provider()
        self._app.update_config(new_config, self._image_provider)

        if self._settings_window:
            self._settings_window.update_config(new_config)

    def _on_show_settings(self) -> None:
        self._gui_command_queue.put("show")

    def _on_exit(self) -> None:
        self._app.stop()
        self._gui_command_queue.put("exit")
        if self._tray:
            self._tray.stop()
