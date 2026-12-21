import json
import math
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from app.clients import usda_local
from app.services.diet import nutrition_result_error, run_diet_agent
from app.services.nutrients import calculate_nutrients
from app.tools.diet import execute_tool_call


VALID_FOOD = {
    "matched_food": "Complete food",
    "weight_grams": 100,
    "calories": 480,
    "protein": 24,
    "carbohydrates": 60,
    "fat": 16,
    "fiber": 0,
}


def tool_call(call_id, name, arguments):
    return SimpleNamespace(
        id=call_id,
        function=SimpleNamespace(name=name, arguments=arguments)
    )


class TestDietNutritionValidation(unittest.TestCase):

    def test_bundled_usda_record_has_missing_fiber(self):
        details = usda_local.get_food_details(323604)
        values = calculate_nutrients(details, 100)

        self.assertEqual(details["description"], "Egg, whole, raw, frozen, pasteurized")
        self.assertIsNone(values.fiber)
        self.assertIsNotNone(values.calories)
        self.assertEqual(
            nutrition_result_error({**values.model_dump(), "weight_grams": 100})["details"],
            [{"field": "fiber", "reason": "missing"}]
        )

    def test_invalid_fields_and_weights_are_reported(self):
        cases = [
            ("calories", None, "missing"),
            ("protein", float("nan"), "not finite"),
            ("carbohydrates", float("inf"), "not finite"),
            ("fat", -1, "negative"),
            ("fiber", "unknown", "not numeric"),
            ("weight_grams", 0, "must be positive"),
            ("weight_grams", -1, "must be positive"),
            ("weight_grams", -math.inf, "not finite"),
        ]
        for field, value, reason in cases:
            with self.subTest(field=field, value=value):
                record = {**VALID_FOOD, field: value}
                self.assertIn(
                    {"field": field, "reason": reason},
                    nutrition_result_error(record)["details"]
                )

        for field in ("calories", "protein", "carbohydrates", "fat", "fiber", "weight_grams"):
            with self.subTest(missing=field):
                record = {**VALID_FOOD}
                del record[field]
                self.assertIn(
                    {"field": field, "reason": "missing"},
                    nutrition_result_error(record)["details"]
                )

        self.assertIsNone(nutrition_result_error(VALID_FOOD))
        self.assertIsNone(nutrition_result_error({**VALID_FOOD, "calories": 0}))

    @patch("app.services.diet.execute_tool_call")
    @patch("app.services.diet.request_agent_step")
    def test_agent_rejects_incomplete_food_and_selects_alternative(self, mock_step, mock_execute):
        missing = tool_call("missing", "analyze_nutrition", '{"food_name":"egg white"}')
        retry = tool_call("retry", "analyze_nutrition", '{"food_name":"egg white"}')
        alternative = tool_call("alternative", "analyze_nutrition", '{"food_name":"other"}')
        mock_step.side_effect = [
            SimpleNamespace(content=None, tool_calls=[tool_call("calorie", "calculate_calories", "{}")]),
            SimpleNamespace(content=None, tool_calls=[missing]),
            SimpleNamespace(content=None, tool_calls=[retry, alternative]),
            SimpleNamespace(content="Plan with other food", tool_calls=[]),
        ]
        mock_execute.side_effect = [
            {"maintenance_calories": 2200},
            {**VALID_FOOD, "fiber": None},
            VALID_FOOD,
        ]

        result = run_diet_agent("Make a plan", return_tool_results=True)

        self.assertEqual(result["nutrition_results"], [VALID_FOOD])
        self.assertEqual(mock_execute.call_count, 3)
        tool_messages = [m for m in mock_step.call_args.args[0] if isinstance(m, dict) and m.get("role") == "tool"]
        self.assertEqual(
            json.loads(tool_messages[1]["content"])["details"],
            [{"field": "fiber", "reason": "missing"}]
        )
        self.assertIn("error", json.loads(tool_messages[2]["content"]))
        self.assertEqual(json.loads(tool_messages[3]["content"]), VALID_FOOD)

    @patch("app.services.nutrition.find_food")
    def test_invalid_serving_becomes_tool_error(self, mock_find_food):
        mock_find_food.return_value = (
            usda_local.get_food_details(323604), False, "usda_local"
        )
        result = execute_tool_call(
            "analyze_nutrition", '{"food_name":"apple","weight_grams":1e309}'
        )
        self.assertIn("error", result)
        self.assertIn("Weight must be positive and finite", result["details"])


if __name__ == "__main__":
    unittest.main()
