"""
Модели данных для приложения RealESRGAN GUI.
Содержит классы для хранения конфигурации и состояния приложения.
"""

from dataclasses import dataclass, field
from typing import List


@dataclass
class TaskConfig:
    """
    Конфигурация для обработки одного файла.
    
    Attributes:
        input_path: путь к входному файлу
        output_path: путь к выходному файлу
        scale: коэффициент увеличения (2, 3 или 4)
        model_name: название модели RealESRGAN
        tile_size: размер тайла для обработки (0 = авто)
        gpu_id: идентификатор GPU ("auto", "0", "1" и т.д.)
        tta: использовать ли TTA (Test Time Augmentation)
        keep_temp: сохранять ли временные файлы (только для видео)
    """
    input_path: str
    output_path: str
    scale: int = 4
    model_name: str = "realesr-animevideov3"
    tile_size: int = 0
    gpu_id: str = "auto"
    tta: bool = False
    keep_temp: bool = False  # Специфично для видео


class AppModel:
    """
    Основная модель приложения.
    Хранит состояние интерфейса и настройки пользователя.
    Следует принципу единственной ответственности - только хранение данных.
    """
    
    # Допустимые расширения файлов
    EXTENSIONS_IMAGES = ["*.jpg", "*.jpeg", "*.png", "*.webp"]
    EXTENSIONS_VIDEO = ["*.mp4", "*.avi", "*.mov", "*.mkv", "*.webm", "*.flv"]

    def __init__(self) -> None:
        """Инициализирует модель со значениями по умолчанию."""
        # Входные/выходные данные
        self.input_paths: List[str] = []      # Список выбранных файлов
        self.output_folder: str = ""          # Папка для сохранения результатов
        self.output_paths: List[str] = []     # Сгенерированные пути для выходных файлов

        # Параметры обработки (значения по умолчанию)
        self.scale: int = 4
        self.model_name: str = "realesr-animevideov3"
        self.tile_size: int = 0
        self.gpu_id: str = "auto"
        self.tta: bool = False

        # Дополнительные параметры (только для видео)
        self.keep_temp_frames: bool = False

    @property
    def files_count(self) -> int:
        """Возвращает количество выбранных файлов."""
        return len(self.input_paths)
