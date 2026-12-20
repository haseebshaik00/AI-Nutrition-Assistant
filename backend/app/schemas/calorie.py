from pydantic import BaseModel, Field
from typing import Literal

ActivityLevel = Literal[
    "sedentary",
    "light",
    "moderate",
    "very_active",
    "extra_active"
]

class CalorieRequest(BaseModel):
    age: int = Field(ge=18, le=80)
    sex: Literal["male", "female"]
    height_cm: float = Field(ge=120, le=220)
    weight_kg: float = Field(ge=50, le=200)
    activity_level: ActivityLevel

class CalorieResponse(BaseModel):
    bmr: int
    activity_multiplier: float
    maintenance_calories: int
    mild_weight_loss: int | None = None
    gradual_weight_loss: int | None = None
    aggressive_weight_loss: int | None = None