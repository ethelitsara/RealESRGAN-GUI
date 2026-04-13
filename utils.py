"""Утилиты для форматирования, хеширования и построения команд."""
import hashlib
import time
from pathlib import Path

from model import TaskConfig, AppModel


def format_path(path: str, max_length: int = 30) -> str:
    """
    Форматирует длинный путь для отображения в UI.
    
    Стратегия: 
        1. Пробуем показать диск/.../родитель/имя
        2. Если не влезает: .../родитель/имя
        3. Если не влезает: .../имя
        4. Если имя слишком длинное: обрезаем имя
    
    Args:
        path: исходный путь
        max_length: максимальная длина строки
        
    Returns:
        отформатированный путь
    """
    if len(path) <= max_length:
        return path

    parts = Path(path).parts
    name = parts[-1]

    # Уровень 1: диск/.../родитель/имя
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

    # Уровень 4: обрезаем имя
    max_name_len = max_length - 4  # ".../" занимает 4 символа
    if max_name_len > 3:
        return f".../{name[:max_name_len - 3]}..."

    return "..."

def generate_hash(source, length: int = 8) -> str:
    """
    Генерирует короткий хеш на основе строки и времени.
    
    Args:
        source: источник для хеширования (может быть str или Path)
        length: длина хеша в символах
        
    Returns:
        hex-хеш указанной длины
    """
    unique_str = f"{time.time()}{source}"
    return hashlib.md5(unique_str.encode()).hexdigest()[:length]

def generate_output_path(input_path: Path, output_folder: Path) -> Path:
    """
    Генерирует уникальный путь для выходного файла.
    
    Формат: {output_folder}/{stem}_{hash}{suffix}
    
    Args:
        input_path: путь к входному файлу
        output_folder: папка для сохранения
        
    Returns:
        полный путь к выходному файлу
    """
    short_hash = generate_hash(input_path)
    new_name = f"{input_path.stem}_{short_hash}{input_path.suffix}"
    return output_folder / new_name

def create_task_config(
        model: AppModel,
        index: int,
        **extra_kwargs
) -> TaskConfig:
    """
    Создаёт TaskConfig для файла по индексу.

    Args:
        model: модель приложения
        index: индекс файла в списках файлов
        **extra_kwargs: дополнительные параметры модели (для видео)
    Returns:
        TaskConfig: конфигурация для обработки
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