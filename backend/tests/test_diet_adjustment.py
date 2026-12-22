import copy
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app
from app.routers.diet import get_available_targets, plans, plans_lock, save_plan
from app.schemas.calorie import CalorieRequest
from app.services.calorie import calculate_calories
from app.services.diet_adjustment import switch_calorie_target
from app.tools.diet import calculate_calories_tool


def sample_plan():
    demographics = CalorieRequest(
        age=30, sex="male", height_cm=180,
        weight_kg=100, activity_level="extra_active"
    )
    foods = [
        {
            "matched_food": f"Food {i}",
            "fdc_id": 100 + i,
            "data_source": "usda_local" if i % 2 else "usda_api",
            "weight_grams": 100,
            "calories": 480,
            "protein": 24,
            "carbohydrates": 60,
            "fat": 16,
            "fiber": 8
        }
        for i in range(8)
    ]
    return {
        "demographics": demographics.model_dump(mode="json"),
        "calorie_result": calculate_calories(demographics).model_dump(mode="json"),
        "base_meal_plan": {"meals": [
            {"meal_name": "Breakfast", "food_indices": [0, 1]},
            {"meal_name": "Lunch", "food_indices": [2, 3, 4]},
            {"meal_name": "Dinner", "food_indices": [5, 6, 7]}
        ]},
        "nutrition_results": foods,
        "dietary_preferences": {"dietary_type": "no_preference"}
    }


class TestDietAdjustment(unittest.TestCase):
    def test_calorie_tool_preserves_all_calculator_outputs(self):
        plan = sample_plan()
        self.assertEqual(
            calculate_calories_tool(plan["demographics"]),
            plan["calorie_result"]
        )

    def test_all_four_safe_targets_available_from_calculator(self):
        plan = sample_plan()
        self.assertEqual(get_available_targets(plan), {
            "maintenance": 3762,
            "mild_weight_loss": 3512,
            "gradual_weight_loss": 3262,
            "aggressive_weight_loss": 2962
        })

    def test_aggressive_target_near_screenshot_profile_is_available(self):
        plan = sample_plan()
        plan["demographics"].update({
            "weight_kg": 90.8, "activity_level": "moderate"
        })
        plan["calorie_result"] = calculate_calories(
            CalorieRequest.model_validate(plan["demographics"])
        ).model_dump(mode="json")
        self.assertEqual(plan["calorie_result"]["maintenance_calories"], 2926)
        self.assertEqual(plan["calorie_result"]["aggressive_weight_loss"], 2126)
        self.assertEqual(get_available_targets(plan)["aggressive_weight_loss"], 2126)

    def test_unsafe_or_unsupported_targets_unavailable(self):
        plan = sample_plan()
        plan["calorie_result"]["aggressive_weight_loss"] = 1100
        plan["calorie_result"]["gradual_weight_loss"] = None
        self.assertEqual(set(get_available_targets(plan)), {
            "maintenance", "mild_weight_loss"
        })

        plan = sample_plan()
        plan["calorie_result"]["aggressive_weight_loss"] -= 100
        self.assertNotIn("aggressive_weight_loss", get_available_targets(plan))

        plan = sample_plan()
        plan["demographics"]["weight_kg"] = 50  # BMI below 25
        plan["calorie_result"] = calculate_calories(
            CalorieRequest.model_validate(plan["demographics"])
        ).model_dump(mode="json")
        self.assertEqual(set(get_available_targets(plan)), {"maintenance"})

        plan = sample_plan()
        plan["demographics"].update({
            "weight_kg": 80, "height_cm": 175,
            "activity_level": "moderate"
        })
        plan["calorie_result"] = calculate_calories(
            CalorieRequest.model_validate(plan["demographics"])
        ).model_dump(mode="json")
        self.assertEqual(set(get_available_targets(plan)), {
            "maintenance", "mild_weight_loss", "gradual_weight_loss"
        })

    def test_adjust_endpoint_preserves_foods_and_does_not_call_llm(self):
        plan = sample_plan()
        plan["demographics"].update({
            "weight_kg": 90.8, "activity_level": "moderate"
        })
        plan["calorie_result"] = calculate_calories(
            CalorieRequest.model_validate(plan["demographics"])
        ).model_dump(mode="json")
        original = copy.deepcopy(plan)
        plan_id = save_plan(plan)
        try:
            with patch("app.services.diet.request_agent_step") as llm, \
                 patch("app.services.meal_plan.instructor_client.create") as structure:
                response = TestClient(app).post("/api/diet/adjust", json={
                    "plan_id": plan_id,
                    "selected_target": "aggressive_weight_loss"
                })
                llm.assert_not_called()
                structure.assert_not_called()
            self.assertEqual(response.status_code, 200, response.text)
            data = response.json()
            self.assertEqual(data["selected_target"], "aggressive_weight_loss")
            self.assertAlmostEqual(data["meal_plan"]["totals"]["calories"], 2126)
            self.assertEqual(data["meal_plan"]["target_calories"], 2126)
            self.assertEqual(
                [meal["meal_name"] for meal in data["meal_plan"]["meals"]],
                [meal["meal_name"] for meal in plan["base_meal_plan"]["meals"]]
            )
            adjusted_foods = [
                food for meal in data["meal_plan"]["meals"]
                for food in meal["foods"]
            ]
            self.assertEqual(
                [(food["food_index"], food["food_name"], food["fdc_id"], food["data_source"])
                 for food in adjusted_foods],
                [(i, food["matched_food"], food["fdc_id"], food["data_source"])
                 for i, food in enumerate(plan["nutrition_results"])]
            )
            self.assertTrue(all(50 <= food["weight_grams"] <= 150 for food in adjusted_foods))
            self.assertEqual(plan, original)
        finally:
            with plans_lock:
                plans.pop(plan_id, None)

    def test_invalid_and_infeasible_adjustments_leave_plan_untouched(self):
        plan = sample_plan()
        original = copy.deepcopy(plan)
        plan_id = save_plan(plan)
        try:
            client = TestClient(app)
            invalid = client.post("/api/diet/adjust", json={
                "plan_id": plan_id, "selected_target": "custom"
            })
            self.assertEqual(invalid.status_code, 422)

            with patch("app.services.diet_adjustment.optimize_portions", side_effect=ValueError("infeasible")):
                infeasible = client.post("/api/diet/adjust", json={
                    "plan_id": plan_id, "selected_target": "mild_weight_loss"
                })
            self.assertEqual(infeasible.status_code, 422)
            self.assertEqual(plan, original)
        finally:
            with plans_lock:
                plans.pop(plan_id, None)

    def test_nutritional_constraints_exclude_inadequate_plans(self):
        for nutrient, value in (("protein", 1), ("fiber", 0), ("fat", 0)):
            with self.subTest(nutrient=nutrient):
                plan = sample_plan()
                for food in plan["nutrition_results"]:
                    food[nutrient] = value
                self.assertEqual(get_available_targets(plan), {})

    def test_switch_service_rejects_unapproved_target(self):
        plan = sample_plan()
        original = copy.deepcopy(plan)
        with self.assertRaises(ValueError):
            switch_calorie_target(plan, "aggressive_weight_loss", {"maintenance": 3762})
        self.assertEqual(plan, original)


if __name__ == "__main__":
    unittest.main()
