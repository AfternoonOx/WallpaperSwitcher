from pathlib import Path
from typing import Optional
from abc import ABC, abstractmethod
import json


class IImageProvider(ABC):
    @abstractmethod
    def get_next_image(self) -> Optional[Path]:
        pass
    
    @abstractmethod
    def reset(self) -> None:
        pass


class SequentialImageProvider(IImageProvider):
    SUPPORTED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.gif'}

    def __init__(self, images_folder: Path, exclude_files: Optional[set] = None, state_file: Optional[Path] = None):
        self._images_folder = images_folder
        self._exclude_files = exclude_files or set()
        self._state_file = state_file
        self._images: list[Path] = []
        self._current_index = 0
        self._load_images()
        self._load_state()

    def _load_state(self) -> None:
        if not self._state_file or not self._state_file.exists():
            return
        try:
            with open(self._state_file, 'r') as f:
                data = json.load(f)
                saved_index = data.get('current_index', 0)
                if 0 <= saved_index < len(self._images):
                    self._current_index = saved_index
        except Exception:
            pass

    def _save_state(self) -> None:
        if not self._state_file:
            return
        try:
            with open(self._state_file, 'w') as f:
                json.dump({'current_index': self._current_index}, f)
        except Exception:
            pass

    def _load_images(self) -> None:
        if not self._images_folder.exists():
            self._images = []
            return
        
        self._images = sorted([
            f for f in self._images_folder.iterdir()
            if f.is_file() 
            and f.suffix.lower() in self.SUPPORTED_EXTENSIONS
            and f.name not in self._exclude_files
        ])

    def get_next_image(self) -> Optional[Path]:
        if not self._images:
            self._load_images()
            if not self._images:
                return None
        
        image = self._images[self._current_index]
        self._current_index = (self._current_index + 1) % len(self._images)
        self._save_state()
        return image

    def reset(self) -> None:
        self._current_index = 0
        self._load_images()
        self._save_state()
