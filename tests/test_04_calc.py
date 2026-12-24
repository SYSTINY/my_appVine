from input_tab import InputTab
import database

# Тест на один расчёт: результат «Рассчитать урожайность» появляется в метке.
def test_calc_shows_result_in_label():
    # минимальные данные в тестовой БД: виноградник с участком 5 га
    s = database.session
    s.add(database.SoilType(type_name='Супесчаная'))
    s.add(database.GrapeVariety(name='Рислинг', description='', harvest_season='Лето'))
    s.add(database.CareType(type_name='Полив'))
    s.add(database.Worker(fio='Иванов И.И.', profession='Агроном'))
    s.add(database.Vineyard(name='Тестовый', location='',
                            established_date='2000-01-01', area=10.0))
    s.commit()
    # участок этого виноградника: 5 га (100 ц / 5 га = 20 ц/га)
    v = s.query(database.Vineyard).first()
    s.add(database.Plot(vineyard_id=v.id, area=5.0,
                        soil_type_id=1, grape_variety_id=1))
    s.commit()

    tab = InputTab()
    # 100 центнеров на участок 5 га → 20.00 ц/га
    tab.harvest.setText('100')
    tab.calc()
    # результат должен отформатироваться с двумя знаками после запятой
    assert '20.00' in tab.result.text()
