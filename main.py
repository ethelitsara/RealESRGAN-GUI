"""
Точка входа в приложение RealESRGAN GUI.
Инициализирует Qt приложение, модель, представление и контроллер.
"""

import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

from controller import MainController
from model import AppModel
from view import MainView


def main() -> None:
    """
    Главная функция приложения.
    
    Создаёт экземпляры MVC компонентов и запускает event loop Qt.
    Выполняет следующие шаги:
        1. Инициализация QApplication
        2. Создание модели данных
        3. Создание представления (UI)
        4. Создание контроллера (связывает модель и представление)
        5. Отображение главного окна
        6. Запуск главного цикла обработки событий
    """
    app = QApplication(sys.argv)

    # Инициализируем компоненты MVC
    model = AppModel()
    view = MainView()
    controller = MainController(model, view)  # Контроллер хранится в сигналах

    # Показываем главное окно
    view.show()

    # Запускаем event loop и завершаем с соответствующим кодом
    sys.exit(app.exec())


if __name__ == "__main__":
    main()