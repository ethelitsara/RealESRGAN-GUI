"""
Worker для асинхронного выполнения команд RealESRGAN.
Выполняет команды в отдельном потоке, не блокируя UI.
"""

import subprocess
from typing import List, Optional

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

    def __init__(self) -> None:
        """Инициализирует рабочий поток с пустым списком команд."""
        super().__init__()
        self._command_groups: List[List[List[str]]] = []  # Список команд для выполнения

    def set_commands(self, command_groups: List[List[List[str]]]) -> None:
        """
        Устанавливает группы команд для выполнения.
        
        Args:
            command_groups: список групп, где каждая группа - список команд для одного файла
                           Для изображений: [[cmd1], [cmd2], ...]
                           Для видео: [[cmd1, cmd2, cmd3, cmd4], [cmd1, cmd2, cmd3, cmd4], ...
        """
        self._command_groups = command_groups

    def run(self) -> None:
        """
        Выполняет все группы команд последовательно.
        Этот метод вызывается автоматически при запуске потока.
        """
        if not self._command_groups:
            return

        total_groups = len(self._command_groups)

        for group_idx, command_group in enumerate(self._command_groups, start=1):
            # Выполняем все команды в группе (для одного видео)
            for command in command_group:
                self._run_single_command(command)

            # Сигнализируем о завершении целой группы (одного видео)
            self.file_completed.emit(group_idx, total_groups)

        self.all_completed.emit()

    def _run_single_command(self, command: List[str]) -> None:
        """
        Выполняет одну команду через subprocess.
        
        Args:
            command: список аргументов для subprocess
            
        Note:
            check=False означает, что мы не выбрасываем исключение 
            при ненулевом коде возврата. Это важно, потому что программа 
            может завершиться с ошибкой, но мы не хотим, чтобы worker падал — 
            ошибка будет видна в логах.
        """
        creationflags = subprocess.CREATE_NO_WINDOW
        subprocess.run(
            command,
            stdout=subprocess.DEVNULL,   # Скрываем стандартный вывод
            stderr=subprocess.DEVNULL,   # Скрываем вывод ошибок
            text=True,                   # Работаем с текстовыми строками
            check=False,                 # Не проверяем код возврата
            creationflags=creationflags
        )
