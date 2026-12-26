# NourishAI (1.1.0) — AI Nutrition Assistant

NourishAI is a full-stack dashboard for daily nutrition guidance and workout calorie estimates. Nutrition Analysis estimates daily calories, explores food nutrients, and generates meal plans. The CalFit tab predicts calories burned during one workout with a 95% prediction range. Both tabs share one React frontend; their APIs run as separate servers.

## Version 1.1.0 — CalFit Integration

**1.1.0 is the version of the whole NourishAI project**: the frontend, Nutrition Analysis API, and CalFit API. The repository's [`VERSION`](VERSION) file records the release version, and both APIs expose it in their OpenAPI metadata.

![Nutrition Analysis dashboard showing the calorie calculator, food nutrition analyzer, and diet plan](assets/NourishAI.png)

The image shows the Nutrition Analysis modules; the Nutrition Analysis and CalFit tabs now sit in the header beside the NourishAI logo.

**CalFit research report:** [Read the full PDF](guide/CalFit.pdf).

## What it does

| Module | Details |
| --- | --- |
| **Calorie Calculator** | Uses age, sex, height, weight, and activity level to estimate basal metabolic rate, maintenance calories, and three weight-loss targets. Accepts metric or imperial measurements in the UI. The calculation uses the Mifflin–St Jeor equation and activity multipliers; it does not call an LLM. |
| **Food Nutrition Analyzer** | Looks up a food and optional serving weight, then displays calories, protein, carbohydrates, fat, fiber, top micronutrients, and AI-generated insights. Nutrition numbers are calculated from USDA records; the UI identifies whether the source was the live API or the bundled local dataset. This module works independently of the calorie calculator. |
| **AI-Agent Driven Diet Plan** | Uses the calculated calorie profile and optional dietary preferences to draft meals. An agent calls the calorie and nutrition tools, then a deterministic optimizer adjusts food portions against the target and nutrition constraints. The UI shows meals, daily totals, and macro distribution. Available calorie targets can be selected to recalculate portions using the same verified food data. |
| **CalFit Workout Predictor** | Uses age, sex as recorded in the source study, height, weight, workout duration, heart rate, and body temperature to estimate exercise calories. A monotone gradient boosting model and split conformal calibration provide a point estimate and 95% prediction range. The result is for one workout and does not automatically alter daily targets or a meal plan. |

## Architecture

The React and TypeScript frontend validates API data with Zod. It connects to two independent FastAPI services. The original `backend/` serves nutrition analysis on port 8000. The new `server-calfit/` serves workout predictions on port 8001, training its model from copied CalFit research data when first used. Vite routes each API path to the correct server during local development.

```mermaid
flowchart LR
    UI[One React frontend] -->|/api/calories, /api/nutrition, /api/diet| N[Nutrition API :8000]
    UI -->|/api/calfit| C[CalFit API :8001]
    C --> D[Copied CalFit exercise and calorie datasets]
```

In the nutrition service, OpenAI powers food query interpretation, food selection, nutrition explanations, preference extraction, and diet agent tool calls. Instructor parses structured meal drafts; NumPy and SciPy optimize portions. The calorie calculation and nutrient arithmetic run in Python. The diagram below details the Nutrition Analysis pipeline.

![NourishAI system architecture and end-to-end workflow](<assets/NourishAI architecture and workflow.png>)

### Calorie Calculator

The frontend normalizes measurements to metric units before sending a validated request. The backend calculates BMR and calorie estimates, and the validated response unlocks diet plan generation.

![Calorie Calculator architecture](assets/calorie-calculator-architecture.png)

### Food Nutrition Analyzer

The backend searches USDA FoodData Central and falls back to a bundled local USDA dataset when live retrieval fails or has no suitable match. It validates the selected food record, scales its nutrient values to the requested serving, and generates a structured explanation grounded in those values.

![Food Nutrition Analyzer architecture](assets/food-nutrition-analyzer-architecture.png)

### AI-Agent Driven Diet Plan

