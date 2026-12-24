# Загрузка библиотек
import sys
# QApplication — объект-«двигатель» программы: создаётся первым, запускает цикл обработки событий (app.exec_())
# и без него ни один виджетне заработает.
# QMainWindow — главное окно приложения с готовым каркасом: заголовком, меню-баром, панелями инструментов,
# статус-баром и центральной областью для содержимого.
# QTabWidget — контейнер-«блокнот» с вкладками, который показывает нужный виджет при клике по корешку и сам прячет остальные.
from PyQt5.QtWidgets import QApplication, QMainWindow, QTabWidget
from input_tab import InputTab
from chart_tab import ChartTab

class MainWindow(QMainWindow):                   # главное окно: наследуется от QMainWindow
    def __init__(self):                          # конструктор окна
        super().__init__()                       # инициализация родителя QMainWindow
        self.setWindowTitle('Учёт виноградников')
        self.resize(800, 600)                    # стартовый размер окна
        tabs = QTabWidget()                      # контейнер-«блокнот» с вкладками
        tabs.addTab(InputTab(), 'Ввод данных')   # вкладка 1
        tabs.addTab(ChartTab(), 'Диаграмма')     # вкладка 2
        self.setCentralWidget(tabs)              # центральный виджет окна (только один)


if __name__ == '__main__':                       # запуск только при прямом вызове файла
    app = QApplication(sys.argv)                 # объект-приложение Qt (создаётся первым)
    w = MainWindow()                             # экземпляр главного окна
    w.show()                                     # показать окно
    sys.exit(app.exec_())                        # цикл событий + корректный код выхода
