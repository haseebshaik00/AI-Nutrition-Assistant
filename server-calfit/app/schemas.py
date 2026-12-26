from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class WorkoutInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    gender: Literal["male", "female"]
    age: int = Field(ge=18, le=80)
    height_cm: float = Field(ge=140, le=200, allow_inf_nan=False)
    weight_kg: float = Field(ge=40, le=120, allow_inf_nan=False)
    duration_min: float = Field(ge=5, le=120, allow_inf_nan=False)
    heart_rate_bpm: float = Field(ge=60, le=200, allow_inf_nan=False)
    body_temp_c: float = Field(ge=35, le=41, allow_inf_nan=False)


class WorkoutPrediction(BaseModel):
    estimate_kcal: float
    lower_kcal: float
    upper_kcal: float
    nominal_coverage: float
    holdout_coverage: float
    model: str
    training_samples: int
    calibration_samples: int
    holdout_samples: int
