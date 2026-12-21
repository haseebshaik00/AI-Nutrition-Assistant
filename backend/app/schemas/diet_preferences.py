from typing import Annotated, Literal
from pydantic import BaseModel, Field, StringConstraints


DietaryType = Literal[
    "vegetarian",
    "non_vegetarian",
    "vegan",
    "pescatarian",
    "no_preference"
]

MealPattern = Literal[
    "3_meals",
    "4_meals",
    "3_meals_1_snack",
    "3_meals_2_snacks"
]

NonEmptyString = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1)
]


class DietaryPreferences(BaseModel):
    dietary_type: DietaryType | None = None

    preferred_protein_sources: list[NonEmptyString] = Field(
        default_factory=list
    )

    excluded_foods: list[NonEmptyString] | None = None

    allergies: list[NonEmptyString] | None = None

    preferred_cuisines: list[NonEmptyString] = Field(
        default_factory=list
    )

    meal_pattern: MealPattern | None = None

    additional_preferences: str = Field(
        default="",
        max_length=1000
    )