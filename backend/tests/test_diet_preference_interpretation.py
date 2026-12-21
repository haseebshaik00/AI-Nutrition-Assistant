import unittest
from pydantic import ValidationError
from app.schemas.diet_preferences import DietaryPreferences


class TestDietaryPreferences(unittest.TestCase):

    def test_valid_preferences(self):
        preferences = DietaryPreferences(
            dietary_type="non_vegetarian",
            preferred_protein_sources=["chicken", "eggs"],
            excluded_foods=["pork", "beef"],
            allergies=[],
            preferred_cuisines=["Indian"]
        )

        self.assertEqual(
            preferences.dietary_type,
            "non_vegetarian"
        )

        self.assertEqual(preferences.allergies, [])

    def test_missing_preferences(self):
        preferences = DietaryPreferences()

        self.assertIsNone(preferences.dietary_type)
        self.assertIsNone(preferences.allergies)
        self.assertIsNone(preferences.excluded_foods)
        self.assertIsNone(preferences.meal_pattern)

    def test_invalid_dietary_type(self):
        with self.assertRaises(ValidationError):
            DietaryPreferences(
                dietary_type="invalid"
            )

    def test_empty_food_name(self):
        with self.assertRaises(ValidationError):
            DietaryPreferences(
                excluded_foods=["  "]
            )


if __name__ == "__main__":
    unittest.main()