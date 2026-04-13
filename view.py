"""
Представление приложения RealESRGAN GUI.
Содержит все UI-компоненты и их компоновку.
Реализует паттерн View из MVC.
"""

from dataclasses import dataclass
from typing import Optional

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QComboBox, QLineEdit, QCheckBox,
    QTextEdit, QTabWidget
)

from utils import format_path


@dataclass
class ImageWidgets:
    """
    Группа виджетов для вкладки изображений.
    Инкапсулирует все UI элементы для работы с изображениями.
    """
    input_btn: QPushButton          # Кнопка выбора файлов
    output_btn: QPushButton         # Кнопка выбора папки вывода
    clear_btn: QPushButton          # Кнопка очистки списка
    count_label: QLabel             # Метка с количеством файлов
    output_label: QLabel            # Метка с путём вывода
    scale_box: QComboBox            # Выбор масштаба (2,3,4)
    model_box: QComboBox            # Выбор модели
    advanced_check: QCheckBox       # Чекбокс расширенных настроек
    tile_input: QLineEdit           # Поле ввода размера тайла
    gpu_input: QLineEdit            # Поле ввода ID GPU
    tta_check: QCheckBox            # Чекбокс TTA
    start_btn: QPushButton          # Кнопка старта обработки
    log_btn: QPushButton            # Кнопка показа/скрытия лога
    clear_log_btn: QPushButton      # Кнопка очистки лога
    log_output: QTextEdit           # Текстовое поле для вывода логов


@dataclass
class VideoWidgets:
    """
    Группа виджетов для вкладки видео.
    Инкапсулирует все UI элементы для работы с видео.
    """
    input_btn: QPushButton          # Кнопка выбора видео
    output_btn: QPushButton         # Кнопка выбора папки вывода
    clear_btn: QPushButton          # Кнопка очистки списка
    count_label: QLabel             # Метка с количеством видео
    output_label: QLabel            # Метка с путём вывода
    scale_box: QComboBox            # Выбор масштаба (2,3,4)
    model_box: QComboBox            # Выбор модели
    keep_temp_check: QCheckBox      # Чекбокс сохранения временных кадров
    advanced_check: QCheckBox       # Чекбокс расширенных настроек
    tile_input: QLineEdit           # Поле ввода размера тайла
    gpu_input: QLineEdit            # Поле ввода ID GPU
    tta_check: QCheckBox            # Чекбокс TTA
    start_btn: QPushButton          # Кнопка старта обработки
    log_btn: QPushButton            # Кнопка показа/скрытия лога
    clear_log_btn: QPushButton      # Кнопка очистки лога
    log_output: QTextEdit           # Текстовое поле для вывода логов


