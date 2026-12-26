from fastapi import APIRouter, HTTPException

from app.schemas.nutrition import (
    NutritionRequest,
    NutritionResponse
)

from app.services.nutrition import (
    get_nutrition,
    FoodNotFoundError
)


router = APIRouter(
    prefix="/api/nutrition",
    tags=["Food Nutrition"]
)


@router.post("/analyze", response_model=NutritionResponse)
def analyze_nutrition(data: NutritionRequest):

    try:
        return get_nutrition(data)

    except FoodNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        ) from None

    except RuntimeError:
        raise HTTPException(
            status_code=502,
            detail="Nutrition service is temporarily unavailable"
        ) from None