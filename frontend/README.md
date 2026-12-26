# NourishAI frontend (project version 1.1.0)

This is the single React and TypeScript frontend for NourishAI's Nutrition Analysis and CalFit tabs. Version 1.1.0 belongs to the whole project, including both FastAPI services. See the [project README](../README.md) for features, the [CalFit research report](../guide/CalFit.pdf), and instructions for starting all three processes.

For local development, run `npm ci` and `npm run dev` here after starting the APIs on ports 8000 and 8001. Vite proxies `/api/calfit` to CalFit and other `/api` requests to Nutrition Analysis. `npm run build` and `npm run lint` check the frontend.
