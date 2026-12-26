# 1. Imports
import json
import logging
from pydantic import ValidationError
from app.services.nutrition import FoodNotFoundError

from app.schemas.calorie import CalorieRequest
from app.schemas.nutrition import NutritionRequest

from app.services.calorie import calculate_calories
from app.services.nutrition import get_nutrition

logger = logging.getLogger(__name__)

# 2. Tool definitions
DIET_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "calculate_calories",
            "description": (
                "Estimate BMR and maintenance energy requirements "
                "based on the user's demographic information."
            ),
            "parameters": CalorieRequest.model_json_schema()
        }
    },
    {
        "type": "function",
        "function": {
            "name": "analyze_nutrition",
            "description": (
                "Retrieve and analyze the nutritional information "
                "of a food item for the specified weight."
            ),
            "parameters": NutritionRequest.model_json_schema()
        }
    }
]

# 3. Tool wrapper functions
def calculate_calories_tool(arguments: dict) -> dict:
    # Validate LLM-generated arguments
    data = CalorieRequest.model_validate(arguments)
    # Execute existing deterministic service
    result = calculate_calories(data)
    # Preserve every estimate from the existing calculator for target selection.
    return result.model_dump(mode="json")

def analyze_nutrition_tool(arguments: dict) -> dict:
    # Validate LLM-generated arguments
    data = NutritionRequest.model_validate(arguments)
    # Execute existing AI workflow
    result = get_nutrition(data)
    # Convert Pydantic response into a JSON-compatible dictionary
    return result.model_dump(mode="json")

# 4. Tool registry
TOOL_REGISTRY = {
    "calculate_calories": calculate_calories_tool,
    "analyze_nutrition": analyze_nutrition_tool
}

# 5. Tool dispatcher
def execute_tool_call(
    tool_name: str,
    arguments: str
) -> dict:

    # Check whether the requested tool exists
    if tool_name not in TOOL_REGISTRY:
        return {"error": f"Unknown tool: {tool_name}"}

    try:
        # Convert JSON string into Python dictionary
        parsed_args = json.loads(arguments)

        if not isinstance(parsed_args, dict):
            return {"error": "Arguments must be a JSON object"}

        # Retrieve the corresponding function
        tool_function = TOOL_REGISTRY[tool_name]

        # Execute the function
        return tool_function(parsed_args)

    except json.JSONDecodeError:
        return {"error": "Invalid JSON arguments"}

    except ValidationError as exc:
        return {
            "error": "Invalid tool arguments",
            "details": exc.errors(
                include_url=False,
                include_context=False,
                include_input=False
            )
        }

    except FoodNotFoundError:
        return {"error": "Food not found"}

    except ValueError as exc:
        if tool_name != "analyze_nutrition":
            raise
        logger.warning("Nutrition data unavailable: %s", exc)
        return {
            "error": "Nutrition data unavailable for this food; choose an alternative.",
            "details": str(exc)
        }

    except RuntimeError:
        logger.exception("Tool execution failed: %s", tool_name)
        return {"error": "Service temporarily unavailable"}

# 6. Testing block
if __name__ == "__main__":

    result = execute_tool_call(
        tool_name="calculate_calories",
        arguments=json.dumps({
            "age": 30,
            "sex": "male",
            "height_cm": 175,
            "weight_kg": 80,
            "activity_level": "moderate"
        })
    )

    print(json.dumps(result, indent=2))
