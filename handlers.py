"""
Обработчики для различных типов медиафайлов (изображения и видео).
Реализуют паттерн Strategy для обработки разных форматов.
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import List, Optional, Callable
from PySide6.QtCore import Signal
from PySide6.QtWidgets import QFileDialog
from commands import build_command_for_image, build_commands_for_video
from model import AppModel
from utils import generate_output_path, format_path, create_task_config
from worker import Worker


class BaseMediaHandler(ABC):
    """
    Абстрактный базовый класс для обработки медиафайлов.
    Определяет общий интерфейс и базовую функциональность.
    """
    
    def __init__(self, model: AppModel, widgets, log_func: Callable[[str], None]) -> None:
        """
        Инициализирует обработчик.
        
        Args:
            model: модель данных приложения
            widgets: группа виджетов для конкретной вкладки
            log_func: функция для добавления сообщений в лог
        """
        self.model = model
        self.widgets = widgets
        self.log = log_func
        self.worker: Optional[Worker] = None

        self._set_default_output_folder()

    def _set_default_output_folder(self) -> None:
        """Устанавливает рабочий стол как папку вывода по умолчанию."""
        default_path = str(Path.home() / "Desktop")
        self.model.output_folder = default_path
        self.widgets.output_label.setText(f"Папка вывода: {default_path}")

    def reset_settings(self) -> None:
        """Сбрасывает настройки UI к значениям по умолчанию."""
        # Общие настройки для изображений и видео
        self.widgets.scale_box.setCurrentText("2")
        self.widgets.model_box.setCurrentText("realesr-animevideov3")
        self.widgets.advanced_check.setChecked(False)
        self.widgets.tile_input.clear()
        self.widgets.gpu_input.clear()
        self.widgets.tta_check.setChecked(False)

        # Очищаем список выбранных файлов
        self.model.input_paths.clear()
        self.widgets.count_label.setText("Количество файлов: 0")

    def bind_signals(self, controller) -> None:
        """
        Подключает сигналы UI к слотам контроллера.
        
        Args:
            controller: экземпляр MainController
        """
        self.widgets.input_btn.clicked.connect(self.select_input)
        self.widgets.output_btn.clicked.connect(self.select_output)
        self.widgets.clear_btn.clicked.connect(self.clear_list)
        self.widgets.start_btn.clicked.connect(controller.start_processing)
        self.widgets.log_btn.clicked.connect(controller.toggle_log)
        self.widgets.clear_log_btn.clicked.connect(controller.clear_log)
        self.widgets.advanced_check.stateChanged.connect(controller.toggle_advanced)
        self.widgets.model_box.currentTextChanged.connect(controller.on_model_changed)

    def unbind_signals(self) -> None:
        """
        Отключает все ранее подключённые сигналы.
        Используется при переключении между вкладками для предотвращения утечек.
        """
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
            # TypeError возникает, если сигнал не был подключён
            pass

    @abstractmethod
    def select_input(self) -> None:
        """Открывает диалог выбора файлов (разный для фото/видео)."""
        pass

    @abstractmethod
    def build_commands(self) -> List[List[str]]:
        """Строит список команд для обработки (разный для фото/видео)."""
        pass

    def select_output(self) -> None:
        """
        Открывает диалог выбора папки для сохранения результатов.
        Обновляет модель и UI при выборе новой папки.
        """
        path = QFileDialog.getExistingDirectory()
        if not path:
            return
        
        self.model.output_folder = path
        self.widgets.output_label.setText(f"Папка вывода: {format_path(path)}")

    def clear_list(self) -> None:
        """Очищает список выбранных файлов и обновляет отображение."""
        self.model.input_paths.clear()
        self.widgets.count_label.setText("Количество файлов: 0")

    def sync_view_to_model(self) -> None:
        """Синхронизирует данные из UI с моделью."""
        self.model.scale = int(self.widgets.scale_box.currentText())
        self.model.model_name = self.widgets.model_box.currentText()
        self.model.tile_size = int(self.widgets.tile_input.text()) \
            if self.widgets.tile_input.text() else 0
        self.model.gpu_id = self.widgets.gpu_input.text() or "auto"
        self.model.tta = self.widgets.tta_check.isChecked()

    def generate_output_paths(self) -> None:
        """
        Генерирует уникальные пути для выходных файлов.
        Для каждого входного файла создаётся имя с хешем для избежания конфликтов.
        """
        output_folder = Path(self.model.output_folder)
        self.model.output_paths.clear()
        
        for input_path in self.model.input_paths:
            out_path = generate_output_path(Path(input_path), output_folder)
            self.model.output_paths.append(str(out_path))

    def start_processing(self) -> bool:
        """
        Запускает процесс обработки файлов в отдельном потоке.
        
        Returns:
            bool: True если обработка начата, False при ошибках валидации
        """
        # Валидация входных данных
        if not self.model.input_paths:
            self.log("Ошибка: не выбраны файлы")
            return False

        if not self.model.output_folder:
            self.log("Ошибка: не выбрана папка вывода")
            return False

        # Синхронизация UI с моделью и генерация путей
        self.sync_view_to_model()
        self.generate_output_paths()

        # Создание и запуск рабочего потока
        commands = self.build_commands()
        self.worker = Worker()
        self.worker.set_commands(commands)
        self.worker.file_completed.connect(self.on_file_completed)
        self.worker.all_completed.connect(self.on_all_completed)
        self.worker.start()
        
        self.log("Начало обработки...")
        return True

    def on_file_completed(self, processed: int, total: int) -> None:
        """
        Обработчик сигнала завершения обработки одного файла.
        
        Args:
            processed: количество обработанных файлов
            total: общее количество файлов
        """
        if total > 1:
            self.log(f"Готово {processed}/{total}")

    def on_all_completed(self) -> None:
        """Обработчик сигнала завершения обработки всех файлов."""
        self.log("✅ Все файлы обработаны!")
        self.open_output_folder(self.model.output_folder)

    def open_output_folder(self, path: str) -> None:
        """
        Открывает папку с результатами в проводнике.
        
        Args:
            path: путь к папке для открытия
        """
        import os
        os.startfile(path)  # Только для Windows

    def _add_paths(self, paths: List[str]) -> None:
        """
        Добавляет пути к файлам в модель и обновляет UI.
        
        Args:
            paths: список путей к файлам
        """
        if not paths:
            return

        self.model.input_paths.extend(paths)
        self.widgets.count_label.setText(f"Количество: {len(self.model.input_paths)}")


class ImageHandler(BaseMediaHandler):
    """Обработчик для изображений."""
    
    def select_input(self) -> None:
        """Открывает диалог выбора изображений."""
        paths, _ = QFileDialog.getOpenFileNames(
            None, 
            "Выбор изображений", 
            "",
            f"Изображения ({' '.join(AppModel.EXTENSIONS_IMAGES)})"
        )
        self._add_paths(paths)

    def build_commands(self) -> List[List[List[str]]]:
        """
        Строит команды для обработки каждого изображения.
        
        Returns:
            Список групп. Каждая группа - команда для RealESRGAN
        """
        commands = []
        for i in range(self.model.files_count):
            config = create_task_config(self.model, i)
            commands.append([build_command_for_image(config)])
        return commands


class VideoHandler(BaseMediaHandler):
    """Обработчик для видеофайлов."""
    
    def reset_settings(self) -> None:
        """Сбрасывает настройки видео UI к значениям по умолчанию."""
        super().reset_settings()  # Сбрасываем общие настройки
        self.widgets.keep_temp_check.setChecked(False)  # Доп. настройка для видео

    def select_input(self) -> None:
        """Открывает диалог выбора видеофайлов."""
        paths, _ = QFileDialog.getOpenFileNames(
            None,
            "Выбор видео",
            "",
            f"Видео ({' '.join(AppModel.EXTENSIONS_VIDEO)})"
        )
        self._add_paths(paths)

    def sync_view_to_model(self) -> None:
        """Синхронизирует настройки видео из UI с моделью."""
        super().sync_view_to_model()
        self.model.keep_temp_frames = self.widgets.keep_temp_check.isChecked()

    def build_commands(self) -> List[List[List[str]]]:
        """
        Строит последовательности команд для обработки каждого видео.
        
        Returns:
            Список групп. Каждая группа - список команд для обработки одного видео
        """
        commands = []
        for i in range(self.model.files_count):
            config = create_task_config(
                self.model, 
                i,
                keep_temp=self.model.keep_temp_frames
            )
            commands.append(build_commands_for_video(config))
        return commands
