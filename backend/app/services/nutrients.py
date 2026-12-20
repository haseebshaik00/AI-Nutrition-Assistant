from math import isfinite

from app.schemas.nutrition import (
    NutrientAmount,
    NutritionValues
)

# Primary nutrient IDs and expected measurement units.
PRIMARY_NUTRIENTS = {
    "calories": ([1008, 2048, 2047], "kcal"),
    "protein": ([1003], "g"),
    "carbohydrates": ([1005], "g"),
    "fat": ([1004], "g"),
    "fiber": ([1079], "g")
}

# Micronutrient IDs: name, expected unit, FDA Daily Value.
MICRONUTRIENTS = {
    1087: ("Calcium", "mg", 1300),
    1089: ("Iron", "mg", 18),
    1090: ("Magnesium", "mg", 420),
    1092: ("Potassium", "mg", 4700),
    1095: ("Zinc", "mg", 11),
    1162: ("Vitamin C", "mg", 90),
    1106: ("Vitamin A (RAE)", "mcg", 900),
    1114: ("Vitamin D", "mcg", 20),
    1178: ("Vitamin B12", "mcg", 2.4)
}

# Normalize measurement units returned by USDA.
def normalize_unit(unit: str) -> str:

    unit = unit.strip().lower()

    if unit in ("ug", "µg", "μg"):
        return "mcg"

    return unit


# Convert nutrient records into a searchable dictionary.
def build_nutrient_map(details: dict) -> dict:

    nutrient_map = {}

    for item in details.get("foodNutrients", []):

        nutrient = item.get("nutrient", {})

        nutrient_id = nutrient.get("id")
        unit = normalize_unit(nutrient.get("unitName", ""))
        amount = item.get("amount")

        # Skip missing or invalid nutrient values.
        if (
            nutrient_id is None
            or not isinstance(amount, (int, float))
            or not isfinite(amount)
            or amount < 0
        ):
            continue

        nutrient_map.setdefault(
            (nutrient_id, unit),
            amount
        )

    return nutrient_map

def get_scaled_amount(
    nutrient_map: dict,
    nutrient_ids: list[int],
    unit: str,
    weight_grams: float
) -> float | None:

    for nutrient_id in nutrient_ids:

        amount = nutrient_map.get((nutrient_id, unit))

        if amount is not None:
            return amount * weight_grams / 100

    return None

def get_top_nutrients(
    nutrient_map: dict,
    weight_grams: float
) -> list[NutrientAmount]:

    nutrients = []

    for nutrient_id, config in MICRONUTRIENTS.items():

        name, unit, daily_value = config

        amount = get_scaled_amount(
            nutrient_map,
            [nutrient_id],
            unit,
            weight_grams
        )

        if amount is None or amount <= 0:
            continue

        percent_dv = (amount / daily_value) * 100

        nutrients.append(
            NutrientAmount(
                name=name,
                amount=round(amount, 3),
                unit=unit,
                percent_daily_value=round(percent_dv, 2)
            )
        )

    # Sort by percentage of Daily Value in descending order.
    nutrients.sort(
        key=lambda n: n.percent_daily_value or 0,
        reverse=True
    )

    return nutrients[:3]

# Main deterministic nutrient calculation function.
def calculate_nutrients(
    details: dict,
    weight_grams: float = 100
) -> NutritionValues:

    if not isfinite(weight_grams) or weight_grams <= 0:
        raise ValueError("Weight must be positive and finite")

    # Reject branded records without a confirmed gram-based serving unit.
    if details.get("dataType", "").lower() == "branded":

        serving_unit = normalize_unit(
            details.get("servingSizeUnit") or ""
        )

        if serving_unit not in ("g", "grm", "gram", "grams"):
            raise ValueError(
                "Food record does not have a confirmed gram-based unit"
            )

    nutrient_map = build_nutrient_map(details)

    values = {}

    for name, config in PRIMARY_NUTRIENTS.items():

        nutrient_ids, unit = config

        amount = get_scaled_amount(
            nutrient_map,
            nutrient_ids,
            unit,
            weight_grams
        )

        values[name] = (
            round(amount, 2) if amount is not None else None
        )

    return NutritionValues(
        **values,
        top_nutrients=get_top_nutrients(
            nutrient_map,
            weight_grams
        )
    )