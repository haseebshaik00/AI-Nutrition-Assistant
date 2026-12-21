from typing import Literal
from pydantic import BaseModel, Field

from app.schemas.calorie import CalorieRequest
from app.schemas.diet_preferences import DietaryPreferences


class DietPlanRequest(BaseModel):
    demographics: CalorieRequest
    preferences_text: str = ""


class MealDraft(BaseModel):
    meal_name: str
    food_indices: list[int] = Field(min_length=1)


class MealPlanDraft(BaseModel):
    meals: list[MealDraft] = Field(min_length=1)


class NutrientTotals(BaseModel):
    calories: float
    protein: float
    carbohydrates: float
    fat: float
    fiber: float


class OptimizedFood(NutrientTotals):
    food_index: int
    food_name: str
    fdc_id: int
    data_source: str
    weight_grams: float


class OptimizedMeal(BaseModel):
    meal_name: str
    foods: list[OptimizedFood]


class OptimizedMealPlan(BaseModel):
    target_calories: float
    meals: list[OptimizedMeal]
    totals: NutrientTotals
    macro_percentages: dict[str, float]


# API response schema
class DietPlanResponse(BaseModel):
    plan_id: str
    selected_target: str
    available_targets: dict[str, float]
    meal_plan: OptimizedMealPlan
    calorie_result: dict[str, float]
    dietary_preferences: DietaryPreferences
    status: Literal["unvalidated_draft"] = "unvalidated_draft"


# Request schema for calorie target switching
class DietAdjustmentRequest(BaseModel):
    plan_id: str
    selected_target: str