# NourishAI client (project version 1.1.1)

This is the single React and TypeScript client for NourishAI's NutriLab and CalFit tabs. Version 1.1.1 belongs to the whole project, including both FastAPI services. See the [project README](../README.md) for features, the [CalFit research report](../guide/CalFit.pdf), and instructions for starting all three processes.

For local development, run `npm ci` and `npm run dev` here after starting the APIs on ports 8000 and 8001. Vite proxies `/api/calfit` to CalFit and other `/api` requests to NutriLab. `npm run build` and `npm run lint` check the client.
