# Загрузка библиотек
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QComboBox,
                             QLineEdit, QPushButton, QLabel, QMessageBox)
# QWidget — базовый виджет (вкладка)
# QVBoxLayout/QHBoxLayout — компоновщики
# QComboBox — выпадающий список
# QLineEdit — поле ввода
# QPushButton — кнопка; QLabel — метка; QMessageBox — всплывающее окно
from datetime import datetime
from database import session, Vineyard, Plot, CareType, Worker, WorkRecord, yield_per_hectare
# session — общая сессия БД; модели — таблицы vineyards.db;
# yield_per_hectare — расчёт урожайности (центнеров с гектара)


class InputTab(QWidget):                   # вкладка 1 — ввод данных о работах
    def __init__(self):                    # конструктор вкладки
        super().__init__()                 # инициализация родителя QWidget
        lay = QVBoxLayout(self)            # вертикальная компоновка

        # --- поля ввода ---
        self.vineyard = QComboBox()        # виноградник
        self.vineyard.addItems([v.name for v in session.query(Vineyard).all()])
        self.plot     = QComboBox()        # участок (зависит от виноградника)
        self.care     = QComboBox()        # вид работ
        self.care.addItems([c.type_name for c in session.query(CareType).all()])
        self.worker   = QComboBox()        # работник
        self.worker.addItems([w.fio for w in session.query(Worker).all()])
        self.date     = QLineEdit()
        self.date.setPlaceholderText('ГГГГ-ММ-ДД')                 # дата работ
        self.harvest  = QLineEdit()
        self.harvest.setPlaceholderText('Собрано, центнеров')      # объём сбора
        self.notes    = QLineEdit()
        self.notes.setPlaceholderText('Примечание')                # примечание
        self.result   = QLabel('Урожайность: —')                   # метка результата

        # строки «подпись + поле»
        for lbl, w in [('Виноградник:', self.vineyard), ('Участок:', self.plot),
                       ('Вид работ:', self.care), ('Работник:', self.worker),
                       ('Дата:', self.date), ('Собрано, ц:', self.harvest),
                       ('Примечание:', self.notes)]:
            row = QHBoxLayout()
            row.addWidget(QLabel(lbl))
            row.addWidget(w)                                 # подпись + поле в строку
            lay.addLayout(row)                               # строку — в форму

        # событие: смена виноградника → обновить список участков (сигнал → обработчик)
        self.vineyard.currentTextChanged.connect(self._reload_plots)
        self._reload_plots()                                 # заполнить участки первым виноградником

        # кнопки
        b1 = QPushButton('Рассчитать урожайность')
        b1.clicked.connect(self.calc)  # клик → вызов функции calc
        b2 = QPushButton('Сохранить в БД')
        b2.clicked.connect(self.save)  # клик → вызов функции save
        for w in (self.result, b1, b2): lay.addWidget(w)    # добавить в форму
        lay.addStretch()                                    # прижать форму кверху

    def _reload_plots(self):             # обработчик события: списки участков при смене виноградника
        # найти id выбранного виноградника по названию и показать его участки
        v = session.query(Vineyard).filter_by(name=self.vineyard.currentText()).first()
        self.plot.clear()
        if v:
            for p in v.plots:
                self.plot.addItem(f'Участок {p.id} ({p.grape_variety.name}, {p.area} га)')

    def _plot_ids(self):
        # id участков выбранного виноградника (порядок совпадает с пунктами списка)
        v = session.query(Vineyard).filter_by(name=self.vineyard.currentText()).first()
        return [p.id for p in v.plots] if v else []

    def _selected_plot(self):            # объект выбранного участка (или None)
        ids = self._plot_ids()
        idx = self.plot.currentIndex()
        if not ids or idx < 0 or idx >= len(ids):
            return None
        return session.get(Plot, ids[idx])

    def _harvest(self):                  # собрать данные формы и посчитать урожайность
        # центнеров / площадь участка = ц/га; None при некорректном вводе
        p = self._selected_plot()
        if p is None:                     # участок не выбран
            return None
        try:
            return yield_per_hectare(int(self.harvest.text()), p.area)
        except ValueError:
            return None

    def calc(self):                      # кнопка «Рассчитать»
        y = self._harvest()
        if y is None:                    # не удалось посчитать
            QMessageBox.warning(self, 'Ошибка', 'Заполните поле «Собрано, ц» корректно')
        else:
            self.result.setText(f'Урожайность: {y:.2f} ц/га')   # вывод результата

    def save(self):                      # кнопка «Сохранить»
        p = self._selected_plot()
        y = self._harvest()
        # валидация: участок выбран, сбор — число, дата — в формате ГГГГ-ММ-ДД
        try:
            datetime.strptime(self.date.text(), '%Y-%m-%d')
        except ValueError:
            QMessageBox.warning(self, 'Ошибка', 'Заполните все поля корректно (дата: ГГГГ-ММ-ДД)')
            return
        if p is None or y is None:
            QMessageBox.warning(self, 'Ошибка', 'Заполните все поля корректно')
            return
        c = session.query(CareType).filter_by(
            type_name=self.care.currentText()).first()
        w = session.query(Worker).filter_by(fio=self.worker.currentText()).first()
        session.add(WorkRecord(plot_id=p.id, work_date=self.date.text(),
                               care_type_id=c.id, worker_id=w.id,
                               notes=self.notes.text(),
                               harvested_cent=int(self.harvest.text())))  # запись в БД
        session.commit()                 # записать в БД
        QMessageBox.information(self, 'Готово', 'Запись сохранена')
        self.result.setText('Урожайность: —')                # сброс метки
        for e in (self.date, self.harvest, self.notes):
            e.clear()                    # очистить поля
