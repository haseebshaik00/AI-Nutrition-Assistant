import json

from app.clients.llm import instructor_client, FUNCTION_CALLING_OPTIONS
from app.schemas.diet_plan import MealPlanDraft
from app.schemas.diet_preferences import DietaryPreferences
from app.prompts.diet_plan import MEAL_PLAN_SYSTEM_PROMPT


def structure_meal_plan(
    agent_result: dict,
    preferences: DietaryPreferences
) -> MealPlanDraft:

    nutrition_results = agent_result["nutrition_results"]

    available_foods = [
        {
            "food_index": index,
            "food_name": food["matched_food"],
            "weight_grams": food["weight_grams"]
        }
        for index, food in enumerate(nutrition_results)
    ]

    user_input = json.dumps({
        "available_foods": available_foods,
        "dietary_preferences": preferences.model_dump(mode="json"),
        "agent_response": agent_result["content"]
    })

    meal_plan = instructor_client.create(
        messages=[
            {
                "role": "system",
                "content": MEAL_PLAN_SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": user_input
            }
        ],
        response_model=MealPlanDraft,
        max_retries=2,
        **FUNCTION_CALLING_OPTIONS
    )

    # Ensure every food index references an existing record
    for meal in meal_plan.meals:
        for index in meal.food_indices:

            if not 0 <= index < len(nutrition_results):
                raise ValueError(
                    f"Invalid food index: {index}"
                )

    return meal_plan
