from PyQt5.QtWidgets import QMessageBox, QPushButton
from input_tab import InputTab

# Тест на одно событие: клик по кнопке «Рассчитать» при пустых полях
# должен показать предупреждение QMessageBox.warning ровно один раз.
def test_click_calc_shows_warning(monkeypatch):
    warnings = []
    # подменяем QMessageBox.warning на «пустышку», которая собирает вызовы
    monkeypatch.setattr(QMessageBox, 'warning',
                        lambda *a, **kw: warnings.append(a))

    tab = InputTab()                 # все поля пустые
    # ищем кнопку с «Рассчитать» и нажимаем её (событие clicked → calc)
    for btn in tab.findChildren(QPushButton):
        if 'Рассчитать' in btn.text():
            btn.click()
            break

    # предупреждение должно было показаться РОВНО один раз
    assert len(warnings) == 1
