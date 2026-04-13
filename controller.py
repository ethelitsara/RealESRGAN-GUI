"""
Контроллер приложения — связывает модель и представление.
"""
from handlers import BaseMediaHandler, ImageHandler, VideoHandler
from model import AppModel
from view import MainView


class MainController:
    """
    Контроллер приложения RealESRGAN GUI.
    Обрабатывает действия пользователя и управляет состоянием.
    """
    

    def __init__(self, model: AppModel, view: MainView) -> None:
        self.model = model
        self.view = view
        self.image_handler: ImageHandler = ImageHandler(model, view.get_image_widgets(), self._append_log)
        self.video_handler: VideoHandler = VideoHandler(model, view.get_video_widgets(), self._append_log)
        self.active_handler: BaseMediaHandler = self.image_handler

        self._bind_signals()

    def _bind_signals(self):
        self.view.tabs.currentChanged.connect(self._on_tab_changed)

        self.active_handler.bind_signals(self)

    def _on_tab_changed(self, index):
        self.active_handler.unbind_signals()

        self.active_handler = self.image_handler if index == 0 \
            else self.video_handler

        self.active_handler.bind_signals(self)
        self.active_handler.reset_settings()

    def start_processing(self):
        self.active_handler.start_processing()

    def toggle_log(self):
        log_output = self.active_handler.widgets.log_output
        log_output.setVisible(not log_output.isVisible())

    def clear_log(self):
        self.active_handler.widgets.log_output.clear()

    def toggle_advanced(self):
        visible = self.active_handler.widgets.advanced_check.isChecked()
        self.active_handler.widgets.tile_input.setVisible(visible)
        self.active_handler.widgets.gpu_input.setVisible(visible)
        self.active_handler.widgets.tta_check.setVisible(visible)

    def on_model_changed(self, model_name):
        is_x4plus = model_name in ["realesrgan-x4plus", "realesrgan-x4plus-anime"]
        scale_box = self.active_handler.widgets.scale_box

        if is_x4plus:
            scale_box.setCurrentText("4")
        else:
            scale_box.setCurrentText("2")

        scale_box.setEnabled(not is_x4plus)

    def _append_log(self, msg):
        log_output = self.active_handler.widgets.log_output
        log_output.append(msg)
