import customtkinter as ctk
from tkinter import filedialog, messagebox
from pathlib import Path
from typing import Callable, Optional
from PIL import Image

from config import AppConfig
from autostart_service import IAutostartService


class SettingsCard(ctk.CTkFrame):
    def __init__(self, master, title: str, icon: str = "", **kwargs):
        super().__init__(master, corner_radius=12, **kwargs)
        self._title = title
        self._icon = icon
        self._create_header()

    def _create_header(self) -> None:
        header = ctk.CTkLabel(
            self,
            text=f"{self._icon}  {self._title}" if self._icon else self._title,
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w"
        )
        header.pack(fill="x", padx=15, pady=(12, 8))


class SettingsWindow:
    WINDOW_WIDTH = 520
    WINDOW_HEIGHT = 680

    def __init__(
        self,
        config: AppConfig,
        autostart_service: IAutostartService,
        on_save: Callable[[AppConfig], None],
        on_hide: Optional[Callable[[], None]] = None
    ):
        self._config = config
        self._autostart_service = autostart_service
        self._on_save = on_save
        self._on_hide = on_hide
        self._root: Optional[ctk.CTk] = None
        self._images_folder_var: Optional[ctk.StringVar] = None
        self._interval_var: Optional[ctk.StringVar] = None
        self._default_wallpaper_var: Optional[ctk.StringVar] = None
        self._autostart_var: Optional[ctk.BooleanVar] = None
        self._preview_label: Optional[ctk.CTkLabel] = None
        self._preview_image: Optional[ctk.CTkImage] = None
        self._should_exit = False
        self._is_initialized = False

    def _create_window(self) -> None:
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self._root = ctk.CTk()
        self._root.title("Wallpaper Switcher")
        self._root.geometry(f"{self.WINDOW_WIDTH}x{self.WINDOW_HEIGHT}")
        self._root.minsize(self.WINDOW_WIDTH, self.WINDOW_HEIGHT)
        self._root.protocol("WM_DELETE_WINDOW", self._handle_close)

        self._create_content()
        self._center_window()
        self._is_initialized = True

    def _create_content(self) -> None:
        main_frame = ctk.CTkScrollableFrame(self._root, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        self._create_header(main_frame)
        self._create_images_folder_card(main_frame)
        self._create_interval_card(main_frame)
        self._create_default_wallpaper_card(main_frame)
        self._create_startup_card(main_frame)
        self._create_buttons(main_frame)

    def _create_header(self, parent: ctk.CTkFrame) -> None:
        header_frame = ctk.CTkFrame(parent, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 15))

        title = ctk.CTkLabel(
            header_frame,
            text="⚙️  Settings",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title.pack(anchor="w")

        subtitle = ctk.CTkLabel(
            header_frame,
            text="Customize your wallpaper switching experience",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        subtitle.pack(anchor="w", pady=(2, 0))

    def _create_images_folder_card(self, parent: ctk.CTkFrame) -> None:
        card = SettingsCard(parent, "Images Folder", "📁")
        card.pack(fill="x", pady=(0, 12))

        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="x", padx=15, pady=(0, 12))

        self._images_folder_var = ctk.StringVar(value=str(self._config.images_folder))

        entry_frame = ctk.CTkFrame(content, fg_color="transparent")
        entry_frame.pack(fill="x")

        entry = ctk.CTkEntry(
            entry_frame,
            textvariable=self._images_folder_var,
            height=38,
            corner_radius=8
        )
        entry.pack(side="left", fill="x", expand=True, padx=(0, 10))

        browse_btn = ctk.CTkButton(
            entry_frame,
            text="Browse",
            width=80,
            height=38,
            corner_radius=8,
            command=self._browse_images_folder
        )
        browse_btn.pack(side="right")

    def _create_interval_card(self, parent: ctk.CTkFrame) -> None:
        card = SettingsCard(parent, "Switch Interval", "⏱️")
        card.pack(fill="x", pady=(0, 12))

        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="x", padx=15, pady=(0, 12))

        interval_frame = ctk.CTkFrame(content, fg_color="transparent")
        interval_frame.pack(anchor="w")

        self._interval_var = ctk.StringVar(value=str(self._config.interval_minutes))

        entry = ctk.CTkEntry(
            interval_frame,
            textvariable=self._interval_var,
            width=80,
            height=38,
            corner_radius=8,
            justify="center"
        )
        entry.pack(side="left", padx=(0, 10))

        label = ctk.CTkLabel(
            interval_frame,
            text="minutes",
            font=ctk.CTkFont(size=13)
        )
        label.pack(side="left")

    def _create_default_wallpaper_card(self, parent: ctk.CTkFrame) -> None:
        card = SettingsCard(parent, "Default Wallpaper", "🖼️")
        card.pack(fill="x", pady=(0, 12))

        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="x", padx=15, pady=(0, 12))

        self._default_wallpaper_var = ctk.StringVar(value=str(self._config.default_wallpaper))

        entry_frame = ctk.CTkFrame(content, fg_color="transparent")
        entry_frame.pack(fill="x")

        entry = ctk.CTkEntry(
            entry_frame,
            textvariable=self._default_wallpaper_var,
            height=38,
            corner_radius=8
        )
        entry.pack(side="left", fill="x", expand=True, padx=(0, 10))

        browse_btn = ctk.CTkButton(
            entry_frame,
            text="Browse",
            width=80,
            height=38,
            corner_radius=8,
            command=self._browse_default_wallpaper
        )
        browse_btn.pack(side="right")

        preview_frame = ctk.CTkFrame(content, fg_color="transparent")
        preview_frame.pack(fill="x", pady=(12, 0))

        self._preview_label = ctk.CTkLabel(
            preview_frame,
            text="",
            width=200,
            height=112,
            corner_radius=8,
            fg_color=("gray85", "gray25")
        )
        self._preview_label.pack(anchor="w")

        self._update_preview()

    def _create_startup_card(self, parent: ctk.CTkFrame) -> None:
        card = SettingsCard(parent, "Startup", "🚀")
        card.pack(fill="x", pady=(0, 12))

        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="x", padx=15, pady=(0, 12))

        self._autostart_var = ctk.BooleanVar(value=self._autostart_service.is_enabled())

        switch_frame = ctk.CTkFrame(content, fg_color="transparent")
        switch_frame.pack(fill="x")

        switch = ctk.CTkSwitch(
            switch_frame,
            text="Start with Windows (hidden in tray)",
            variable=self._autostart_var,
            font=ctk.CTkFont(size=13),
            onvalue=True,
            offvalue=False
        )
        switch.pack(anchor="w")

    def _create_buttons(self, parent: ctk.CTkFrame) -> None:
        buttons_frame = ctk.CTkFrame(parent, fg_color="transparent")
        buttons_frame.pack(fill="x", pady=(8, 0))

        save_btn = ctk.CTkButton(
            buttons_frame,
            text="💾  Save Settings",
            height=42,
            corner_radius=10,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self._handle_save
        )
        save_btn.pack(side="left", expand=True, fill="x", padx=(0, 8))

        hide_btn = ctk.CTkButton(
            buttons_frame,
            text="📥  Hide to Tray",
            height=42,
            corner_radius=10,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=("gray70", "gray30"),
            hover_color=("gray60", "gray40"),
            command=self._handle_hide
        )
        hide_btn.pack(side="right", expand=True, fill="x", padx=(8, 0))

    def _center_window(self) -> None:
        if not self._root:
            return
        self._root.update_idletasks()
        x = (self._root.winfo_screenwidth() // 2) - (self.WINDOW_WIDTH // 2)
        y = (self._root.winfo_screenheight() // 2) - (self.WINDOW_HEIGHT // 2)
        self._root.geometry(f"{self.WINDOW_WIDTH}x{self.WINDOW_HEIGHT}+{x}+{y}")

    def _update_preview(self) -> None:
        if not self._preview_label or not self._default_wallpaper_var:
            return

        try:
            path = Path(self._default_wallpaper_var.get())
            if path.exists() and path.is_file():
                pil_image = Image.open(path)
                pil_image.thumbnail((200, 112))
                self._preview_image = ctk.CTkImage(
                    light_image=pil_image,
                    dark_image=pil_image,
                    size=(200, 112)
                )
                self._preview_label.configure(image=self._preview_image, text="")
            else:
                self._preview_label.configure(image=None, text="No preview available")
        except Exception:
            self._preview_label.configure(image=None, text="No preview available")

    def _browse_images_folder(self) -> None:
        folder = filedialog.askdirectory(
            title="Select Images Folder",
            initialdir=self._images_folder_var.get() if self._images_folder_var else None
        )
        if folder and self._images_folder_var:
            self._images_folder_var.set(folder)

    def _browse_default_wallpaper(self) -> None:
        file_path = filedialog.askopenfilename(
            title="Select Default Wallpaper",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png *.bmp *.gif"),
                ("All files", "*.*")
            ],
            initialdir=self._images_folder_var.get() if self._images_folder_var else None
        )
        if file_path and self._default_wallpaper_var:
            self._default_wallpaper_var.set(file_path)
            self._update_preview()

    def _handle_save(self) -> None:
        try:
            interval = int(self._interval_var.get())
            if interval < 1:
                raise ValueError("Interval must be at least 1 minute")
        except ValueError as e:
            messagebox.showerror("Invalid Input", str(e))
            return

        images_folder = Path(self._images_folder_var.get())
        default_wallpaper = Path(self._default_wallpaper_var.get())

        if not images_folder.exists():
            messagebox.showerror("Invalid Input", "Images folder does not exist")
            return

        new_config = AppConfig(
            images_folder=images_folder,
            interval_minutes=interval,
            default_wallpaper=default_wallpaper,
            base_path=self._config.base_path
        )

        if self._autostart_var.get():
            self._autostart_service.enable(hidden=True)
        else:
            self._autostart_service.disable()

        self._config = new_config
        self._on_save(new_config)

        messagebox.showinfo("Success", "Settings saved successfully!")

    def _handle_hide(self) -> None:
        self._close_window()

    def _handle_close(self) -> None:
        self._close_window()

    def _close_window(self) -> None:
        if self._root:
            self._root.withdraw()
        if self._on_hide:
            self._on_hide()

    def show(self) -> None:
        self._should_exit = False
        if not self._is_initialized:
            self._create_window()
        self._root.deiconify()
        self._root.lift()
        self._root.focus_force()

    def run_mainloop(self) -> None:
        if not self._is_initialized:
            self._create_window()
            self._root.withdraw()
        if self._root:
            self._root.mainloop()

    def schedule_callback(self, delay_ms: int, callback: Callable[[], None]) -> None:
        if not self._is_initialized:
            self._create_window()
            self._root.withdraw()
        if self._root:
            self._root.after(delay_ms, callback)

    def request_exit(self) -> None:
        self._should_exit = True
        if self._root:
            self._root.quit()

    def cleanup(self) -> None:
        if self._root:
            try:
                self._root.destroy()
            except Exception:
                pass
            self._root = None
            self._images_folder_var = None
            self._interval_var = None
            self._default_wallpaper_var = None
            self._autostart_var = None
            self._preview_label = None
            self._preview_image = None

    def update_config(self, config: AppConfig) -> None:
        self._config = config

    def is_running(self) -> bool:
        return self._root is not None
