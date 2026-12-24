from database import yield_per_hectare

# Тест на одну функцию: расчёт урожайности (собрано центнеров / площадь участка, га).
def test_yield_formula():
    # 100 ц на участке 5 га → 20 ц/га
    assert yield_per_hectare(100, 5) == 20.0
    # деление на ноль / отрицательная площадь некорректны → функция возвращает None
    assert yield_per_hectare(10, 0) is None
    assert yield_per_hectare(10, -1) is None