The backend extracts dietary preferences, runs a bounded tool-calling agent, structures the meal draft, and optimizes portions using verified calorie and nutrition results. Generated plans are kept temporarily in memory so the user can switch among server-approved targets without another LLM call.

![AI-Agent Driven Diet Plan architecture](assets/ai-agent-diet-plan-architecture.png)

### CalFit Workout Predictor

The [original CalFit project](https://github.com/haseebshaik00/CalFit-STA-221-Project) supplied two research notebooks, `exercise.csv`, `calories.csv`, and its license. Copies are kept in `server-calfit/research/`, `server-calfit/data/`, and `server-calfit/LICENSE`; the source repository was not changed. The added [CalFit research report](guide/CalFit.pdf) describes the study, model comparisons, and interval analysis. The service reproduces the notebook's feature engineering and monotone histogram gradient boosting settings, then uses a finite sample split conformal quantile for the interval. It reports measured coverage from a held out test split. [The CalFit service guide](server-calfit/README.md) describes the method and input limits.

## Run locally

You need Python, Node.js with npm, and separate terminals for the two servers and frontend. Nutrition Analysis needs an OpenAI API key; a USDA FoodData Central API key enables live food lookup, while the bundled local dataset can be used without one. CalFit needs no API keys.

1. Start the backend from the repository root:

   ```bash
   cd backend
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   ```

   Create `backend/.env` with your keys:

   ```dotenv
   OPENAI_API_KEY=your_openai_api_key
   USDA_API_KEY=your_usda_api_key
   # Optional: OPENAI_MODEL=your_supported_model
   ```

   Then run:

   ```bash
   uvicorn app.main:app --reload
   ```

2. In another terminal, start CalFit from the repository root:

   ```bash
   cd server-calfit
   python3 -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   uvicorn app.main:app --reload --port 8001
   ```

   The first workout prediction trains the model in memory from the copied CSV files and can take a few seconds.

3. In a third terminal, start the frontend:

   ```bash
   cd frontend
   npm ci
   npm run dev
   ```

4. Open [http://localhost:5173](http://localhost:5173). Vite proxies `/api/calfit` to `http://127.0.0.1:8001` and other `/api` requests to `http://127.0.0.1:8000`. For separately hosted APIs, set `VITE_CALFIT_API_BASE_URL` and `VITE_API_BASE_URL` in the frontend environment.

Interactive API documentation is available for [Nutrition Analysis](http://127.0.0.1:8000/docs) and [CalFit](http://127.0.0.1:8001/docs).

## API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/api/health` | Check backend availability |
| `POST` | `/api/calories/calculate` | Calculate BMR and calorie targets |
| `POST` | `/api/nutrition/analyze` | Analyze a food and serving weight |
| `POST` | `/api/diet/generate` | Generate a meal plan from demographics and preferences |
| `POST` | `/api/diet/adjust` | Reoptimize a saved plan for an available calorie target |
| `GET` | `/api/calfit/health` | Check the independent CalFit server |
| `POST` | `/api/calfit/predict` | Estimate calories burned and a 95% prediction range for one workout |

## Current limits

Diet plans are informational drafts. Allergy-specific plans are rejected because the nutrition dataset cannot verify allergen safety. A target is offered only when the backend can find a feasible portion adjustment, so some weight-loss targets may be unavailable. Plans are stored in memory for 30 minutes and are lost when the backend restarts. The optimizer checks calories, macros, protein, and fiber; it does not establish complete micronutrient adequacy or replace individualized medical advice.

CalFit's prediction range is calibrated on its research dataset. Its nominal 95% coverage applies to comparable data in aggregate and is not an individual guarantee. The model requires a measured workout heart rate and body temperature; its estimate is not a daily energy budget. CalFit input is processed in memory and is not stored.

## Stack

React, TypeScript, Vite, Tailwind CSS, Zod · two FastAPI and Pydantic services · OpenAI, Instructor · USDA FoodData Central, RapidFuzz · NumPy, SciPy, pandas, scikit-learn
