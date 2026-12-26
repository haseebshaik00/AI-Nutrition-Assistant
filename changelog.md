# Changelog

This file tracks NourishAI changes by version.

## Unreleased

No changes recorded yet.

## 1.1.1 — NutriLab Naming

### Changed

- Renamed the Nutrition Analysis tab to NutriLab, including its tab state and accessibility identifiers.
- Renamed `backend/` to `server-nutrilab/` and `frontend/` to `client/`; updated setup paths and the client package name.
- Updated the NutriLab API title and set the project, client, and both API versions to 1.1.1.

## 1.1.0 — CalFit Integration

### Added

- A mirror glass top navigation with Nutrition Analysis and CalFit tabs in the existing React frontend.
- A CalFit workout form and result panel for estimated exercise calories, a 95% split conformal prediction range, and measured held out coverage.
- An independent `server-calfit/` FastAPI service on port 8001, with validation and endpoints for health and workout prediction.
- Copies of the original CalFit datasets, research notebooks, README, and license, with source attribution.
- The CalFit research report PDF in `guide/`, linked from the project README.
- API and model tests for valid predictions, monotonic behavior, and invalid input handling.

### Changed

- Vite now proxies CalFit requests to port 8001 and existing nutrition requests to port 8000.
- The whole NourishAI project is version 1.1.0, recorded at the repository root and exposed by both API specifications; local setup instructions cover both servers.
- The notebook model was adapted for API use with a finite sample conformal quantile and a cached in-memory model. Workout results remain separate from daily nutrition targets.

## 1.0.0 — Baseline

### Added

- A React and TypeScript dashboard with a calorie calculator, food nutrition analyzer, and AI-agent driven diet plan.
- Deterministic calorie estimates based on the Mifflin–St Jeor equation and activity level, with metric and imperial inputs.
- Food nutrition analysis using USDA FoodData Central records or the bundled local dataset, with AI-generated insights grounded in the nutrient values.
- Diet plan generation with dietary preferences, a tool-calling agent, verified nutrition data, and portion optimization. Available calorie targets can be selected to adjust a saved plan.
- System and module architecture diagrams in the README.
