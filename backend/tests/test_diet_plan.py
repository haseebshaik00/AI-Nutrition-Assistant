import json
import unittest
from unittest.mock import patch

from app.schemas.calorie import CalorieRequest
from app.schemas.diet_plan import DietPlanRequest
from app.schemas.diet_preferences import DietaryPreferences

from app.services.diet_plan import generate_diet_plan


class TestDietPlan(unittest.TestCase):

    @patch("app.services.diet_plan.run_diet_agent")
    @patch("app.services.diet_plan.extract_preferences")
    def test_generate_diet_plan(
        self,
        mock_extract,
        mock_agent
    ):

        mock_extract.return_value = DietaryPreferences(
            dietary_type="non_vegetarian",
            preferred_protein_sources=["chicken", "eggs"],
            excluded_foods=["pork"],
            allergies=[]
        )

        mock_agent.return_value = "Agent response"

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
                "I eat chicken and eggs, avoid pork "
                "and have no known food allergies."
            )
        )

        result = generate_diet_plan(request)

        mock_extract.assert_called_once_with(
            request.preferences_text
        )

        mock_agent.assert_called_once()

        agent_args, agent_kwargs = mock_agent.call_args

        agent_input = json.loads(agent_args[0])

        self.assertEqual(
            agent_input["demographics"]["age"],
            30
        )

        self.assertEqual(
            agent_input["dietary_preferences"]["dietary_type"],
            "non_vegetarian"
        )

        self.assertEqual(
            agent_kwargs["calorie_request"],
            demographics
        )

        self.assertEqual(result, "Agent response")


if __name__ == "__main__":
    unittest.main()