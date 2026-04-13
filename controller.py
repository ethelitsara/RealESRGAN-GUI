"""
Контроллер приложения — связывает модель и представление.
Реализует паттерн MVC (Model-View-Controller).
"""

from typing import Optional
from handlers import BaseMediaHandler, ImageHandler, VideoHandler
from model import AppModel
from view import MainView


class MainController:
    """
    Контроллер приложения RealESRGAN GUI.
    Обрабатывает действия пользователя и управляет состоянием.
    Координирует взаимодействие между моделью данных и пользовательским интерфейсом.
    """
    
    def __init__(self, model: AppModel, view: MainView) -> None:
        """
        Инициализирует контроллер и создаёт обработчики для вкладок.
        
        Args:
            model: модель данных приложения
            view: главное окно интерфейса
        """
        self.model = model
        self.view = view
        
        # Создаём обработчики для каждого типа медиа
        self.image_handler: ImageHandler = ImageHandler(
            model, 
            view.get_image_widgets(), 
            self._append_log
        )
        self.video_handler: VideoHandler = VideoHandler(
            model, 
            view.get_video_widgets(), 
            self._append_log
        )
        
        # Активный обработчик (по умолчанию - изображения)
        self.active_handler: BaseMediaHandler = self.image_handler

        self._bind_signals()

    def _bind_signals(self) -> None:
        """Подключает сигналы UI к слотам контроллера."""
        self.view.tabs.currentChanged.connect(self._on_tab_changed)
        self.active_handler.bind_signals(self)

    def _on_tab_changed(self, index: int) -> None:
        """
        Обрабатывает переключение между вкладками.
        
        Args:
            index: индекс выбранной вкладки (0 - изображения, 1 - видео)
        """
        # Отключаем сигналы старого обработчика
        self.active_handler.unbind_signals()

        # Переключаем активный обработчик
        self.active_handler = self.image_handler if index == 0 else self.video_handler

        # Подключаем сигналы нового обработчика
        self.active_handler.bind_signals(self)
        
        # Сбрасываем настройки до значений по умолчанию
        self.active_handler.reset_settings()

    def start_processing(self) -> None:
        """Запускает обработку файлов в активном обработчике."""
        self.active_handler.start_processing()

    def toggle_log(self) -> None:
        """Показывает/скрывает панель с логами."""
        log_output = self.active_handler.widgets.log_output
        log_output.setVisible(not log_output.isVisible())

    def clear_log(self) -> None:
        """Очищает текстовое поле с логами."""
        self.active_handler.widgets.log_output.clear()

    def toggle_advanced(self) -> None:
        """
        Показывает/скрывает расширенные настройки (Tile size, GPU ID, TTA)
        в зависимости от состояния чекбокса.
        """
        visible = self.active_handler.widgets.advanced_check.isChecked()
        self.active_handler.widgets.tile_input.setVisible(visible)
        self.active_handler.widgets.gpu_input.setVisible(visible)
        self.active_handler.widgets.tta_check.setVisible(visible)

    def on_model_changed(self, model_name: str) -> None:
        """
        Обрабатывает смену модели. Для моделей x4plus принудительно устанавливает
        масштаб 4 и блокирует выбор масштаба.
        
        Args:
            model_name: название выбранной модели
        """
        # Модели x4plus поддерживают только масштаб 4
        is_x4plus = model_name in ["realesrgan-x4plus", "realesrgan-x4plus-anime"]
        scale_box = self.active_handler.widgets.scale_box

        if is_x4plus:
            scale_box.setCurrentText("4")
            scale_box.setEnabled(False)  # Блокируем выбор масштаба
        else:
            scale_box.setCurrentText("2")
            scale_box.setEnabled(True)   # Разблокируем выбор масштаба
            # Масштаб остаётся текущим (не сбрасываем)

    def _append_log(self, msg: str) -> None:
        """
        Добавляет сообщение в лог активного обработчика.
        
        Args:
            msg: текст сообщения для логирования
        """
        log_output = self.active_handler.widgets.log_output
        log_output.append(msg)
