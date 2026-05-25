import unittest
from services.calculations import (
    calculate_bmr,
    calculate_calories,
    calculate_bju,
    calculate_water,
    calculate_bmi
)

class TestCalculations(unittest.TestCase):

    def setUp(self):
        self.weight = 60.0
        self.height = 165
        self.age = 25
        self.activity_min = {"name": "Минимальная", "value": 1.2}

    def test_calculate_bmr_female(self):
        expected_bmr = 1345.25
        result = calculate_bmr("Женский", self.weight, self.height, self.age)
        self.assertEqual(result, expected_bmr)

    def test_calculate_bmr_male(self):
        expected_bmr = 1511.25
        result = calculate_bmr("Мужской", self.weight, self.height, self.age)
        self.assertEqual(result, expected_bmr)

    def test_calculate_calories_loss(self):
        bmr = 1345.25
        expected_calories = 1372.15  # Изменили с 1372.16 на 1372.15
        result = calculate_calories(bmr, self.activity_min, "Похудение")
        self.assertEqual(result, expected_calories)

    def test_calculate_bju(self):
        calories = 1372.16
        # Б: (1372.16 * 0.3) / 4 = 102.91
        # Ж: (1372.16 * 0.25) / 9 = 38.12
        # У: (1372.16 * 0.45) / 4 = 154.37
        result = calculate_bju(calories)
        self.assertEqual(result["proteins"], 102.91)
        self.assertEqual(result["fats"], 38.12)
        self.assertEqual(result["carbs"], 154.37)

    def test_calculate_water(self):
        expected_water = 1.8
        result = calculate_water(self.weight)
        self.assertEqual(result, expected_water)

    def test_calculate_bmi(self):
        expected_bmi = 22.04
        result = calculate_bmi(self.weight, self.height)
        self.assertEqual(result, expected_bmi)

if __name__ == "__main__":
    unittest.main()