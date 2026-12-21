from pydantic import BaseModel
from app.schemas.calorie import CalorieRequest


class DietPlanRequest(BaseModel):
    demographics: CalorieRequest
    preferences_text: str = ""