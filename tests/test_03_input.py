from PyQt5.QtWidgets import QMessageBox
from input_tab import InputTab
import database

# Тест на одну операцию с БД: сохранение записи о работе (WorkRecord).
def test_save_writes_record(monkeypatch):
    # подменяем QMessageBox.information на «пустышку» (диалог не нужен в тесте)
    monkeypatch.setattr(QMessageBox, 'information', lambda *a, **kw: None)

    # заполняем тестовую in-memory БД минимальными справочными данными
    s = database.session
    s.add(database.SoilType(type_name='Супесчаная'))
    s.add(database.GrapeVariety(name='Рислинг', description='', harvest_season='Лето'))
    s.add(database.CareType(type_name='Полив'))
    s.add(database.Worker(fio='Иванов И.И.', profession='Агроном'))
    s.add(database.Vineyard(name='Тестовый', location='',
                            established_date='2000-01-01', area=10.0))
    s.commit()
    # участок этого виноградника: 5 га; почва/сорт — из справочников выше
    v = s.query(database.Vineyard).first()
    s.add(database.Plot(vineyard_id=v.id, area=5.0,
                        soil_type_id=1, grape_variety_id=1))
    s.commit()

    tab = InputTab()
    # заполняем форму: дата, объём сбора (участок/вид работ/работник — по умолчанию)
    tab.date.setText('2026-03-10')
    tab.harvest.setText('100')
    tab.save()

    # в БД должна появиться РОВНО одна запись о работе
    records = database.session.query(database.WorkRecord).all()
    assert len(records) == 1
    # дата и объём сбора сохранены корректно
    assert records[0].work_date == '2026-03-10'
    assert records[0].harvested_cent == 100
