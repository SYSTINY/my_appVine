# Загрузка библиотек
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QComboBox,
                             QPushButton, QLabel)
# QWidget — базовый класс виджета; QComboBox — выпадающий список (фильтры);
# QPushButton — кнопка «Показать диаграмму»; QLabel — метки
from PyQt5.QtCore import Qt
# Qt — курсоры «рука»/«стрелка» при наведении на столбцы
from sqlalchemy import func
# func — агрегатные функции SQL (SUM для итоговых сборов по виноградникам/участкам)
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
# FigureCanvas — «холст»: адаптер между matplotlib-фигурой и Qt-виджетом
from matplotlib.figure import Figure
# Figure — сама фигура matplotlib
from database import session, Vineyard, Plot, WorkRecord
# session — сессия БД; Vineyard/Plot/WorkRecord — модели таблиц vineyards.db


class ChartTab(QWidget):                   # вкладка 2 — фильтры и диаграмма
    def __init__(self):
        super().__init__()                 # инициализация родителя QWidget
        lay = QVBoxLayout(self)            # корневой вертикальный слой

        # ---- панель фильтров (горизонтальный слой) ----
        flt = QHBoxLayout()
        # фильтр по винограднику: 'Все' = суммарно по всем, иначе — по участкам виноградника
        self.f_vineyard = QComboBox()
        self.f_vineyard.addItem('Все')
        self.f_vineyard.addItems([v.name for v in session.query(Vineyard).all()])
        btn = QPushButton('Показать диаграмму')
        btn.clicked.connect(self.draw)    # событие: клик → построение диаграммы
        for w in (QLabel('Виноградник:'), self.f_vineyard, btn): flt.addWidget(w)
        lay.addLayout(flt)                # панель фильтров в корневой слой

        # ---- холст с графиком ----
        self.figure = Figure(figsize=(6, 4))
        self.canvas = FigureCanvas(self.figure)
        lay.addWidget(self.canvas)

        # события мыши: клик по столбцу и наведение курсора
        self.canvas.mpl_connect('button_press_event', self.on_click)  # клик по столбцу
        self.canvas.mpl_connect('motion_notify_event', self.on_move)  # курсор-«рука»

    def draw(self):                        # построить диаграмму по фильтру
        # ---- собрать данные: итоговые сборы (центнеры) как пары (подпись, сумма) ----
        if self.f_vineyard.currentText() == 'Все':
            # по каждому винограднику: сумма всех сборов его участков
            rows = (session.query(Vineyard.name,
                                  func.sum(WorkRecord.harvested_cent))
                    .join(Plot, Plot.vineyard_id == Vineyard.id)
                    .join(WorkRecord, WorkRecord.plot_id == Plot.id)
                    .group_by(Vineyard.id)
                    .order_by(Vineyard.id)
                    .all())
            data = [(r[0], r[1] or 0) for r in rows]
            title = 'Сбор урожая по виноградникам, ц'
        else:
            # по каждому участку выбранного виноградника: сумма сборов
            v = session.query(Vineyard).filter_by(
                name=self.f_vineyard.currentText()).first()
            if v:
                rows = (session.query(Plot.id, func.sum(WorkRecord.harvested_cent))
                        .join(WorkRecord, WorkRecord.plot_id == Plot.id)
                        .filter(Plot.vineyard_id == v.id)
                        .group_by(Plot.id)
                        .order_by(Plot.id)
                        .all())
                data = [(f'Участок {r[0]}', r[1] or 0) for r in rows]
            else:
                data = []
            title = f'Сбор урожая по участкам — {self.f_vineyard.currentText()}'
        labels = [d[0] for d in data]
        vals   = [d[1] for d in data]
        self._rows = data                  # пары (подпись, сумма) для событий клика

        # ---- нарисовать ----
        self.figure.clear()                # очистить холст от предыдущего графика
        ax = self.figure.add_subplot(111)
        if not data:
            ax.text(0.5, 0.5, 'Нет данных', ha='center', va='center')
        else:
            bars = ax.bar(range(len(vals)), vals, color='#7b4a9d')   # столбцы
            ax.set_xticks(range(len(labels)))
            ax.set_xticklabels(labels, rotation=45, ha='right', fontsize=8)
            ax.set_ylabel('Собрано, центнеров')
            ax.set_title(title)
            ax.grid(axis='y', alpha=0.3)
            self._bars = bars
        self.canvas.draw()                 # перерисовать холст

    def on_click(self, event):             # клик по столбцу — данные в заголовок окна
        if event.inaxes and hasattr(self, '_bars'):
            for i, bar in enumerate(self._bars):
                if bar.contains(event)[0]:
                    name = self._rows[i][0]
                    total = self._rows[i][1] or 0
                    self.setWindowTitle(f'{name}: собрано {total} ц')
                    break

    def on_move(self, event):              # курсор-«рука» над столбцом
        if event.inaxes and hasattr(self, '_bars'):
            over = any(bar.contains(event)[0] for bar in self._bars)
            self.canvas.setCursor(Qt.PointingHandCursor if over else Qt.ArrowCursor)
