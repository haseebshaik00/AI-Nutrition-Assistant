from pydantic import BaseModel, Field
from app.schemas.calorie import CalorieRequest

class DietPlanRequest(BaseModel):
    demographics: CalorieRequest
    preferences_text: str = ""

class MealDraft(BaseModel):
    meal_name: str
    food_indices: list[int] = Field(min_length=1)


class MealPlanDraft(BaseModel):
    meals: list[MealDraft] = Field(min_length=1)