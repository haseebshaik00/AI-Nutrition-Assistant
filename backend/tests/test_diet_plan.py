import json
import unittest

from unittest.mock import patch
from types import SimpleNamespace

from app.schemas.calorie import CalorieRequest
from app.schemas.diet_plan import (
    DietPlanRequest,
    MealPlanDraft,
    MealDraft
)
from app.schemas.diet_preferences import DietaryPreferences

from app.services.diet_plan import generate_diet_plan
from app.services.diet_adjustment import switch_calorie_target


def create_tool_call(call_id, name, arguments):

    return SimpleNamespace(
        id=call_id,
        function=SimpleNamespace(
            name=name,
            arguments=arguments
        )
    )


class TestDietPlan(unittest.TestCase):

    @patch("app.services.meal_plan.instructor_client.create")
    @patch("app.services.diet.execute_tool_call")
    @patch("app.services.diet.request_agent_step")
    @patch(
        "app.services.diet_preferences.generate_structured_output"
    )
    def test_complete_pipeline(
        self,
        mock_extract,
        mock_step,
        mock_execute,
        mock_instructor
    ):

        # 1. Mock dietary preference extraction
        mock_extract.return_value = DietaryPreferences(
            dietary_type="vegetarian",
            allergies=[],
            excluded_foods=[]
        )

        # 2. Mock agent reasoning and tool calls
        mock_step.side_effect = [
            SimpleNamespace(
                content=None,
                tool_calls=[
                    create_tool_call(
                        "call_1",
                        "calculate_calories",
                        "{}"
                    )
                ]
            ),

            SimpleNamespace(
                content=None,
                tool_calls=[
                    create_tool_call(
                        f"call_{i + 2}",
                        "analyze_nutrition",
                        json.dumps({
                            "food_name": f"Test food {i}",
                            "weight_grams": 100
                        })
                    )
                    for i in range(4)
                ]
            ),

            SimpleNamespace(
                content="Candidate meal plan",
                tool_calls=[]
            )
        ]

        # 3. Mock successful tool responses
        nutrition_results = [
            {
                "matched_food": f"Test food {i}",
                "fdc_id": i + 1,
                "data_source": "usda_local",
                "weight_grams": 100,
                "calories": 480,
                "protein": 24,
                "carbohydrates": 60,
                "fat": 16,
                "fiber": 8
            }
            for i in range(4)
        ]

        mock_execute.side_effect = [
            {
                "bmr": 1600,
                "activity_multiplier": 1.35,
                "maintenance_calories": 2160
            },
            *nutrition_results
        ]

        # 4. Mock Instructor's structured response
        mock_instructor.return_value = MealPlanDraft(
            meals=[
                MealDraft(
                    meal_name="Breakfast",
                    food_indices=[0]
                ),
                MealDraft(
                    meal_name="Lunch",
                    food_indices=[1, 2]
                ),
                MealDraft(
                    meal_name="Dinner",
                    food_indices=[3]
                )
            ]
        )

        # 5. Construct incoming request
        demographics = CalorieRequest(
            age=30,
            sex="male",
            height_cm=175,
            weight_kg=80,
            activity_level="moderate"
        )

        request = DietPlanRequest(
            demographics=demographics,
            preferences_text=(
                "Vegetarian, no known food allergies "
                "and no other food restrictions."
            )
        )

        # 6. Execute complete pipeline
        result = generate_diet_plan(request)

        # 7. Verify returned meal plan
        self.assertEqual(
            len(result["meal_plan"]["meals"]),
            3
        )

        self.assertAlmostEqual(
            result["meal_plan"]["totals"]["calories"],
            2160,
            places=2
        )

        self.assertEqual(
            len(result["nutrition_results"]),
            4
        )

        # 8. Verify original demographics were preserved
        calorie_arguments = json.loads(
            mock_execute.call_args_list[0].args[1]
        )

        self.assertEqual(
            calorie_arguments,
            demographics.model_dump(mode="json")
        )

        # 9. Recalculate the available maintenance target
        adjusted = switch_calorie_target(
            result,
            selected_target="maintenance",
            approved_targets={"maintenance": 2160}
        )

        self.assertEqual(
            adjusted["selected_target"],
            "maintenance"
        )

        self.assertAlmostEqual(
            adjusted["meal_plan"]["totals"]["calories"],
            2160,
            places=2
        )

        # 10. Verify no additional external calls
        mock_extract.assert_called_once()
        mock_instructor.assert_called_once()

        self.assertEqual(mock_step.call_count, 3)
        self.assertEqual(mock_execute.call_count, 5)


if __name__ == "__main__":
    unittest.main()
