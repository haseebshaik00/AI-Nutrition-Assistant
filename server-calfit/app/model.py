"""Production adaptation of the CalFit notebook's split-conformal model."""

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import train_test_split

from .schemas import WorkoutInput, WorkoutPrediction


DATA_DIR = Path(__file__).resolve().parents[1] / "data"
FEATURES = ["Gender", "Age", "Height", "Weight", "Duration", "Heart_Rate", "Body_Temp", "BMI"]
ALPHA = 0.05
RANDOM_STATE = 42


def load_training_data(data_dir: Path = DATA_DIR) -> tuple[pd.DataFrame, pd.Series]:
    exercise = pd.read_csv(data_dir / "exercise.csv")
    calories = pd.read_csv(data_dir / "calories.csv")
    frame = exercise.merge(calories, on="User_ID", how="inner", validate="one_to_one")
    numeric = ["Age", "Height", "Weight", "Duration", "Heart_Rate", "Body_Temp", "Calories"]
    for column in numeric:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    frame["Gender"] = frame["Gender"].str.strip().str.lower().map({"male": 1, "female": 0})
    frame = frame.dropna(subset=numeric + ["Gender"]).copy()
    if len(frame) < 100:
        raise ValueError("CalFit training data is missing or incomplete")
    frame["BMI"] = (frame["Weight"] / (frame["Height"] / 100) ** 2).round(2)
    return frame[FEATURES], frame["Calories"]


@dataclass(frozen=True)
class CalFitModel:
    regressor: HistGradientBoostingRegressor
    quantile: float
    training_samples: int
    calibration_samples: int
    holdout_samples: int
    holdout_coverage: float

    def predict(self, workout: WorkoutInput) -> WorkoutPrediction:
        bmi = round(workout.weight_kg / (workout.height_cm / 100) ** 2, 2)
        features = pd.DataFrame([[
            int(workout.gender == "male"), workout.age, workout.height_cm,
            workout.weight_kg, workout.duration_min, workout.heart_rate_bpm,
            workout.body_temp_c, bmi,
        ]], columns=FEATURES)
        estimate = max(0.0, float(self.regressor.predict(features)[0]))
        return WorkoutPrediction(
            estimate_kcal=round(estimate, 1),
            lower_kcal=round(max(0.0, estimate - self.quantile), 1),
            upper_kcal=round(estimate + self.quantile, 1),
            nominal_coverage=1 - ALPHA,
            holdout_coverage=round(self.holdout_coverage, 4),
            model="Monotone gradient boosting + split conformal",
            training_samples=self.training_samples,
            calibration_samples=self.calibration_samples,
            holdout_samples=self.holdout_samples,
        )


@lru_cache(maxsize=1)
def get_model() -> CalFitModel:
    features, target = load_training_data()
    train_full, holdout_x, target_full, holdout_y = train_test_split(
        features, target, test_size=0.2, random_state=RANDOM_STATE
    )
    train_x, calibration_x, train_y, calibration_y = train_test_split(
        train_full, target_full, test_size=0.25, random_state=RANDOM_STATE
    )
    regressor = HistGradientBoostingRegressor(
        loss="squared_error", max_depth=5, learning_rate=0.05,
        max_iter=500, monotonic_cst=[0, 0, 0, 0, 1, 1, 0, 0],
        random_state=RANDOM_STATE,
    )
    regressor.fit(train_x, train_y)
    residuals = np.abs(calibration_y.to_numpy() - regressor.predict(calibration_x))
    # Finite-sample split-conformal quantile. The notebook used the ordinary 95th percentile.
    rank = min(len(residuals), int(np.ceil((len(residuals) + 1) * (1 - ALPHA))))
    quantile = float(np.partition(residuals, rank - 1)[rank - 1])
    holdout_predictions = regressor.predict(holdout_x)
    coverage = float(np.mean(np.abs(holdout_y.to_numpy() - holdout_predictions) <= quantile))
    return CalFitModel(
        regressor=regressor, quantile=quantile,
        training_samples=len(train_x), calibration_samples=len(calibration_x),
        holdout_samples=len(holdout_x), holdout_coverage=coverage,
    )
