# CalFit service

This is the independent workout calorie prediction server for NourishAI 1.1.0. It adapts the [CalFit research project](https://github.com/haseebshaik00/CalFit-STA-221-Project) into an API. The source notebooks, README, license, and CSV datasets are preserved in `research/`, `LICENSE`, and `data/`. The CalFit source repository is not modified.

## Run

From `server-calfit/`:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

The first prediction fits the model from the bundled CSVs and may take a few seconds. Each server process caches that model in memory. No user workout data is stored.

## API

`GET /api/calfit/health` checks service availability without training the model.

`POST /api/calfit/predict` accepts:

```json
{
  "gender": "male",
  "age": 30,
  "height_cm": 170,
  "weight_kg": 70,
  "duration_min": 30,
  "heart_rate_bpm": 120,
  "body_temp_c": 38.5
}
```

It returns a point estimate, lower and upper range bounds in kcal, nominal coverage, measured held out coverage, and dataset split sizes. See [interactive API documentation](http://127.0.0.1:8001/docs) when the server is running.

## Method and limits

The 15,000 paired records are merged by `User_ID`. After cleaning and computing BMI, a seeded 80%/20% development and held out split is made. The development set is split again into 9,000 training and 3,000 calibration records. A histogram gradient boosting regressor uses the notebook's hyperparameters and nondecreasing constraints for duration and heart rate. Absolute calibration residuals set a finite sample 95% split conformal quantile. The final 3,000 records measure held out interval coverage.

The interval is calibrated on this dataset and assumes future workouts are comparable to its records. Its coverage is an aggregate property, not a guarantee for an individual workout or every subgroup. Calories are an exercise estimate, not a daily nutrition target, and no result automatically changes meal planning.

To run tests, install `requirements-dev.txt` and run `python -m pytest -q` from this directory.
