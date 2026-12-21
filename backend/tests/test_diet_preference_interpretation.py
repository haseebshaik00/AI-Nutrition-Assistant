import unittest
from types import SimpleNamespace
from unittest.mock import patch

from pydantic import ValidationError
from app.schemas.diet_preferences import DietaryPreferences
from app.services.diet_preferences import extract_preferences


class TestDietaryPreferences(unittest.TestCase):

    @patch("app.clients.llm.client.chat.completions.create")
    def test_extraction_uses_groq_strict_schema(self, mock_create):
        mock_create.return_value = SimpleNamespace(choices=[
            SimpleNamespace(message=SimpleNamespace(content=(
                DietaryPreferences(
                    dietary_type="vegetarian",
                    preferred_cuisines=["Indian"],
                    meal_pattern="3_meals_1_snack"
                ).model_dump_json()
            )))
        ])

        result = extract_preferences(
            "Prefer vegetarian meals and Indian cuisine, "
            "with three meals and one snack."
        )

        schema = mock_create.call_args.kwargs[
            "response_format"
        ]["json_schema"]["schema"]
        self.assertFalse(schema["additionalProperties"])
        self.assertCountEqual(schema["required"], schema["properties"])
        self.assertEqual(result.meal_pattern, "3_meals_1_snack")
        self.assertIsNone(result.allergies)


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
