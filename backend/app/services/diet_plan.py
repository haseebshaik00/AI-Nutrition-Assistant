import json

from app.schemas.diet_plan import DietPlanRequest
from app.services.diet_preferences import extract_preferences
from app.services.diet import run_diet_agent
from app.services.meal_plan import structure_meal_plan
from app.services.portion_optimizer import optimize_portions


class DietPlanInputError(ValueError):
    pass


def generate_diet_plan(data: DietPlanRequest):

    # Step 1: Extract dietary preferences
    preferences = extract_preferences(
        data.preferences_text
    )

    if preferences.allergies:
        raise DietPlanInputError(
            "Allergy-specific meal plans are not currently "
            "supported by our nutrition dataset."
        )

    preferences = preferences.model_copy(
        update={"allergies": []}
    )

    # Step 2: Construct agent input
    agent_input = json.dumps({
        "demographics": data.demographics.model_dump(
            mode="json"
        ),
        "dietary_preferences": preferences.model_dump(
            mode="json"
        )
    })

    # Step 3: Execute the AI agent
    agent_result = run_diet_agent(
        agent_input,
        calorie_request=data.demographics,
        return_tool_results=True
    )

    # Step 4: Structure the meal plan
    meal_plan = structure_meal_plan(
        agent_result,
        preferences
    )

    # Step 5: Optimize food portions
    optimized_plan = optimize_portions(
        meal_plan=meal_plan,
        nutrition_results=agent_result["nutrition_results"],
        maintenance_calories=agent_result[
            "calorie_result"
        ]["maintenance_calories"],
        weight_kg=data.demographics.weight_kg
    )

    return {
        "meal_plan": optimized_plan.model_dump(mode="json"),
        "base_meal_plan": meal_plan.model_dump(mode="json"),
        "calorie_result": agent_result["calorie_result"],
        "demographics": data.demographics.model_dump(mode="json"),
        "nutrition_results": agent_result["nutrition_results"],
        "dietary_preferences": preferences.model_dump(
            mode="json"
        )
    }
