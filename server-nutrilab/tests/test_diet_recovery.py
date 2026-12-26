import json
import unittest
from unittest.mock import patch, call
from types import SimpleNamespace
from app.services.diet import request_agent_step, run_diet_agent


def create_tool_call(call_id, arguments):
    return SimpleNamespace(
        id=call_id,
        function=SimpleNamespace(
            name="analyze_nutrition",
            arguments=arguments
        )
    )


class TestDietRecovery(unittest.TestCase):

    @patch("app.services.diet.client.chat.completions.create")
    def test_agent_step_uses_luna_function_calling_settings(self, mock_create):
        message = SimpleNamespace(tool_calls=None, content="Done")
        mock_create.return_value = SimpleNamespace(
            choices=[SimpleNamespace(message=message)]
        )

        self.assertIs(request_agent_step([]), message)
        self.assertEqual(mock_create.call_args.kwargs["model"], "gpt-6-luna")
        self.assertEqual(mock_create.call_args.kwargs["tool_choice"], "auto")
        self.assertEqual(
            mock_create.call_args.kwargs["reasoning_effort"], "none"
        )

    @patch("app.services.diet.execute_tool_call")
    @patch("app.services.diet.request_agent_step")
    def test_error_recovery(self, mock_llm, mock_tool):

        apple = create_tool_call(
            "call_1", '{"food_name":"apple","grams":100}'
        )

        retry = create_tool_call(
            "call_2", '{"grams":100,"food_name":"apple"}'
        )

        banana = create_tool_call(
            "call_3", '{"food_name":"banana","grams":100}'
        )

        mock_llm.side_effect = [
            SimpleNamespace(tool_calls=[apple], content=None),
            SimpleNamespace(tool_calls=[retry, banana], content=None),
            SimpleNamespace(tool_calls=None, content="Partial result")
        ]

        mock_tool.side_effect = [
            {"error": "Simulated USDA failure"},
            {
                "food_name": "banana",
                "source": "usda_local",
                "weight_grams": 100,
                "calories": 89,
                "protein": 1.1,
                "carbohydrates": 22.8,
                "fat": 0.3,
                "fiber": 2.6
            }
        ]

        result = run_diet_agent("Analyze apple and banana")

        # Verify final response
        self.assertEqual(result, "Partial result")

        # Verify exact tool executions
        self.assertEqual(mock_tool.call_args_list, [
            call("analyze_nutrition", apple.function.arguments),
            call("analyze_nutrition", banana.function.arguments)
        ])

        # Verify LLM call count
        self.assertEqual(mock_llm.call_count, 3)

        # Retrieve tool messages
        messages = mock_llm.call_args.args[0]

        tool_messages = [
            message for message in messages
            if isinstance(message, dict)
            and message.get("role") == "tool"
        ]

        # Verify all three tool requests received responses
        self.assertEqual(len(tool_messages), 3)

        # Verify original failure
        self.assertIn("error", json.loads(tool_messages[0]["content"]))

        # Verify duplicate failure was blocked
        self.assertIn("error", json.loads(tool_messages[1]["content"]))

        # Verify successful recovery
        self.assertEqual(
            json.loads(tool_messages[2]["content"])["source"],
            "usda_local"
        )


if __name__ == "__main__":
    unittest.main()
