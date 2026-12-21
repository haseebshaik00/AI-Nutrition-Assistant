import unittest
from unittest.mock import patch

from app.services import nutrition
from app.utils.circuit_breaker import CircuitOpenError


class TestNutritionFallback(unittest.TestCase):

    @patch("app.services.nutrition.normalize_food_query")
    @patch("app.services.nutrition.find_food_with_provider")
    def test_open_usda_circuit_uses_local_data(self, mock_find, mock_query):
        mock_find.side_effect = [
            CircuitOpenError("Circuit is open"),
            ({"fdcId": 123, "foodNutrients": [{}]}, False)
        ]

        details, fallback_used, source = nutrition.find_food("apple")

        self.assertEqual(details["fdcId"], 123)
        self.assertFalse(fallback_used)
        self.assertEqual(source, "usda_local")
        self.assertIs(mock_find.call_args_list[1].args[2], nutrition.usda_local)


if __name__ == "__main__":
    unittest.main()
