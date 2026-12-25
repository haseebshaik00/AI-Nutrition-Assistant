from fastapi.testclient import TestClient

from app.main import app
from app.model import get_model
from app.schemas import WorkoutInput


client = TestClient(app)
SAMPLE = {
    "gender": "male", "age": 30, "height_cm": 170, "weight_kg": 70,
    "duration_min": 30, "heart_rate_bpm": 120, "body_temp_c": 38.5,
}


def test_prediction_has_ordered_interval_and_measured_holdout_coverage():
    response = client.post("/api/calfit/predict", json=SAMPLE)
    assert response.status_code == 200
    prediction = response.json()
    assert 0 <= prediction["lower_kcal"] <= prediction["estimate_kcal"] <= prediction["upper_kcal"]
    assert prediction["nominal_coverage"] == 0.95
    assert prediction["holdout_coverage"] >= 0.94
    assert prediction["training_samples"] == 9000
    assert prediction["calibration_samples"] == 3000
    assert prediction["holdout_samples"] == 3000


def test_duration_and_heart_rate_are_monotone():
    model = get_model()
    baseline = model.predict(WorkoutInput(**SAMPLE)).estimate_kcal
    for field, higher in [("duration_min", 45), ("heart_rate_bpm", 140)]:
        changed = model.predict(WorkoutInput(**(SAMPLE | {field: higher}))).estimate_kcal
        assert changed >= baseline


def test_rejects_invalid_or_extra_inputs():
    for bad in [SAMPLE | {"duration_min": 0}, SAMPLE | {"gender": "unknown"}, SAMPLE | {"Calories": 300}]:
        assert client.post("/api/calfit/predict", json=bad).status_code == 422


def test_health_does_not_need_model_training():
    assert client.get("/api/calfit/health").json() == {"status": "healthy", "service": "calfit"}
