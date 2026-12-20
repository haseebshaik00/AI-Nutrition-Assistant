import json
from app.clients.llm import generate_structured_output
from app.clients.usda import search_foods, get_food_details
from app.services.nutrients import calculate_nutrients
from app.schemas.nutrition import (
    FoodQuery,
    FoodSelection,
    NutritionRequest,
    NutritionResponse,
    NutritionValues,
    FoodAnalysis
)
from app.prompts.nutrition import (
    FOOD_QUERY_SYSTEM_PROMPT,
    FOOD_SELECTION_SYSTEM_PROMPT,
    FOOD_ANALYSIS_SYSTEM_PROMPT
)

# Use the LLM to normalize the user's food name.
def normalize_food_query(food_name: str) -> FoodQuery:
    return generate_structured_output(
        system_prompt=FOOD_QUERY_SYSTEM_PROMPT,
        user_prompt=json.dumps({
            "food_name": food_name
        }),
        response_model=FoodQuery
    )

# Select the best food match from USDA search results.
def select_food(
    food_name: str,
    foods: list[dict],
    allow_fallback: bool = False) -> int | None:

    if not foods:
        return None

    # Extract only relevant information for the LLM.
    candidates = [
    {
        "fdc_id": food["fdcId"],
        "description": food["description"],
        "data_type": food.get("dataType"),
        "brand_owner": food.get("brandOwner"),
        "brand_name": food.get("brandName"),
        "score": food.get("score")
    }
        for food in foods
    ]

    # Ask the LLM to select an existing food record.
    result = generate_structured_output(
        system_prompt=FOOD_SELECTION_SYSTEM_PROMPT,
        user_prompt=json.dumps({
            "requested_food": food_name,
            "allow_preparation_fallback": allow_fallback,
            "candidates": candidates
        }),
        response_model=FoodSelection
    )

    # Validate that the selected ID exists in the original candidates.
    valid_ids = {food["fdcId"] for food in foods}

    if result.fdc_id is not None and result.fdc_id not in valid_ids:
        raise RuntimeError("LLM selected an invalid FDC ID")
    
    print("Selected FDC ID:", result.fdc_id)
    print("Selection reason:", result.reason)

    return result.fdc_id

# Custom exception for food records that cannot be matched.
class FoodNotFoundError(LookupError):
    pass

# Execute the food retrieval workflow.
def find_food(food_name: str) -> tuple[dict, bool]:

    # Step 1: Generate primary and fallback search queries.
    queries = normalize_food_query(food_name)

    # Step 2: Search using the primary query.
    foods = search_foods(queries.search_query)

    # Step 3: Select the best matching food.
    fdc_id = select_food(food_name, foods)

    fallback_used = False

    # Step 4: Try the fallback query if no suitable match exists.
    if fdc_id is None:

        primary = queries.search_query.strip().casefold()
        fallback = queries.fallback_query.strip().casefold()

        # Avoid repeating an identical search.
        if fallback and fallback != primary:

            foods = search_foods(queries.fallback_query)

            fdc_id = select_food(
                food_name,
                foods,
                allow_fallback=True
            )

            fallback_used = fdc_id is not None

    # Step 5: Handle unsuccessful searches.
    if fdc_id is None:
        raise FoodNotFoundError(
            f"No suitable food record found for {food_name}"
        )

    # Step 6: Retrieve detailed nutrition data.
    details = get_food_details(fdc_id)

    return details, fallback_used

# Generate nutritional benefits and dietary suitability explanation.
def analyze_food(
    food_name: str,
    weight_grams: float,
    nutrients: NutritionValues
) -> FoodAnalysis:

    # Prepare grounded nutritional data for the LLM.
    context = {
        "food_name": food_name,
        "weight_grams": weight_grams,
        "nutrition": nutrients.model_dump()
    }

    # Generate structured nutritional analysis.
    return generate_structured_output(
        system_prompt=FOOD_ANALYSIS_SYSTEM_PROMPT,
        user_prompt=json.dumps(context),
        response_model=FoodAnalysis
    )

# Main orchestration function for the nutrition AI workflow.
def get_nutrition(data: NutritionRequest) -> NutritionResponse:

    # Step 1: Find the most appropriate USDA food record.
    details, fallback_used = find_food(data.food_name)

    # Step 2: Calculate nutrition for the requested food weight.
    nutrients = calculate_nutrients(
        details,
        data.weight_grams
    )

    # Step 3: Generate grounded nutritional explanations.
    analysis = analyze_food(
        food_name=details["description"],
        weight_grams=data.weight_grams,
        nutrients=nutrients
    )

    # Step 4: Combine deterministic results and AI-generated analysis.
    return NutritionResponse(
        requested_food=data.food_name,
        matched_food=details["description"],
        fdc_id=details["fdcId"],
        weight_grams=data.weight_grams,
        fallback_used=fallback_used,
        **nutrients.model_dump(),
        analysis=analysis
    )


# if __name__ == "__main__":
#     try:
#         details, fallback_used = find_food("Chicken Fingers")
#         print("Matched food:", details.get("description"))
#         print("FDC ID:", details.get("fdcId"))
#         print("Fallback used:", fallback_used)
#         print("Nutrient count:", len(details.get("foodNutrients", [])))
#         print(json.dumps(details, indent=2))

#     except (RuntimeError, FoodNotFoundError) as exc:
#         print(f"Error: {exc}")

# if __name__ == "__main__":

#     details, fallback_used = find_food("Chicken Fingers")

#     nutrients = calculate_nutrients(
#         details,
#         weight_grams=150
#     )

#     print("Matched food:", details.get("description"))
#     print("Fallback used:", fallback_used)

#     print(nutrients.model_dump_json(indent=2))

if __name__ == "__main__":

    request = NutritionRequest(
        food_name="Chicken Fingers",
        weight_grams=150
    )

    result = get_nutrition(request)

    print(result.model_dump_json(indent=2))