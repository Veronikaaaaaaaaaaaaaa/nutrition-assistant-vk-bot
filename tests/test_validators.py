import unittest
import sys
import os

# Добавляем путь к корню проекта для импорта модулей
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from bot.constants import map_gender, map_goal

# Вспомогательные функции валидации (логика из main.py)
def validate_age(text: str):
    """Проверка возраста: целое число от 18 до 100"""
    if not text.isdigit():
        return False, None
    age = int(text)
    if 18 <= age <= 100:
        return True, age
    return False, None

def validate_height(text: str):
    """Проверка роста: целое число от 100 до 250 см"""
    if not text.isdigit():
        return False, None
    height = int(text)
    if 100 <= height <= 250:
        return True, height
    return False, None

def validate_weight(text: str):
    """Проверка веса: число от 30 до 300 кг, допускается запятая"""
    try:
        weight = float(text.replace(",", "."))
    except ValueError:
        return False, None
    if 30 <= weight <= 300:
        return True, weight
    return False, None

class TestValidators(unittest.TestCase):
    """Тесты сквозной валидации (11 тестов)"""

    # 1. Возраст: корректное значение
    def test_age_valid(self):
        ok, val = validate_age("25")
        self.assertTrue(ok)
        self.assertEqual(val, 25)

    # 2. Возраст: некорректные диапазоны
    def test_age_invalid_range(self):
        ok, _ = validate_age("17")
        self.assertFalse(ok)
        ok, _ = validate_age("101")
        self.assertFalse(ok)

    # 3. Возраст: не число
    def test_age_not_digit(self):
        ok, _ = validate_age("двадцать")
        self.assertFalse(ok)

    # 4. Рост: корректное значение
    def test_height_valid(self):
        ok, val = validate_height("175")
        self.assertTrue(ok)
        self.assertEqual(val, 175)

    # 5. Рост: некорректные значения
    def test_height_invalid(self):
        ok, _ = validate_height("99")
        self.assertFalse(ok)
        ok, _ = validate_height("260")
        self.assertFalse(ok)
        ok, _ = validate_height("abc")
        self.assertFalse(ok)

    # 6. Вес: корректное целое
    def test_weight_valid_integer(self):
        ok, val = validate_weight("75")
        self.assertTrue(ok)
        self.assertEqual(val, 75.0)

    # 7. Вес: корректное дробное с точкой
    def test_weight_valid_float_dot(self):
        ok, val = validate_weight("70.5")
        self.assertTrue(ok)
        self.assertEqual(val, 70.5)

    # 8. Вес: корректное дробное с запятой
    def test_weight_valid_comma(self):
        ok, val = validate_weight("68,3")
        self.assertTrue(ok)
        self.assertEqual(val, 68.3)

    # 9. Вес: вне диапазона
    def test_weight_out_of_range(self):
        ok, _ = validate_weight("29")
        self.assertFalse(ok)
        ok, _ = validate_weight("301")
        self.assertFalse(ok)

    # 10. Пол: маппинг текста в код
    def test_gender_mapping(self):
        self.assertEqual(map_gender("муж"), 1)
        self.assertEqual(map_gender("Мужской"), 1)
        self.assertEqual(map_gender("м"), 1)
        self.assertEqual(map_gender("жен"), 2)
        self.assertEqual(map_gender("Женский"), 2)
        self.assertEqual(map_gender("ж"), 2)
        self.assertIsNone(map_gender("неизвестно"))

    # 11. Цель: маппинг текста в код
    def test_goal_mapping(self):
        self.assertEqual(map_goal("похудение"), 1)
        self.assertEqual(map_goal("Поддержание"), 2)
        self.assertEqual(map_goal("поддержание веса"), 2)
        self.assertEqual(map_goal("набор массы"), 3)
        self.assertIsNone(map_goal("что-то ещё"))

if __name__ == "__main__":
    unittest.main()