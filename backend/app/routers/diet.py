import logging
import math
from secrets import token_urlsafe
from threading import Lock
from time import monotonic

from fastapi import APIRouter, HTTPException
from openai import RateLimitError
from pydantic import ValidationError

from app.schemas.calorie import CalorieRequest
from app.schemas.diet_plan import (
    DietPlanRequest,
    DietPlanResponse,
    DietAdjustmentRequest,
    MealPlanDraft
)

from app.services.diet_plan import (
    generate_diet_plan,
    DietPlanInputError
)

from app.services.diet_adjustment import switch_calorie_target
from app.services.portion_optimizer import optimize_portions


router = APIRouter(
    prefix="/api/diet",
    tags=["Personalized Diet Chart"]
)

logger = logging.getLogger(__name__)

# Temporary in-memory storage
PLAN_TTL_SECONDS = 1800
MAX_PLANS = 100

plans: dict[str, tuple[float, dict]] = {}
plans_lock = Lock()


def get_available_targets(plan_data: dict) -> dict[str, float]:
    try:
        demographics = CalorieRequest.model_validate(
            plan_data["demographics"]
        )
        meal_plan = MealPlanDraft.model_validate(
            plan_data["base_meal_plan"]
        )
        calorie_result = plan_data["calorie_result"]
        if not isinstance(calorie_result, dict):
            return {}
        maintenance = calorie_result["maintenance_calories"]
        if (
            isinstance(maintenance, bool)
            or not isinstance(maintenance, (int, float))
            or not math.isfinite(maintenance)
            or maintenance <= 0
        ):
            return {}
    except (KeyError, TypeError, ValidationError):
        return {}

    bmi = demographics.weight_kg / (demographics.height_cm / 100) ** 2
    # Conservative automated weight loss limits for adults.
    minimum_calories = 1500 if demographics.sex == "male" else 1200
    targets = {}

    for name, key in (
        ("maintenance", "maintenance_calories"),
        ("mild_weight_loss", "mild_weight_loss"),
        ("gradual_weight_loss", "gradual_weight_loss"),
        ("aggressive_weight_loss", "aggressive_weight_loss")
    ):
        target = calorie_result.get(key)
        if (
            isinstance(target, bool)
            or not isinstance(target, (int, float))
            or not math.isfinite(target)
        ):
            continue
        if target < minimum_calories or target > maintenance:
            continue
        max_reduction = (
            min(800, 0.30 * maintenance)
            if name == "aggressive_weight_loss"
            else 0.25 * maintenance
        )
        if name != "maintenance" and (
            bmi < 25 or target >= maintenance
            or maintenance - target > max_reduction
        ):
            continue

        try:
            optimize_portions(
                meal_plan,
                plan_data["nutrition_results"],
                target,
                weight_kg=demographics.weight_kg
            )
        except (IndexError, KeyError, TypeError, ValueError):
            continue
        targets[name] = target

    return targets


def save_plan(plan_data: dict) -> str:

    plan_id = token_urlsafe(32)
    now = monotonic()

    with plans_lock:

        # Remove expired plans
        expired_ids = [
            key
            for key, (expires_at, _) in plans.items()
            if expires_at <= now
        ]

        for key in expired_ids:
            plans.pop(key)

        # Limit memory usage
        while len(plans) >= MAX_PLANS:
            oldest_id = next(iter(plans))
            plans.pop(oldest_id)

        plans[plan_id] = (
            now + PLAN_TTL_SECONDS,
            plan_data
        )

    return plan_id


def get_plan(plan_id: str) -> dict:

    with plans_lock:

        entry = plans.get(plan_id)

        if entry is None:
            raise HTTPException(
                status_code=404,
                detail="Diet plan not found or expired"
            )

        expires_at, plan_data = entry

        if monotonic() >= expires_at:

            plans.pop(plan_id)

            raise HTTPException(
                status_code=404,
                detail="Diet plan has expired"
            )

        return plan_data


def build_response(
    plan_id: str,
    plan_data: dict,
    selected_target: str
) -> DietPlanResponse:

    return DietPlanResponse(
        plan_id=plan_id,
        selected_target=selected_target,
        available_targets=get_available_targets(plan_data),
        meal_plan=plan_data["meal_plan"],
        calorie_result=plan_data["calorie_result"],
        dietary_preferences=plan_data["dietary_preferences"]
    )


@router.post(
    "/generate",
    response_model=DietPlanResponse
)
def generate_diet(data: DietPlanRequest):

    try:
        plan_data = generate_diet_plan(data)

        plan_id = save_plan(plan_data)

        return build_response(
            plan_id,
            plan_data,
            "maintenance"
        )

    except DietPlanInputError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc)
        ) from None

    except ValueError as exc:
        logger.exception("Diet plan generation failed: %s", exc)
        raise HTTPException(
            status_code=422,
            detail="Unable to construct a feasible meal plan"
        ) from None

    except RateLimitError as exc:
        retry_after = exc.response.headers.get("retry-after")
        raise HTTPException(
            status_code=429,
            detail="AI provider rate limit exceeded. Please retry later.",
            headers=(
                {"Retry-After": retry_after}
                if retry_after
                else None
            )
        ) from None

    except Exception:
        logger.exception("Diet generation failed")

        raise HTTPException(
            status_code=502,
            detail="Diet generation service is temporarily unavailable"
        ) from None


@router.post(
    "/adjust",
    response_model=DietPlanResponse
)
def adjust_diet(data: DietAdjustmentRequest):

    plan_data = get_plan(data.plan_id)

    approved_targets = get_available_targets(plan_data)

    if data.selected_target not in approved_targets:
        raise HTTPException(
            status_code=422,
            detail="Selected calorie target is unavailable"
        )

    try:
        adjusted_data = switch_calorie_target(
            plan_data=plan_data,
            selected_target=data.selected_target,
            approved_targets=approved_targets
        )

        return build_response(
            data.plan_id,
            adjusted_data,
            data.selected_target
        )

    except ValueError:
        raise HTTPException(
            status_code=422,
            detail="Unable to adjust the meal plan"
        ) from None

    except Exception as exc:
        logger.warning(
            "Diet adjustment failed: %s",
            type(exc).__name__
        )

        raise HTTPException(
            status_code=502,
            detail="Diet adjustment service is temporarily unavailable"
        ) from None
