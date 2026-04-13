"""
Представление приложения RealESRGAN GUI.
Содержит все UI-компоненты и их компоновку.
"""
from pathlib import Path

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLabel, QComboBox, QLineEdit, QCheckBox,
    QTextEdit, QTabWidget
)

from utils import format_path


class MainView(QWidget):
    """
    Главное окно приложения.
    
    Содержит вкладки для работы с изображениями и видео.
    Отвечает только за отображение, не содержит бизнес-логики.
    """

    def __init__(self) -> None:
        """Инициализирует UI компоненты."""
        super().__init__()
        self.setWindowTitle("RealESRGAN GUI")
        self.setWindowIcon(QIcon("resources/icon.ico"))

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
        self.setFixedSize(320, 420)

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

        temp_label = QLabel("Видео режим будет добавлен позже")
        layout.addWidget(temp_label)
        layout.addStretch()

        widget.setLayout(layout)
        return widget

    # === Публичные методы для контроллера ===

    # Команды файлов и папок
    def set_input_files_count(self, count: int) -> None:
        """
        Обновляет отображение количества выбранных файлов.
        
        Args:
            count: количество файлов
        """
        self.input_path_label.setText(f"Файлы: {count} шт.")

    def set_output_folder(self, path: str) -> None:
        """
        Обновляет отображение выбранной папки вывода.
        
        Args:
            path: путь к папке
        """
        formatted = format_path(path)
        self.output_path_label.setText(f"Папка: {formatted}")   

    # Команды параметров
    def set_scale_enabled(self, enabled: bool) -> None:
        """
        Включает/отключает выбор масштаба.
        
        Args:
            enabled: True - доступен, False - заблокирован
        """
        self.scale_box.setEnabled(enabled)

    def get_scale(self) -> int:
        """Возвращает выбранный масштаб."""
        return int(self.scale_box.currentText())

    def get_model_name(self) -> str:
        """Возвращает выбранное имя модели."""
        return self.model_box.currentText()

    # Команды скрытого меню
    def get_advanced_visible(self) -> bool:
        """Возвращает видимость продвинутых настроек."""
        return self.advanced_check.isChecked()

    def set_advanced_visible(self, visible: bool) -> None:
        """Устанавливает видимость продвинутых настроек."""
        self.tile_input.setVisible(visible)
        self.gpu_input.setVisible(visible)
        self.tta_check.setVisible(visible)

    def get_tile_size(self) -> int:
        """
        Возвращает размер тайла из поля ввода.
        
        Returns:
            0 если поле пустое или содержит 0
        """
        text = self.tile_input.text()
        return int(text) if text else 0

    def get_gpu_id(self) -> str:
        """
        Возвращает ID GPU из поля ввода.
        
        Returns:
            "auto" если поле пустое, иначе введённое значение
        """
        text = self.gpu_input.text()
        return text if text else "auto"

    def get_tta_enabled(self) -> bool:
        """Возвращает состояние чекбокса TTA."""
        return self.tta_check.isChecked()

    # Команды лога
    def append_log(self, message: str) -> None:
        """
        Добавляет сообщение в лог-вывод.
        
        Args:
            message: текст сообщения
        """
        self.log_output.append(message)

    def clear_log(self) -> None:
        """Очищает лог-вывод."""
        self.log_output.clear()

    def set_log_visible(self, visible: bool) -> None:
        """Устанавливает видимость панели лога."""
        self.log_output.setVisible(visible)

    def is_log_visible(self) -> bool:
        """Возвращает видимость панели лога."""
        return self.log_output.isVisible()