class MainView(QWidget):
    """
    Главное окно приложения.
    
    Содержит вкладки для работы с изображениями и видео.
    Отвечает только за отображение, не содержит бизнес-логики.
    Следует принципу разделения ответственности (Separation of Concerns).
    """
    
    # Фиксированные размеры окна
    WINDOW_WIDTH = 320
    WINDOW_HEIGHT = 420

    def __init__(self) -> None:
        """Инициализирует UI компоненты и создаёт вкладки."""
        super().__init__()
        self.setWindowTitle("RealESRGAN GUI")
        self.setWindowIcon(QIcon("resources/icon.ico"))  # Иконка приложения

        # Создаём вкладки
        self.tabs = QTabWidget()
        self.image_tab = self._create_image_tab()
        self.video_tab = self._create_video_tab()

        self.tabs.addTab(self.image_tab, "Изображения")
        self.tabs.addTab(self.video_tab, "Видео")

        # Основной layout
        layout = QVBoxLayout()
        layout.addWidget(self.tabs)
        self.setLayout(layout)

        # Фиксируем начальный размер окна
        self.setFixedSize(self.WINDOW_WIDTH, self.WINDOW_HEIGHT)

    def _create_image_tab(self) -> QWidget:
        """
        Создаёт вкладку для обработки изображений.
        
        Returns:
            QWidget: виджет вкладки со всеми элементами управления
        """
        widget = QWidget()
        layout = QVBoxLayout()

        # === Строка выбора файлов ===
        selection_layout = QHBoxLayout()
        self.input_btn = QPushButton("Выбрать файл(ы)")
        self.output_btn = QPushButton("Выбрать папку вывода")
        selection_layout.addWidget(self.input_btn)
        selection_layout.addWidget(self.output_btn)

        # Количество файлов и кнопка очистки
        input_files_layout = QHBoxLayout()
        self.input_path_label = QLabel("Количество файлов: 0")
        self.input_path_label.setWordWrap(True)
        self.input_path_label.setStyleSheet("color:gray; font-size:12px;")
        self.input_clear_btn = QPushButton("Очистить список")
        self.input_clear_btn.setFixedWidth(self.output_btn.sizeHint().width())
        input_files_layout.addWidget(self.input_path_label)
        input_files_layout.addWidget(self.input_clear_btn)

        # Папка вывода
        self.output_path_label = QLabel("Папка вывода: не выбрана")
        self.output_path_label.setWordWrap(True)
        self.output_path_label.setStyleSheet("color:gray; font-size:12px;")

        # === Масштаб ===
        scale_layout = QHBoxLayout()
        self.scale_box = QComboBox()
        self.scale_box.addItems(["2", "3", "4"])
        scale_layout.addWidget(QLabel("Scale"))
        scale_layout.addWidget(self.scale_box)
        scale_layout.addStretch()

        # === Модель ===
        model_layout = QHBoxLayout()
        self.model_box = QComboBox()
        self.model_box.addItems([
            "realesr-animevideov3",
            "realesrgan-x4plus",
            "realesrgan-x4plus-anime"
        ])
        model_layout.addWidget(QLabel("Model"))
        model_layout.addWidget(self.model_box)
        model_layout.addStretch()

        # === Продвинутые настройки ===
        self.advanced_check = QCheckBox("Продвинутые настройки")
        self.tile_input = QLineEdit()
        self.tile_input.setPlaceholderText("Tile size (0 = auto)")
        self.tile_input.hide()
        
        self.gpu_input = QLineEdit()
        self.gpu_input.setPlaceholderText("GPU id (auto/0/1)")
        self.gpu_input.hide()
        
        self.tta_check = QCheckBox("TTA")
        self.tta_check.hide()

        # === Кнопки управления ===
        button_layout = QHBoxLayout()
        self.start_btn = QPushButton("Старт")
        self.log_btn = QPushButton("Показать лог")
        self.clear_log_btn = QPushButton("Очистить лог")
        button_layout.addWidget(self.start_btn)
        button_layout.addWidget(self.log_btn)
        button_layout.addWidget(self.clear_log_btn)
        button_layout.addStretch()

        # === Лог-вывод ===
        self.log_output = QTextEdit()
        self.log_output.hide()

        # === Сборка layout ===
        layout.addLayout(selection_layout)
        layout.addLayout(input_files_layout)
        layout.addWidget(self.output_path_label)
        layout.addLayout(scale_layout)
        layout.addLayout(model_layout)
        layout.addWidget(self.advanced_check)
        layout.addWidget(self.tile_input)
        layout.addWidget(self.gpu_input)
        layout.addWidget(self.tta_check)
        layout.addLayout(button_layout)
        layout.addWidget(self.log_output)
        layout.addStretch()

        widget.setLayout(layout)
        return widget

    def _create_video_tab(self) -> QWidget:
        """
        Создаёт вкладку для обработки видео.
        
        Returns:
            QWidget: виджет вкладки со всеми элементами управления
        """
        widget = QWidget()
        layout = QVBoxLayout()

        # === Строка выбора файлов ===
        selection_layout = QHBoxLayout()
        self.video_input_btn = QPushButton("Выбрать видео")
        self.video_output_btn = QPushButton("Выбрать папку вывода")
        selection_layout.addWidget(self.video_input_btn)
        selection_layout.addWidget(self.video_output_btn)

        # Количество файлов и кнопка очистки
        input_files_layout = QHBoxLayout()
        self.video_input_label = QLabel("Количество видео: 0")
        self.video_input_label.setWordWrap(True)
        self.video_input_label.setStyleSheet("color:gray; font-size:12px;")
        self.video_clear_btn = QPushButton("Очистить список")
        input_files_layout.addWidget(self.video_input_label)
        input_files_layout.addWidget(self.video_clear_btn)

        # Папка вывода
        self.video_output_label = QLabel("Папка вывода: не выбрана")
        self.video_output_label.setWordWrap(True)
        self.video_output_label.setStyleSheet("color:gray; font-size:12px;")

        # === Масштаб ===
        scale_layout = QHBoxLayout()
        self.video_scale_box = QComboBox()
        self.video_scale_box.addItems(["2", "3", "4"])
        scale_layout.addWidget(QLabel("Scale"))
        scale_layout.addWidget(self.video_scale_box)
        scale_layout.addStretch()

        # === Модель ===
        model_layout = QHBoxLayout()
        self.video_model_box = QComboBox()
        self.video_model_box.addItems([
            "realesr-animevideov3",
            "realesrgan-x4plus",
            "realesrgan-x4plus-anime"
        ])
        model_layout.addWidget(QLabel("Model"))
        model_layout.addWidget(self.video_model_box)
        model_layout.addStretch()

        # === Сохранять временные кадры ===
        self.keep_temp_check = QCheckBox("Сохранять временные кадры (для отладки)")

        # === Продвинутые настройки ===
        self.video_advanced_check = QCheckBox("Продвинутые настройки")
        self.video_tile_input = QLineEdit()
        self.video_tile_input.setPlaceholderText("Tile size (0 = auto)")
        self.video_tile_input.hide()
        
        self.video_gpu_input = QLineEdit()
        self.video_gpu_input.setPlaceholderText("GPU id (auto/0/1)")
        self.video_gpu_input.hide()
        
        self.video_tta_check = QCheckBox("TTA")
        self.video_tta_check.hide()

        # === Кнопки управления ===
        button_layout = QHBoxLayout()
        self.video_start_btn = QPushButton("Старт")
        self.video_log_btn = QPushButton("Показать лог")
        self.video_clear_log_btn = QPushButton("Очистить лог")
        button_layout.addWidget(self.video_start_btn)
        button_layout.addWidget(self.video_log_btn)
        button_layout.addWidget(self.video_clear_log_btn)
        button_layout.addStretch()

        # === Лог-вывод ===
        self.video_log_output = QTextEdit()
        self.video_log_output.hide()

        # === Сборка layout ===
        layout.addLayout(selection_layout)
        layout.addLayout(input_files_layout)
        layout.addWidget(self.video_output_label)
        layout.addLayout(scale_layout)
        layout.addLayout(model_layout)
        layout.addWidget(self.keep_temp_check)
        layout.addWidget(self.video_advanced_check)
        layout.addWidget(self.video_tile_input)
        layout.addWidget(self.video_gpu_input)
        layout.addWidget(self.video_tta_check)
        layout.addLayout(button_layout)
        layout.addWidget(self.video_log_output)
        layout.addStretch()

        widget.setLayout(layout)
        return widget

    # === Публичные методы для контроллера ===

    def get_image_widgets(self) -> ImageWidgets:
        """
        Возвращает все виджеты вкладки изображений в виде одного объекта.
        
        Returns:
            ImageWidgets: структурированная группа виджетов для изображений
        """
        return ImageWidgets(
            input_btn=self.input_btn,
            output_btn=self.output_btn,
            clear_btn=self.input_clear_btn,
            count_label=self.input_path_label,
            output_label=self.output_path_label,
            scale_box=self.scale_box,
            model_box=self.model_box,
            advanced_check=self.advanced_check,
            tile_input=self.tile_input,
            gpu_input=self.gpu_input,
            tta_check=self.tta_check,
            start_btn=self.start_btn,
            log_btn=self.log_btn,
            clear_log_btn=self.clear_log_btn,
            log_output=self.log_output
        )

    def get_video_widgets(self) -> VideoWidgets:
        """
        Возвращает все виджеты вкладки видео в виде одного объекта.
        
        Returns:
            VideoWidgets: структурированная группа виджетов для видео
        """
        return VideoWidgets(
            input_btn=self.video_input_btn,
            output_btn=self.video_output_btn,
            clear_btn=self.video_clear_btn,
            count_label=self.video_input_label,
            output_label=self.video_output_label,
            scale_box=self.video_scale_box,
            model_box=self.video_model_box,
            keep_temp_check=self.keep_temp_check,
            advanced_check=self.video_advanced_check,
            tile_input=self.video_tile_input,
            gpu_input=self.video_gpu_input,
            tta_check=self.video_tta_check,
            start_btn=self.video_start_btn,
            log_btn=self.video_log_btn,
            clear_log_btn=self.video_clear_log_btn,
            log_output=self.video_log_output
        )
