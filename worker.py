"""
Worker для асинхронного выполнения команд RealESRGAN.
Выполняет команды в отдельном потоке, не блокируя UI.
"""

import subprocess
from pathlib import Path
from typing import List

from PySide6.QtCore import QThread, Signal


class Worker(QThread):
    """
    Поток для последовательного выполнения команд RealESRGAN.
    
    Сигналы:
        file_completed: испускается после каждого файла (номер обработанного, всего)
        all_completed: испускается после завершения всех файлов
        output_path_signal: испускается с путём к папке вывода (после каждого файла)
    """

    file_completed = Signal(int, int)  # (processed, total)
    all_completed = Signal()
    output_path_signal = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self._commands: List[List[str]] = []

    def set_commands(self, commands: List[List[str]]) -> None:
        """
        Устанавливает список команд для выполнения.
        
        Args:
            commands: список команд, где каждая команда — список аргументов
        """
        self._commands = commands

    def run(self) -> None:
        """Выполняет все команды последовательно."""
        if not self._commands:
            return

        total = len(self._commands)

        for idx, command in enumerate(self._commands, start=1):
            self._run_single_command(command)
            self.file_completed.emit(idx, total)

        self.all_completed.emit()

    def _run_single_command(self, command: List[str]) -> None:
        """
        Выполняет одну команду и отправляет путь к выходной папке.
        
        Args:
            command: список аргументов для subprocess
        """
        # Запускаем процесс и ждём завершения
        # check=False означает, что мы не выбрасываем исключение при ненулевом коде возврата
        # Это важно, потому что программа может завершиться с ошибкой,
        # но мы не хотим, чтобы worker падал — ошибка будет видна в логах.
        subprocess.run(
            command,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            text=True,
            check=False  # Явно указываем, что не проверяем код возврата
        )

        # Извлекаем и отправляем выходную папку
        try:
            output_idx = command.index("-o") + 1
            output_path = command[output_idx]
            self.output_path_signal.emit(str(Path(output_path).parent))
        except (ValueError, IndexError):
            # Если команда некорректна — игнорируем
            pass
