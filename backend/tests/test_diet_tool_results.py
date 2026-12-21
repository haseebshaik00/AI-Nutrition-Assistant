import unittest
from unittest.mock import patch
from types import SimpleNamespace

from app.services.diet import run_diet_agent


def create_tool_call(call_id, name, arguments):
    return SimpleNamespace(
        id=call_id,
        function=SimpleNamespace(
            name=name,
            arguments=arguments
        )
    )


class TestDietToolResults(unittest.TestCase):

    @patch("app.services.diet.execute_tool_call")
    @patch("app.services.diet.request_agent_step")
    def test_collect_successful_results(
        self,
        mock_step,
        mock_execute
    ):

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
                        "call_2",
                        "analyze_nutrition",
                        '{"food_name": "apple"}'
                    ),
                    create_tool_call(
                        "call_3",
                        "analyze_nutrition",
                        '{"food_name": "unknown_food"}'
                    )
                ]
            ),
            SimpleNamespace(
                content="Candidate meal plan",
                tool_calls=[]
            )
        ]

        mock_execute.side_effect = [
            {"maintenance_calories": 2200},
            {
                "matched_food": "Apple",
                "fdc_id": 123,
                "weight_grams": 100,
                "calories": 52,
                "protein": 0.26,
                "carbohydrates": 13.8,
                "fat": 0.17,
                "fiber": 2.4
            },
            {"error": "Food not found"}
        ]

        result = run_diet_agent(
            "Generate a meal plan",
            return_tool_results=True
        )

        self.assertEqual(
            result["calorie_result"]["maintenance_calories"],
            2200
        )

        self.assertEqual(
            len(result["nutrition_results"]),
            1
        )

        self.assertEqual(
            result["nutrition_results"][0]["matched_food"],
            "Apple"
        )


if __name__ == "__main__":
    unittest.main()
