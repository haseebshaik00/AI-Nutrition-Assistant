from typing import Literal
from pydantic import BaseModel, Field
from app.schemas.calorie import CalorieRequest

DietGoal = Literal[
    "balanced_eating",
    "weight_management",
    "muscle_support"
]

class DietPlanRequest(BaseModel):
    profile: CalorieRequest

    goal: DietGoal

    preferred_foods: list[str] = Field(
        default_factory=list
    )

    dietary_restrictions: list[str] = Field(
        default_factory=list
    )

    allergies: list[str] = Field(
        default_factory=list
    )

    meals_per_day: int = Field(
        default=3, ge=3, le=6
    )