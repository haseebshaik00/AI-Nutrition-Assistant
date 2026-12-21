from app.schemas.diet_plan import MealPlanDraft
from app.services.portion_optimizer import optimize_portions


def switch_calorie_target(
    plan_data: dict,
    selected_target: str,
    approved_targets: dict[str, float]
) -> dict:

    # Retrieve an available server-approved target
    if selected_target not in approved_targets:
        raise ValueError("Selected calorie target is unavailable")

    target_calories = approved_targets[selected_target]

    # Restore the original meal plan
    base_meal_plan = MealPlanDraft.model_validate(
        plan_data["base_meal_plan"]
    )

    # Recalculate using existing verified nutrition data
    adjusted_plan = optimize_portions(
        base_meal_plan,
        plan_data["nutrition_results"],
        target_calories,
        weight_kg=plan_data["demographics"]["weight_kg"]
    )

    return {
        **plan_data,
        "selected_target": selected_target,
        "meal_plan": adjusted_plan.model_dump(mode="json")
    }
