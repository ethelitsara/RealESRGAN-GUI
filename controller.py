"""
Контроллер приложения — связывает модель и представление.
"""

from pathlib import Path

from PySide6.QtWidgets import QFileDialog

from model import AppModel, TaskConfig
from view import MainView
from utils import (
    build_command, generate_output_path,
    create_base_config
)
from worker import Worker


class MainController:
    """
    Контроллер приложения RealESRGAN GUI.
    Обрабатывает действия пользователя и управляет состоянием.
    """

    def __init__(self, model: AppModel, view: MainView) -> None:
        self.model = model
        self.view = view
        self._task_config: TaskConfig = create_base_config(self.model)
        self._worker: Worker | None = None

        # Устанавливаем папку вывода по умолчанию
        self._set_default_output_folder()

        self._bind_signals()

    # ==================== Инициализация ====================
    def _set_default_output_folder(self) -> None:
        """Устанавливает рабочий стол как папку вывода по умолчанию."""
        default_path = str(Path.home() / "Desktop")
        self.model.output_folder = default_path
        self.view.set_output_folder(default_path)

    def _bind_signals(self) -> None:
        """Подключает сигналы UI к методам контроллера."""
        self.view.input_btn.clicked.connect(self._select_input)
        self.view.output_btn.clicked.connect(self._select_output)
        self.view.start_btn.clicked.connect(self._start_processing)
        self.view.log_btn.clicked.connect(self._toggle_log)
        self.view.advanced_check.stateChanged.connect(self._toggle_advanced)
        self.view.model_box.currentTextChanged.connect(self._on_model_changed)

    # ==================== Обработчики UI ====================

    def _select_input(self) -> None:
        """Открывает диалог выбора файлов."""
        paths, _ = QFileDialog.getOpenFileNames(
            self.view,
            "Выберите изображения",
            "",
            f"Изображения ({' '.join(self.model.EXTENSIONS)})"
        )

        if not paths:
            return

        self.model.input_paths = paths
        self.view.set_input_files_count(len(paths))

    def _select_output(self) -> None:
        """Открывает диалог выбора папки для результатов."""
        path = QFileDialog.getExistingDirectory()
        if not path:
            return

        self.model.output_folder = path
        self.view.set_output_folder(path)

    def _toggle_advanced(self) -> None:
        """Показывает/скрывает продвинутые настройки."""
        visible = self.view.get_advanced_visible()
        self.view.set_advanced_visible(visible)

    def _toggle_log(self) -> None:
        """Показывает/скрывает панель лога."""
        self.view.set_log_visible(not self.view.is_log_visible())

    def _on_model_changed(self, model_name: str) -> None:
        """
        Обрабатывает смену модели.
        Для моделей x4plus фиксирует масштаб = 4.
        """
        is_x4plus = model_name in ["realesrgan-x4plus", "realesrgan-x4plus-anime"]
        if is_x4plus:
            self.view.scale_box.setCurrentText("4")
        self.view.set_scale_enabled(not is_x4plus)

    # ==================== Обработка ====================

    def _start_processing(self) -> None:
        """Запускает обработку выбранных файлов."""
        if not self.model.input_paths:
            self.view.append_log("Ошибка: не выбраны файлы")
            return

        if not self.model.output_folder:
            self.view.append_log("Ошибка: не выбрана папка вывода")
            return

        self._sync_view_to_model()
        self._generate_output_paths()

        commands = self._build_commands_list()

        self._worker = Worker()
        self._worker.set_commands(commands)
        self._worker.file_completed.connect(self._on_file_completed)
        self._worker.all_completed.connect(self._on_all_completed)
        self._worker.output_path_signal.connect(self._open_output_folder)
        self._worker.start()

        self.view.append_log(f"Начало обработки {self.model.files_count} файлов")

    def _on_file_completed(self, processed: int, total: int) -> None:
        """Обработчик завершения одного файла."""
        self.view.append_log(f"Готово {processed}/{total}")

    def _on_all_completed(self) -> None:
        """Обработчик завершения всех файлов."""
        self.view.append_log("✅ Все файлы обработаны")
        self._open_output_folder(self.model.output_folder)

    # ==================== Вспомогательные методы ====================

    def _sync_view_to_model(self) -> None:
        """Переносит настройки из UI в модель."""
        self.model.scale = self.view.get_scale()
        self.model.model_name = self.view.get_model_name()
        self.model.tile_size = self.view.get_tile_size()
        self.model.gpu_id = self.view.get_gpu_id()
        self.model.tta = self.view.get_tta_enabled()

    def _generate_output_paths(self) -> None:
        """Генерирует пути для всех выходных файлов."""
        output_folder = Path(self.model.output_folder)
        self.model.output_paths.clear()

        for input_path_str in self.model.input_paths:
            input_path = Path(input_path_str)
            output_path = generate_output_path(input_path, output_folder)
            self.model.output_paths.append(str(output_path))

    def _build_commands_list(self) -> list:
        """Строит список команд для всех файлов."""
        commands = []

        for i in range(self.model.files_count):
            self._task_config.input_path = self.model.input_paths[i]
            self._task_config.output_path = self.model.output_paths[i]
            commands.append(build_command(self._task_config))

        return commands

    def _open_output_folder(self, path: str) -> None:
        """Открывает папку в проводнике Windows."""
        import os
        os.startfile(path)
