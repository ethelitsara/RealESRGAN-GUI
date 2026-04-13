"""
Модуль построения команд для RealESRGAN, FFmpeg и вспомогательных утилит.
Содержит функции для генерации командных строк для обработки изображений и видео.
"""

from pathlib import Path
from typing import List, Optional
from model import TaskConfig
from video_utils import create_temp_dirs, get_video_fps


def build_command_for_image(config: TaskConfig) -> List[str]:
    """
    Строит командную строку для RealESRGAN на основе конфигурации для одного изображения.
    
    Args:
        config: конфигурация задачи с параметрами обработки
        
    Returns:
        список аргументов для subprocess
        
    Example:
        >>> config = TaskConfig(input_path="test.jpg", output_path="out.jpg", scale=4)
        >>> build_command_for_image(config)
        ['realesrgan-ncnn-vulkan.exe', '-i', 'test.jpg', '-o', 'out.jpg', '-s', '4', '-n', 'realesr-animevideov3']
    """
    # Базовые обязательные параметры
    cmd = [
        "realesrgan-ncnn-vulkan.exe",  # Исполняемый файл
        "-i", config.input_path,       # Входной файл
        "-o", config.output_path,      # Выходной файл
        "-s", str(config.scale),       # Масштаб увеличения (2,3,4)
        "-n", config.model_name        # Название модели
    ]

    # Дополнительные параметры (добавляем только если не равны значениям по умолчанию)
    if config.tile_size != 0:
        cmd += ["-t", str(config.tile_size)]  # Размер тайла для обработки

    if config.gpu_id != "auto":
        cmd += ["-g", str(config.gpu_id)]      # ID GPU для вычислений

    if config.tta:
        cmd.append("-x")                       # Режим TTA (Test Time Augmentation)

    return cmd

def build_commands_for_video(config: TaskConfig) -> List[List[str]]:
    """
    Строит последовательность команд для обработки видео.
    
    Процесс обработки видео включает 4 этапа:
    1. Извлечение кадров из видео
    2. Увеличение каждого кадра через RealESRGAN
    3. Сборка видео из увеличенных кадров с добавлением аудиодорожки
    4. Очистка временных файлов (опционально)
    
    Args:
        config: конфигурация задачи (input_path - видео, output_path - конечный файл)
        
    Returns:
        список команд для subprocess, каждая команда - список аргументов
    """
    video_path = config.input_path
    output_video_path = config.output_path

    # Создаём временные папки для кадров
    temp_dir, frames_dir, upscaled_dir = create_temp_dirs()

    commands = []

    # 1. Извлечение кадров из видео в формате JPEG
    commands.append(build_extract_frames_command(video_path, frames_dir))

    # 2. Увеличение всех извлечённых кадров
    upscale_config = TaskConfig(
        input_path=str(frames_dir),
        output_path=str(upscaled_dir),
        scale=config.scale,
        model_name=config.model_name,
        tile_size=config.tile_size,
        gpu_id=config.gpu_id,
        tta=config.tta
    )
    commands.append(build_upscale_frames_command(upscale_config))

    # 3. Получение частоты кадров исходного видео
    fps = get_video_fps(video_path)

    # 4. Сборка финального видео с аудиодорожкой из оригинала
    commands.append(build_merge_video_command(
        upscaled_dir=upscaled_dir,
        original_video=video_path,
        output_video=output_video_path,
        fps=fps
    ))

    # 5. Очистка временных файлов, если не требуется их сохранение
    if not config.keep_temp:
        commands.append(build_cleanup_command(temp_dir))

    return commands

def build_cleanup_command(temp_dir: Path) -> List[str]:
    """
    Формирует команду для удаления временной папки.
    
    Args:
        temp_dir: путь к временной папке
        
    Returns:
        команда для Windows cmd для рекурсивного удаления папки
    """
    return ["cmd", "/c", "rmdir", "/s", "/q", str(temp_dir)]

def build_extract_frames_command(video_path: str, output_dir: Path) -> List[str]:
    """
    Строит команду FFmpeg для извлечения кадров из видео.
    
    Используются параметры высокого качества (qscale:v=1, qmin=1, qmax=1)
    для сохранения максимального качества кадров перед увеличением.
    
    Args:
        video_path: путь к видео файлу
        output_dir: папка для сохранения кадров
        
    Returns:
        список аргументов для subprocess
    """
    return [
        "ffmpeg",
        "-i", video_path,                    # Входной видеофайл
        "-qscale:v", "1",                    # Высокое качество JPEG (1-31, где 1 - лучшее)
        "-qmin", "1",                        # Минимальное качество (защита от сжатия)
        "-qmax", "1",                        # Максимальное качество (защита от сжатия)
        "-vsync", "0",                       # Не синхронизировать кадры (сохранить все)
        str(output_dir / "frame%08d.jpg")    # Шаблон имени: frame00000001.jpg и т.д.
    ]

def build_upscale_frames_command(config: TaskConfig) -> List[str]:
    """
    Строит команду RealESRGAN для увеличения всех кадров в папке.
    
    Args:
        config: конфигурация с input_path (папка с кадрами)
            и output_path (папка для результатов)
        
    Returns:
        список аргументов для subprocess
    """
    cmd = build_command_for_image(config)
    cmd += ["-f", "jpg"]  # Указываем формат входных файлов
    return cmd

def build_merge_video_command(
    upscaled_dir: Path,
    original_video: str,
    output_video: str,
    fps: float
) -> List[str]:
    """
    Строит команду FFmpeg для сборки видео из кадров с добавлением аудио из исходного.
    
    Args:
        upscaled_dir: папка с увеличенными кадрами
        original_video: путь к исходному видео (для извлечения аудио)
        output_video: путь к выходному видео файлу
        fps: частота кадров
        
    Returns:
        список аргументов для subprocess
    """
    return [
        "ffmpeg",
        "-i", str(upscaled_dir / "frame%08d.jpg"),  # Входные кадры
        "-i", original_video,                        # Исходное видео для аудио
        "-map", "0:v:0",    # Берём видео из первого входного потока (кадры)
        "-map", "1:a:0",    # Берём аудио из второго входного потока (оригинал)
        "-c:a", "copy",     # Копируем аудио без перекодирования (быстро)
        "-c:v", "libx264",  # Кодек видео: H.264
        "-r", str(fps),     # Частота кадров
        "-pix_fmt", "yuv420p",  # Пиксельный формат (совместимость с большинством плееров)
        output_video
    ]
