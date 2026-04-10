"""
Точка входа в приложение RealESRGAN GUI.
Инициализирует Qt приложение, модель, представление и контроллер.
"""

import sys
from PySide6.QtWidgets import QApplication

from controller import MainController
from model import AppModel
from view import MainView


def main() -> None:
    """
    Главная функция приложения.
    
    Создаёт экземпляры MVC компонентов и запускает event loop Qt.
    """
    # Создаём приложение Qt
    app = QApplication(sys.argv)

    # Инициализируем компоненты MVC
    model = AppModel()
    view = MainView()
    controller = MainController(model, view)  # noqa: F841 (контроллер живёт через ссылки в сигналах)

    # Показываем главное окно
    view.show()

    # Запускаем event loop
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
