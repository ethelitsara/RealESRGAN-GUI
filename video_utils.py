"""
Утилиты для работы с видеофайлами.
Содержит функции для создания временных папок и получения параметров видео.
"""

import subprocess
import tempfile
from pathlib import Path
from typing import Tuple


def create_temp_dirs() -> Tuple[Path, Path, Path]:
    """
    Создаёт временные папки для обработки видео.
    
    Структура временных папок:
        temp_dir/          - корневая временная папка
        ├── tmp_frames/    - оригинальные кадры из видео
        └── out_frames/    - увеличенные кадры
    
    Returns:
        tuple[Path, Path, Path]: (temp_dir, frames_dir, upscaled_dir)
        
    Example:
        >>> temp, frames, upscaled = create_temp_dirs()
        >>> print(temp)
        C:\\Users\\User\\AppData\\Local\\Temp\\realesrgan_video_abc123
    """
    # Создаём уникальную временную папку с префиксом
    temp_dir = Path(tempfile.mkdtemp(prefix="realesrgan_video_"))
    
    # Создаём подпапки для кадров
    frames_dir = temp_dir / "tmp_frames"    # Оригинальные кадры
    upscaled_dir = temp_dir / "out_frames"  # Увеличенные кадры

    # Гарантируем создание папок
    frames_dir.mkdir(parents=True, exist_ok=True)
    upscaled_dir.mkdir(parents=True, exist_ok=True)

    return temp_dir, frames_dir, upscaled_dir


def get_video_fps(video_path: str) -> float:
    """
    Получает частоту кадров (FPS) из видеофайла с помощью ffprobe.
    
    Args:
        video_path: путь к видеофайлу
        
    Returns:
        float: FPS видео (по умолчанию 24.0 при ошибке)
        
    Example:
        >>> fps = get_video_fps("video.mp4")
        >>> print(fps)
        29.97
    """
    cmd = [
        "ffprobe",
        "-v", "error",                    # Показывать только ошибки
        "-select_streams", "v:0",         # Выбираем первый видеопоток
        "-show_entries", "stream=r_frame_rate",  # Показываем только FPS
        "-of", "default=noprint_wrappers=1:nokey=1",  # Только значение без форматирования
        video_path
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    fps_str = result.stdout.strip()

    # Возвращаем значение по умолчанию, если не удалось получить FPS
    if not fps_str:
        return 24.0

    # Обработка дробных значений FPS (например, "30000/1001" для 29.97)
    if "/" in fps_str:
        num, den = fps_str.split("/")
        return float(num) / float(den) if float(den) != 0 else 24.0

    # Целочисленное или вещественное значение FPS
    return float(fps_str)
