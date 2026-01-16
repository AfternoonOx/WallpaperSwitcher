import sys
import winreg
from pathlib import Path
from abc import ABC, abstractmethod


class IAutostartService(ABC):
    @abstractmethod
    def is_enabled(self) -> bool:
        pass

    @abstractmethod
    def enable(self, hidden: bool = True) -> bool:
        pass

    @abstractmethod
    def disable(self) -> bool:
        pass


class WindowsAutostartService(IAutostartService):
    REGISTRY_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
    APP_NAME = "WallpaperSwitcher"

    def __init__(self, executable_path: Path):
        self._executable_path = executable_path

    def is_enabled(self) -> bool:
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                self.REGISTRY_PATH,
                0,
                winreg.KEY_READ
            )
            try:
                winreg.QueryValueEx(key, self.APP_NAME)
                return True
            except FileNotFoundError:
                return False
            finally:
                winreg.CloseKey(key)
        except Exception:
            return False

    def enable(self, hidden: bool = True) -> bool:
        try:
            if getattr(sys, 'frozen', False):
                command = f'"{self._executable_path}"'
            else:
                python_path = sys.executable
                if python_path.endswith("python.exe"):
                    pythonw_path = python_path.replace("python.exe", "pythonw.exe")
                    if Path(pythonw_path).exists():
                        python_path = pythonw_path
                script_path = self._executable_path.parent / "src" / "main.py"
                command = f'"{python_path}" "{script_path}"'

            if hidden:
                command += " --hidden"

            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                self.REGISTRY_PATH,
                0,
                winreg.KEY_SET_VALUE
            )
            winreg.SetValueEx(key, self.APP_NAME, 0, winreg.REG_SZ, command)
            winreg.CloseKey(key)
            return True
        except Exception:
            return False

    def disable(self) -> bool:
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                self.REGISTRY_PATH,
                0,
                winreg.KEY_SET_VALUE
            )
            winreg.DeleteValue(key, self.APP_NAME)
            winreg.CloseKey(key)
            return True
        except FileNotFoundError:
            return True
        except Exception:
            return False
