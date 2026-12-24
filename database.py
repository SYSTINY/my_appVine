# Загрузка библиотек
from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey
# create_engine — создаёт подключение к базе данных
# Column — описывает колонку таблицы; ForeignKey — внешний ключ (ссылка на другую таблицу)
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
# declarative_base — базовый класс моделей (каждая таблица БД = класс Python, ORM-подход)
# sessionmaker — фабрика сессий: через неё читаем и пишем в БД
# relationship — связывает модели между собой (виноградник ↔ участки ↔ записи работ)
import os, sys
Base = declarative_base()                        # базовый класс моделей


class Vineyard(Base):                            # таблица виноградников
    __tablename__ = 'Vineyards'
    id               = Column('ID', Integer, primary_key=True)   # первичный ключ
    name             = Column('Name', String)                    # название
    location         = Column('Location', String)                # расположение
    established_date = Column('Established_Date', String)        # дата основания (ГГГГ-ММ-ДД)
    area             = Column('Area', Float)                     # площадь, га
    plots            = relationship('Plot', back_populates='vineyard')  # участки виноградника


class SoilType(Base):                            # справочник типов почвы
    __tablename__ = 'Soil_types'
    id          = Column('ID', Integer, primary_key=True)
    type_name   = Column('Type_name', String)
    description = Column('Description', String)


class GrapeVariety(Base):                        # справочник сортов винограда
    __tablename__ = 'Grape_varieties'
    id             = Column('ID', Integer, primary_key=True)
    name           = Column('Name', String)
    description    = Column('Description', String)
    harvest_season = Column('Harvest_Season', String)            # сезон сбора урожая


class CareType(Base):                            # справочник видов работ по уходу
    __tablename__ = 'Care_types'
    id          = Column('ID', Integer, primary_key=True)
    type_name   = Column('Type_name', String)
    description = Column('Description', String)


class Worker(Base):                              # справочник работников
    __tablename__ = 'Workers'
    id           = Column('ID', Integer, primary_key=True)
    fio          = Column('FIO', String)                          # ФИО
    profession   = Column('Profession', String)                   # должность
    phone_number = Column('Phone_number', String)
    e_mail       = Column('e_mail', String)


class Plot(Base):                                # участок виноградника
    __tablename__ = 'Plots'
    id                = Column('ID', Integer, primary_key=True)
    vineyard_id       = Column('Vineyard_ID', Integer, ForeignKey('Vineyards.ID'))
    area              = Column('Area', Float)                     # площадь участка, га
    soil_type_id      = Column('Soil_Type_ID', Integer, ForeignKey('Soil_types.ID'))
    grape_variety_id  = Column('Grape_Variety_ID', Integer, ForeignKey('Grape_varieties.ID'))
    vineyard          = relationship('Vineyard', back_populates='plots')
    soil_type         = relationship('SoilType')
    grape_variety     = relationship('GrapeVariety')


class WorkRecord(Base):                          # запись о проведённой работе
    __tablename__ = 'Work_Records'
    id              = Column('ID', Integer, primary_key=True)
    plot_id         = Column('Plot_ID', Integer, ForeignKey('Plots.ID'))
    work_date       = Column('Work_Date', String)                 # дата работ (ГГГГ-ММ-ДД)
    care_type_id    = Column('Care_Type_ID', Integer, ForeignKey('Care_types.ID'))
    worker_id       = Column('Worker_ID', Integer, ForeignKey('Workers.ID'))
    notes           = Column('Notes', String)                     # примечание
    harvested_cent  = Column('Harvested_cent', Integer)           # собрано, центнеров
    plot            = relationship('Plot')


def db_path():
    # путь к файлу БД рядом с кодом (при упаковке в .exe — рядом с .exe)
    base = os.path.dirname(sys.executable if getattr(sys, 'frozen', False)
                           else os.path.abspath(__file__))
    return os.path.join(base, 'vineyards.db')


engine = create_engine(f'sqlite:///{db_path()}')  # подключение к SQLite: vineyards.db
Base.metadata.create_all(engine)                  # создать таблицы, если БД пуста
session = sessionmaker(bind=engine)()             # общая сессия для вкладок


def yield_per_hectare(harvested_cent, plot_area):
    # расчёт: урожайность участка = собрано центнеров / площадь, га
    # возвращает None при некорректных данных (деление на ноль, отрицательная площадь)
    try:
        if plot_area <= 0:
            return None
        return harvested_cent / plot_area
    except (TypeError, ValueError):
        return None
