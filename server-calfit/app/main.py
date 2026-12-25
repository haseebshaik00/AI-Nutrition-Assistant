from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .model import get_model
from .schemas import WorkoutInput, WorkoutPrediction


app = FastAPI(title="CalFit API", version="1.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/api/calfit/health")
def health() -> dict[str, str]:
    return {"status": "healthy", "service": "calfit"}


@app.post("/api/calfit/predict", response_model=WorkoutPrediction)
def predict(workout: WorkoutInput) -> WorkoutPrediction:
    try:
        return get_model().predict(workout)
    except (OSError, ValueError) as error:
        raise HTTPException(status_code=503, detail="CalFit model data is unavailable") from error
