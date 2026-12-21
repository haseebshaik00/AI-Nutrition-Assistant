import unittest

from app.schemas.diet_plan import MealPlanDraft, MealDraft
from app.services.portion_optimizer import optimize_portions


class TestPortionOptimizer(unittest.TestCase):

    def setUp(self):

        self.nutrition_results = [
            {
                "matched_food": "Synthetic food",
                "fdc_id": 1,
                "data_source": "usda_local",
                "weight_grams": 100,
                "calories": 480,
                "protein": 24,
                "carbohydrates": 60,
                "fat": 16,
                "fiber": 5
            }
        ]

        self.meal_plan = MealPlanDraft(
            meals=[
                MealDraft(
                    meal_name="Meal 1",
                    food_indices=[0, 0]
                ),
                MealDraft(
                    meal_name="Meal 2",
                    food_indices=[0, 0]
                )
            ]
        )

    def test_feasible_optimization(self):

        result = optimize_portions(
            self.meal_plan,
            self.nutrition_results,
            maintenance_calories=2160
        )

        self.assertAlmostEqual(
            result.totals.calories,
            2160,
            places=2
        )

        self.assertAlmostEqual(
            result.macro_percentages["carbohydrates"],
            50,
            places=2
        )

        self.assertAlmostEqual(
            result.macro_percentages["protein"],
            20,
            places=2
        )

        self.assertAlmostEqual(
            result.macro_percentages["fat"],
            30,
            places=2
        )

    def test_infeasible_optimization(self):

        with self.assertRaises(ValueError):

            optimize_portions(
                self.meal_plan,
                self.nutrition_results,
                maintenance_calories=4000
            )


if __name__ == "__main__":
    unittest.main()