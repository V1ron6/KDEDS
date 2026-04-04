# KEDS Backend

Express API layer for KEDS.

## Features
- Health endpoint
- Risk scoring endpoint
- Combined assessment endpoint
- Optional integration with KDEDS_LLM ask endpoint

## Quick start
1. Install dependencies
   npm install

2. Create environment file
   copy .env.example .env

3. Run in development
   npm run dev

## Default server
- http://127.0.0.1:4000

## Endpoints
- GET /health
- POST /api/risk
- POST /api/assessment

## Notes
- /api/assessment combines deterministic risk scoring with LLM explanation if available.
- If LLM is unavailable, backend returns a safe fallback explanation.
