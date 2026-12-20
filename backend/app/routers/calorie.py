from fastapi import APIRouter
from app.schemas.calorie import CalorieRequest, CalorieResponse
from app.services.calorie import calculate_calories

router = APIRouter(
    prefix="/api/calories",
    tags=["Calorie Calculator"]
)

@router.post("/calculate", response_model=CalorieResponse)
def calculate(data: CalorieRequest):
    return calculate_calories(data)