import unittest
from unittest.mock import patch

from app.schemas.diet_plan import MealPlanDraft, MealDraft
from app.schemas.diet_preferences import DietaryPreferences
from app.services.meal_plan import structure_meal_plan


class TestMealPlan(unittest.TestCase):

    @patch("app.services.meal_plan.instructor_client.create")
    def test_structure_meal_plan(self, mock_instructor):

        mock_instructor.return_value = MealPlanDraft(
            meals=[
                MealDraft(
                    meal_name="Breakfast",
                    food_indices=[0, 1]
                )
            ]
        )

        agent_result = {
            "content": "Breakfast with oats and apple",
            "nutrition_results": [
                {
                    "matched_food": "Oats",
                    "weight_grams": 50
                },
                {
                    "matched_food": "Apple",
                    "weight_grams": 100
                }
            ]
        }

        result = structure_meal_plan(
            agent_result,
            DietaryPreferences()
        )

        self.assertEqual(
            result.meals[0].meal_name,
            "Breakfast"
        )

        self.assertEqual(
            result.meals[0].food_indices,
            [0, 1]
        )

        mock_instructor.assert_called_once()
        self.assertEqual(
            mock_instructor.call_args.kwargs["reasoning_effort"],
            "none"
        )


if __name__ == "__main__":
    unittest.main()
