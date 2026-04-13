"""Функции для построения команд"""
from pathlib import Path
from typing import List
from model import TaskConfig
from video_utils import create_temp_dirs, get_video_fps


def build_command_for_image(config: TaskConfig) -> List[str]:
    """
    Строит командную строку на основе конфигурации для одного изображения.
    
    Args:
        config: конфигурация задачи
        
    Returns:
        список аргументов для subprocess
    """
    cmd = [
        "realesrgan-ncnn-vulkan.exe",
        "-i", config.input_path,
        "-o", config.output_path,
        "-s", str(config.scale),
        "-n", config.model_name
    ]

    # Дополнительные параметры (только если не равны значениям по умолчанию)
    if config.tile_size != 0:
        cmd += ["-t", str(config.tile_size)]

    if config.gpu_id != "auto":
        cmd += ["-g", str(config.gpu_id)]

    if config.tta:
        cmd.append("-x")

    return cmd

def build_commands_for_video(config: TaskConfig) -> List[List[str]]:
    """
    Строит список команд для командной строки на основе конфигурации для одного видео.
    
    Args:
        config: конфигурация задачи (input_path - видео, output_path - конечный файл)
        
    Returns:
        список команд для subprocess
    """
    video_path = config.input_path
    output_video_path = config.output_path

    # Создаём временные папки
    temp_dir, frames_dir, upscaled_dir = create_temp_dirs()

    commands = []

    # 1. Извлечение кадров
    commands.append(build_extract_frames_command(video_path, frames_dir))

    # 2. Увеличивание кадров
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

    # 3. Получение FPS
    fps = get_video_fps(video_path)

    # 4. Сборка видео
    commands.append(build_merge_video_command(
        upscaled_dir=upscaled_dir,
        original_video=video_path,
        output_video=output_video_path,
        fps=fps
    ))

    # 4. Очистить временные файлы
    if not config.keep_temp:
        commands.append(build_cleanup_command(temp_dir))

    return commands

def build_cleanup_command(temp_dir: Path) -> None:
    """
    Удаляет временную папку.
    
    Args:
        temp_dir: путь к временной папке
    """
    return ["cmd", "/c", "rmdir", "/s", "/q", str(temp_dir)]

def build_extract_frames_command(video_path: str, output_dir: Path) -> List[str]:
    """
    Строит команду для извлечения кадров из видео.
    
    Args:
        video_path: путь к видео файлу
        output_dir: папка для сохранения кадров
        
    Returns:
        список аргументов для subprocess
    """
    return [
        "ffmpeg",
        "-i", video_path,
        "-qscale:v", "1",
        "-qmin", "1",
        "-qmax", "1",
        "-vsync", "0",
        str(output_dir / "frame%08d.jpg")
    ]

def build_upscale_frames_command(config: TaskConfig) -> List[str]:
    """
    Строит команду для увеличения кадров в папке.
    
    Args:
        config: конфигурация с input_path (папка с кадрами)
            и output_path (папка для результатов)
        
    Returns:
        список аргументов для subprocess
    """
    cmd = build_command_for_image(config)
    cmd += ["-f", "jpg"]
    return cmd

def build_merge_video_command(
    upscaled_dir: Path,
    original_video: str,
    output_video: str,
    fps: float
) -> List[str]:
    """
    Строит команду для сборки видео из кадров с аудио из исходного.
    
    Args:
        upscaled_dir: папка с увеличенными кадрами
        original_video: путь к исходному видео (для аудио)
        output_video: путь к выходному видео файлу
        fps: частота кадров
        
    Returns:
        список аргументов для subprocess
    """
    return [
        "ffmpeg",
        "-i", str(upscaled_dir / "frame%08d.jpg"),
        "-i", original_video,
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:a", "copy",
        "-c:v", "libx264",
        "-r", str(fps),
        "-pix_fmt", "yuv420p",
        output_video
    ]
