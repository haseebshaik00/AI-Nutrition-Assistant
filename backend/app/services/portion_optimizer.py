import numpy as np
from scipy.optimize import linprog

from app.schemas.diet_plan import (
    MealPlanDraft,
    OptimizedFood,
    OptimizedMeal,
    OptimizedMealPlan,
    NutrientTotals
)


NUTRIENTS = [
    "calories",
    "protein",
    "carbohydrates",
    "fat",
    "fiber"
]

def optimize_portions(
    meal_plan: MealPlanDraft,
    nutrition_results: list[dict],
    maintenance_calories: float
) -> OptimizedMealPlan:

    # Flatten meals into individual food occurrences
    positions = [
        (meal_index, food_index)
        for meal_index, meal in enumerate(meal_plan.meals)
        for food_index in meal.food_indices
    ]

    if not positions:
        raise ValueError("Meal plan contains no foods")

    foods = []

    for _, food_index in positions:

        if not 0 <= food_index < len(nutrition_results):
            raise ValueError("Invalid food index")

        foods.append(nutrition_results[food_index])

    # Original nutritional values for each serving
    base = np.array([
        [food[nutrient] for nutrient in NUTRIENTS]
        for food in foods
    ], dtype=float)

    weights = np.array([
        food["weight_grams"] for food in foods
    ], dtype=float)

    for i, food in enumerate(foods):
        for j, nutrient in enumerate(NUTRIENTS):
            value = base[i, j]

            if not np.isfinite(value) or value < 0:
                print(
                    f"Invalid nutrient: {food['matched_food']}, "
                    f"{nutrient} = {value}"
                )

        if not np.isfinite(weights[i]) or weights[i] <= 0:
            print(
                f"Invalid weight: {food['matched_food']}, "
                f"weight = {weights[i]}"
            )

    print("Maintenance calories:", maintenance_calories)

    # Validate numerical inputs
    if (
        not np.all(np.isfinite(base))
        or np.any(base < 0)
        or not np.all(np.isfinite(weights))
        or np.any(weights <= 0)
        or not np.isfinite(maintenance_calories)
        or maintenance_calories <= 0
    ):
        raise ValueError("Invalid nutritional inputs")

    n = len(foods)

    energy = base[:, 0]
    protein = base[:, 1]
    carbohydrates = base[:, 2]
    fat = base[:, 3]

    # Minimize the largest relative portion adjustment
    objective = np.r_[np.zeros(n), 1]

    A_ub = []
    b_ub = []

    # Keep scaling factors close to their original value of 1
    for unit in np.eye(n):

        A_ub.append(np.r_[unit, -1])
        b_ub.append(1)

        A_ub.append(np.r_[-unit, -1])
        b_ub.append(-1)

    # AMDR constraints using estimated macro energy
    macro_constraints = [
        (4 * carbohydrates, 0.45, 0.65),
        (4 * protein, 0.10, 0.35),
        (9 * fat, 0.20, 0.35)
    ]

    for macro_energy, minimum, maximum in macro_constraints:

        A_ub.append(
            np.r_[minimum * energy - macro_energy, 0]
        )
        b_ub.append(0)

        A_ub.append(
            np.r_[macro_energy - maximum * energy, 0]
        )
        b_ub.append(0)

    # Match estimated maintenance calories
    A_eq = [np.r_[energy, 0]]
    b_eq = [maintenance_calories]

    # Limit changes relative to original portions
    bounds = [
        (0.5, 1.5)
    ] * n + [(0, None)]

    result = linprog(
        c=objective,
        A_ub=np.array(A_ub),
        b_ub=np.array(b_ub),
        A_eq=A_eq,
        b_eq=b_eq,
        bounds=bounds,
        method="highs"
    )

    print("Target calories:", maintenance_calories)
    print("Original calories:", energy.sum())
    print("Minimum achievable calories:", energy.sum() * 0.5)
    print("Maximum achievable calories:", energy.sum() * 1.5)
    print("Optimization success:", result.success)
    print("Optimization status:", result.status)
    print("Optimization message:", result.message)

    if not result.success:
        raise ValueError(
            "No feasible meal plan for the given constraints"
        )

    factors = result.x[:n]

    # Scale nutritional values
    adjusted = base * factors[:, None]

    # Reconstruct the original meal structure
    optimized_meals = [
        OptimizedMeal(
            meal_name=meal.meal_name,
            foods=[]
        )
        for meal in meal_plan.meals
    ]

    for i, (meal_index, food_index) in enumerate(positions):

        food = foods[i]

        optimized_food = OptimizedFood(
            food_index=food_index,
            food_name=food["matched_food"],
            fdc_id=food["fdc_id"],
            data_source=food["data_source"],
            weight_grams=float(weights[i] * factors[i]),
            **dict(zip(NUTRIENTS, adjusted[i].tolist()))
        )

        optimized_meals[meal_index].foods.append(
            optimized_food
        )

    # Calculate daily nutritional totals
    totals = NutrientTotals(
        **dict(
            zip(NUTRIENTS, adjusted.sum(axis=0).tolist())
        )
    )

    macro_percentages = {
        "carbohydrates": (
            4 * totals.carbohydrates / totals.calories * 100
        ),
        "protein": (
            4 * totals.protein / totals.calories * 100
        ),
        "fat": (
            9 * totals.fat / totals.calories * 100
        )
    }

    return OptimizedMealPlan(
        target_calories=maintenance_calories,
        meals=optimized_meals,
        totals=totals,
        macro_percentages=macro_percentages
    )