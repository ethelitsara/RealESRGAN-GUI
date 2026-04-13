import subprocess
import tempfile
from pathlib import Path


def create_temp_dirs() -> tuple[Path, Path, Path]:
    """
    Создаёт временные папки для обработки видео.
    
    Returns:
        tuple[Path, Path, Path]: (temp_dir, frames_dir, upscaled_dir)
    """
    temp_dir = Path(tempfile.mkdtemp(prefix="realesrgan_video_"))
    frames_dir = temp_dir / "tmp_frames"
    upscaled_dir = temp_dir / "out_frames"

    frames_dir.mkdir(parents=True, exist_ok=True)
    upscaled_dir.mkdir(parents=True, exist_ok=True)

    return temp_dir, frames_dir, upscaled_dir

def get_video_fps(video_path: str) -> float:
    """Получает FPS видео."""
    cmd = [
        "ffprobe",
        "-v", "error",
        "-select_streams", "v:0",
        "-show_entries", "stream=r_frame_rate",
        "-of", "default=noprint_wrappers=1:nokey=1",
        video_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    fps_str = result.stdout.strip()

    if not fps_str:
        return 24.0

    if "/" in fps_str:
        num, den = fps_str.split("/")
        return float(num) / float(den) if float(den) != 0 else 24.0

    return float(fps_str)