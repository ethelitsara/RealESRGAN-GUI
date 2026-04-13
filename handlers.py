from abc import ABC, abstractmethod
from pathlib import Path
from PySide6.QtCore import Signal
from PySide6.QtWidgets import QFileDialog
from commands import build_command_for_image, build_commands_for_video
from model import AppModel
from utils import generate_output_path, format_path, create_task_config
from worker import Worker

class BaseMediaHandler(ABC):
    def __init__(self, model: AppModel, widgets, log_func):
        self.model = model
        self.widgets = widgets
        self.log = log_func
        self.worker = None

        self._set_default_output_folder()

    def _set_default_output_folder(self) -> None:
        """Устанавливает рабочий стол как папку вывода по умолчанию."""
        default_path = str(Path.home() / "Desktop")
        self.model.output_folder = default_path
        self.widgets.output_label.setText(f"Папка вывода: {default_path}")

    def reset_settings(self) -> None:
        """Сбрасывает настройки UI к значениям по умолчанию."""
        # Значения по умолчанию
        self.widgets.scale_box.setCurrentText("2")
        self.widgets.model_box.setCurrentText("realesr-animevideov3")
        self.widgets.advanced_check.setChecked(False)
        self.widgets.tile_input.clear()
        self.widgets.gpu_input.clear()
        self.widgets.tta_check.setChecked(False)

        # Очищаем список файлов
        self.model.input_paths.clear()
        self.widgets.count_label.setText("Количество файлов: 0")

    def bind_signals(self, controller):
        self.widgets.input_btn.clicked.connect(self.select_input)
        self.widgets.output_btn.clicked.connect(self.select_output)
        self.widgets.clear_btn.clicked.connect(self.clear_list)
        self.widgets.start_btn.clicked.connect(controller.start_processing)
        self.widgets.log_btn.clicked.connect(controller.toggle_log)
        self.widgets.clear_log_btn.clicked.connect(controller.clear_log)
        self.widgets.advanced_check.stateChanged.connect(controller.toggle_advanced)
        self.widgets.model_box.currentTextChanged.connect(controller.on_model_changed)

    def unbind_signals(self):
        """Отключает все ранее подключённые сигналы."""
        try:
            self.widgets.input_btn.clicked.disconnect()
            self.widgets.output_btn.clicked.disconnect()
            self.widgets.clear_btn.clicked.disconnect()
            self.widgets.start_btn.clicked.disconnect()
            self.widgets.log_btn.clicked.disconnect()
            self.widgets.clear_log_btn.clicked.disconnect()
            self.widgets.advanced_check.stateChanged.disconnect()
            self.widgets.model_box.currentTextChanged.disconnect()
        except TypeError:
            # Если сигнал не был подключён, игнорируем
            pass

    @abstractmethod
    def select_input(self):
        """Открывает диалог выбора файлов (разный для фото/видео)."""
        pass

    @abstractmethod
    def build_commands(self):
        """Строит список команд для обработки (разный для фото/видео)."""
        pass

    def select_output(self):
        path = QFileDialog.getExistingDirectory()
        if not path:
            return
        self.model.output_folder = path
        self.widgets.output_label.setText(f"Папка вывода: {format_path(path)}")

    def clear_list(self):
        self.model.input_paths.clear()
        self.widgets.count_label.setText("Количество файлов: 0")

    def sync_view_to_model(self):
        self.model.scale = int(self.widgets.scale_box.currentText())
        self.model.model_name = self.widgets.model_box.currentText()
        self.model.tile_size = int(self.widgets.tile_input.text()) \
            if self.widgets.tile_input.text() else 0
        self.model.gpu_id = self.widgets.gpu_input.text() or "auto"
        self.model.tta = self.widgets.tta_check.isChecked()

    def generate_output_paths(self):
        output_folder = Path(self.model.output_folder)
        self.model.output_paths.clear()
        for p in self.model.input_paths:
            out = generate_output_path(Path(p), output_folder)
            self.model.output_paths.append(str(out))

    def start_processing(self):
        if not self.model.input_paths:
            self.log("Ошибка: не выбраны файлы")
            return False

        if not self.model.output_folder:
            self.log("Ошибка: не выбрана папка вывода")
            return False

        self.sync_view_to_model()
        self.generate_output_paths()

        commands = self.build_commands()

        self.worker = Worker()
        self.worker.set_commands(commands)
        self.worker.file_completed.connect(self.on_file_completed)
        self.worker.all_completed.connect(self.on_all_completed)
        self.worker.start()
        self.log("Начало обработки...")

    def on_file_completed(self, processed, total):
        if total > 1:
            self.log(f"Готово {processed}/{total}")

    def on_all_completed(self):
        self.log("✅ Все файлы обработаны!")
        self.open_output_folder(self.model.output_folder)

    def open_output_folder(self, path):
        import os
        os.startfile(path)

    def _add_paths(self, paths: list[str]) -> None:
        """Общая логика добавления путей в модель и обновления UI."""
        if not paths:
            return

        self.model.input_paths.extend(paths)
        self.widgets.count_label.setText(f"Количество: {len(self.model.input_paths)}")

class ImageHandler(BaseMediaHandler):
    def select_input(self):
        paths, _ = QFileDialog.getOpenFileNames(
            None, "Выбор изображений", "",
            f"Изображения ({' '.join(AppModel.EXTENSIONS_IMAGES)})"
        )

        self._add_paths(paths)

    def build_commands(self):
        cmds = []

        for i in range(self.model.files_count):
            config = create_task_config(self.model, i)
            cmds.append(build_command_for_image(config))

        return cmds

class VideoHandler(BaseMediaHandler):
    def reset_settings(self) -> None:
        """Сбрасывает настройки видео UI к значениям по умолчанию."""
        super().reset_settings()  # сбрасываем общие настройки
        self.widgets.keep_temp_check.setChecked(False)

    def select_input(self):
        paths, _ = QFileDialog.getOpenFileNames(
            None, "Выбор видео", "",
            f"Видео ({' '.join(AppModel.EXTENSIONS_VIDEO)})"
        )

        self._add_paths(paths)

    def sync_view_to_model(self):
        super().sync_view_to_model()
        self.model.keep_temp_frames = self.widgets.keep_temp_check.isChecked()

    def build_commands(self):
        cmds = []

        for i in range(self.model.files_count):
            config = create_task_config(
                self.model, i,
                keep_temp=self.model.keep_temp_frames
            )
            cmds.extend(build_commands_for_video(config))

        return cmds
