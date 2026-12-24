# NourishAI — AI Nutrition Assistant

NourishAI is a full-stack nutrition dashboard for estimating daily calories, exploring the nutrient profile of a food, and generating a personalized daily meal plan. It combines deterministic calculations and USDA FoodData Central nutrition data with structured AI outputs and an agent that can call the project's calorie and nutrition tools.

## Version

**1.0.0** is the current baseline for NourishAI. Future development checkpoints will be documented in this README as the project evolves.

![NourishAI dashboard showing the calorie calculator, food nutrition analyzer, and diet plan](assets/NourishAI.png)

## What it does

| Module | Details |
| --- | --- |
| **Calorie Calculator** | Uses age, sex, height, weight, and activity level to estimate basal metabolic rate, maintenance calories, and three weight-loss targets. Accepts metric or imperial measurements in the UI. The calculation uses the Mifflin–St Jeor equation and activity multipliers; it does not call an LLM. |
| **Food Nutrition Analyzer** | Looks up a food and optional serving weight, then displays calories, protein, carbohydrates, fat, fiber, top micronutrients, and AI-generated insights. Nutrition numbers are calculated from USDA records; the UI identifies whether the source was the live API or the bundled local dataset. This module works independently of the calorie calculator. |
| **AI-Agent Driven Diet Plan** | Uses the calculated calorie profile and optional dietary preferences to draft meals. An agent calls the calorie and nutrition tools, then a deterministic optimizer adjusts food portions against the target and nutrition constraints. The UI shows meals, daily totals, and macro distribution. Available calorie targets can be selected to recalculate portions using the same verified food data. |

## Architecture

The React and TypeScript frontend validates API data with Zod. FastAPI and Pydantic validate requests and responses. OpenAI powers food query interpretation, food selection, nutrition explanations, preference extraction, and diet agent tool calls. Instructor parses structured meal drafts; NumPy and SciPy optimize portions. The calorie calculation and nutrient arithmetic run in Python.

### Calorie Calculator

The frontend normalizes measurements to metric units before sending a validated request. The backend calculates BMR and calorie estimates, and the validated response unlocks diet plan generation.

![Calorie Calculator architecture](assets/calorie-calculator-architecture.png)

### Food Nutrition Analyzer

The backend searches USDA FoodData Central and falls back to a bundled local USDA dataset when live retrieval fails or has no suitable match. It validates the selected food record, scales its nutrient values to the requested serving, and generates a structured explanation grounded in those values.

![Food Nutrition Analyzer architecture](assets/food-nutrition-analyzer-architecture.png)

### AI-Agent Driven Diet Plan

The backend extracts dietary preferences, runs a bounded tool-calling agent, structures the meal draft, and optimizes portions using verified calorie and nutrition results. Generated plans are kept temporarily in memory so the user can switch among server-approved targets without another LLM call.

![AI-Agent Driven Diet Plan architecture](assets/ai-agent-diet-plan-architecture.png)

## Run locally

You need Python, Node.js with npm, an OpenAI API key, and a USDA FoodData Central API key for live food lookup. Without a USDA key, food lookup can use the bundled local dataset.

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

2. In another terminal, start the frontend:

   ```bash
   cd frontend
   npm ci
   npm run dev
   ```

3. Open [http://localhost:5173](http://localhost:5173). Vite proxies `/api` requests to the backend at `http://127.0.0.1:8000`. If the API is hosted elsewhere, set `VITE_API_BASE_URL` for the frontend.

FastAPI's interactive API documentation is available at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

## API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/api/health` | Check backend availability |
| `POST` | `/api/calories/calculate` | Calculate BMR and calorie targets |
| `POST` | `/api/nutrition/analyze` | Analyze a food and serving weight |
| `POST` | `/api/diet/generate` | Generate a meal plan from demographics and preferences |
| `POST` | `/api/diet/adjust` | Reoptimize a saved plan for an available calorie target |

## Current limits

Diet plans are informational drafts. Allergy-specific plans are rejected because the nutrition dataset cannot verify allergen safety. A target is offered only when the backend can find a feasible portion adjustment, so some weight-loss targets may be unavailable. Plans are stored in memory for 30 minutes and are lost when the backend restarts. The optimizer checks calories, macros, protein, and fiber; it does not establish complete micronutrient adequacy or replace individualized medical advice.

## Stack

React, TypeScript, Vite, Tailwind CSS, Zod · FastAPI, Pydantic, OpenAI, Instructor · USDA FoodData Central, RapidFuzz · NumPy, SciPy
