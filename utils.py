"""
Утилиты для форматирования путей, генерации хешей и создания конфигураций.
Содержит вспомогательные функции для работы с файлами и строками.
"""

import hashlib
import time
from pathlib import Path
from typing import Any, Dict

from model import TaskConfig, AppModel


def format_path(path: str, max_length: int = 30) -> str:
    """
    Форматирует длинный путь для отображения в UI с умным сокращением.
    
    Стратегия сокращения (от наиболее предпочтительной):
        1. Пробуем показать диск/.../родитель/имя
        2. Если не влезает: .../родитель/имя
        3. Если не влезает: .../имя
        4. Если имя слишком длинное: обрезаем имя с добавлением "..."
    
    Args:
        path: исходный путь
        max_length: максимальная длина строки в символах
        
    Returns:
        отформатированный путь
        
    Examples:
        >>> format_path("C:/Users/Name/Very/Long/Path/To/File.txt", 30)
        'C:/.../To/File.txt'
        >>> format_path("VeryLongFileNameThatExceedsLimit.txt", 20)
        '.../VeryLongFileNa...'
    """
    if len(path) <= max_length:
        return path

    parts = Path(path).parts
    name = parts[-1]  # Имя файла/папки

    # Уровень 1: диск/.../родитель/имя (например, C:/.../folder/file.txt)
    if len(parts) >= 3:
        formatted = f"{parts[0]}/.../{parts[-2]}/{name}"
        if len(formatted) <= max_length:
            return formatted

    # Уровень 2: .../родитель/имя
    if len(parts) >= 2:
        formatted = f".../{parts[-2]}/{name}"
        if len(formatted) <= max_length:
            return formatted

    # Уровень 3: .../имя
    formatted = f".../{name}"
    if len(formatted) <= max_length:
        return formatted

    # Уровень 4: обрезаем имя файла
    max_name_len = max_length - 4  # ".../" занимает 4 символа
    if max_name_len > 3:
        return f".../{name[:max_name_len - 3]}..."

    return "..."  # Абсолютный минимум


def generate_hash(source: Any, length: int = 8) -> str:
    """
    Генерирует короткий хеш на основе источника и текущего времени.
    
    Args:
        source: источник для хеширования (строка, Path или любой объект)
        length: длина хеша в символах (от 1 до 32)
        
    Returns:
        hex-хеш указанной длины
        
    Example:
        >>> generate_hash("test.jpg", 6)
        'a3f5d2'
    """
    # Используем время для уникальности хеша при одинаковых именах файлов
    unique_str = f"{time.time()}{source}"
    full_hash = hashlib.md5(unique_str.encode()).hexdigest()
    return full_hash[:length]


def generate_output_path(input_path: Path, output_folder: Path) -> Path:
    """
    Генерирует уникальный путь для выходного файла.
    
    Формат: {output_folder}/{stem}_{hash}{suffix}
    
    Пример:
        input: "C:/images/photo.jpg"
        output_folder: "D:/results"
        результат: "D:/results/photo_a3f5d2.jpg"
    
    Args:
        input_path: путь к входному файлу
        output_folder: папка для сохранения результата
        
    Returns:
        полный путь к выходному файлу
    """
    short_hash = generate_hash(input_path)
    new_name = f"{input_path.stem}_{short_hash}{input_path.suffix}"
    return output_folder / new_name


def create_task_config(
    model: AppModel,
    index: int,
    **extra_kwargs: Any
) -> TaskConfig:
    """
    Создаёт конфигурацию задачи для файла по указанному индексу.
    
    Args:
        model: модель приложения с настройками
        index: индекс файла в списках input_paths и output_paths
        **extra_kwargs: дополнительные параметры (например, keep_temp для видео)
        
    Returns:
        TaskConfig: конфигурация для обработки
        
    Example:
        >>> config = create_task_config(model, 0, keep_temp=True)
    """
    return TaskConfig(
        input_path=model.input_paths[index],
        output_path=model.output_paths[index],
        scale=model.scale,
        model_name=model.model_name,
        tile_size=model.tile_size,
        gpu_id=model.gpu_id,
        tta=model.tta,
        **extra_kwargs
    )
