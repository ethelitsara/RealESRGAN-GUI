"""Модели данных"""
from dataclasses import dataclass
from typing import List


@dataclass
class TaskConfig:
    """Конфигурация для одного файла обработки."""
    input_path: str
    output_path: str
    scale: int = 4
    model_name: str = "realesr-animevideov3"
    tile_size: int = 0
    gpu_id: str = "auto"
    tta: bool = False

    # Дополнительные флаги для видео
    keep_temp: bool = False

class AppModel:
    """
    Основная модель приложения.
    Хранит состояние интерфейса и настройки пользователя.
    """
    EXTENSIONS_IMAGES = ["*.jpg", "*.jpeg", "*.png", "*.webp"]
    EXTENSIONS_VIDEO = ["*.mp4", "*.avi", "*.mov", "*.mkv", "*.webm", "*.flv"]

    def __init__(self):
        # Входные/выходные данные
        self.input_paths: List[str] = []
        self.output_folder: str = ""
        self.output_paths: List[str] = []

        # Параметры обработки (значения по умолчанию)
        self.scale: int = 4
        self.model_name: str = "realesr-animevideov3"
        self.tile_size: int = 0
        self.gpu_id: str = "auto"
        self.tta: bool = False

        # Дополнительные параметры обработки (только для видео)
        self.keep_temp_frames: bool = False

    @property
    def files_count(self) -> int:
        """Количество выбранных файлов."""
        return len(self.input_paths)