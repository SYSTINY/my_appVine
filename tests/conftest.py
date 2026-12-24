# Импортируем модуль os — нужен для установки переменной окружения QT_QPA_PLATFORM
import os
# Импортируем pytest — фреймворк для написания и запуска тестов
import pytest

# Устанавливаем переменную окружения QT_QPA_PLATFORM в значение 'offscreen',
# ЕСЛИ она ещё не задана (setdefault не перезаписывает существующее значение).
# 'offscreen' — это «платформа без экрана»: Qt будет работать без реального дисплея
# (важно для CI/сервера, где нет графического окружения, иначе QApplication не запустится).
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

# Импортируем QApplication — обязательный объект Qt-приложения.
# Он нужен для создания любых виджетов (без него PyQt упадёт с ошибкой).
from PyQt5.QtWidgets import QApplication

# Фикстура pytest:
# - scope='session' — создаётся ОДИН раз на всю сессию тестов (общий для всех тестов),
#   т.к. QApplication должен быть единственным на процесс.
# - autouse=True — фикстура применяется автоматически ко всем тестам,
#   даже если тест её явно не запрашивает.
@pytest.fixture(scope='session', autouse=True)
def qapp():
    """Один QApplication на все тесты."""
    # Возвращаем уже существующий экземпляр QApplication, если он есть,
    # иначе создаём новый с пустым списком аргументов.
    # Это защищает от ошибки "QApplication уже существует".
    return QApplication.instance() or QApplication([])

# Ещё одна фикстура:
# - autouse=True — применяется ко всем тестам автоматически (каждый тест получает чистую БД).
# - без scope — по умолчанию scope='function', т.е. пересоздаётся на КАЖДЫЙ тест.
# - параметр monkeypatch — встроенная фикстура pytest для временной подмены атрибутов
#   (после теста все подмены автоматически откатываются).
@pytest.fixture(autouse=True)
def clean_db(monkeypatch):
    """Свежая БД в памяти для каждого теста."""
    # Импортируем функции SQLAlchemy для создания движка и фабрики сессий
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    # Импортируем тестируемые модули: database (модели+Base), input_tab, chart_tab
    # (эти модули в своём коде используют глобальную переменную `session`)
    import database, input_tab, chart_tab

    # Создаём движок SQLite в оперативной памяти:
    # 'sqlite:///:memory:' — база живёт только в RAM, при закрытии соединения исчезает.
    # Идеально для тестов: быстро, изолированно, не трогает реальный файл БД.
    engine = create_engine('sqlite:///:memory:')
    # Создаём в этой in-memory БД все таблицы, описанные в database.Base
    # (Base.metadata — реестр всех ORM-моделей, наследников Base).
    database.Base.metadata.create_all(engine)
    # Создаём фабрику сессий, привязанную к нашему движку,
    # и сразу открываем одну сессию sess для теста.
    sess = sessionmaker(bind=engine)()

    # Подменяем глобальную переменную `session` в каждом модуле на нашу тестовую сессию:
    # - в database — чтобы модели/функции модуля работали с тестовой БД;
    # - в input_tab и chart_tab — потому что они делают `from database import session`
    #   (т.е. держат свою ссылку на объект, и подмена только в database не сработала бы).
    # monkeypatch.setattr временно заменяет атрибут и откатывает изменение после теста.
    for mod in (database, input_tab, chart_tab):
        monkeypatch.setattr(mod, 'session', sess)

    # Отдаём сессию тесту (тест может её использовать как фикстуру)
    yield sess
    # После завершения теста закрываем сессию (освобождаем соединение и память)
    sess.close()