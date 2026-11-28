# KEDS Backend API Documentation

This backend is the orchestration layer for KEDS. It exposes deterministic risk scoring, combined assessment with LLM support, and health endpoints for runtime monitoring.

## Base URL
- Local: http://127.0.0.1:4000

## Runtime Dependencies
- Node.js 20+
- Express 5
- KDEDS_LLM service (optional for enhanced assessment output)

## Environment Variables
Defined in `.env` (sample in `.env.example`):

- `APP_NAME`: API display name
- `PORT`: server port (default `4000`)
- `NODE_ENV`: `development` or `production`
- `LLM_SERVICE_URL`: LLM base URL (default `http://127.0.0.1:8010`)
- `LLM_TIMEOUT_MS`: timeout for LLM calls in milliseconds (default `20000`)
- `CORS_ORIGIN`: comma-separated allowed origins (unset = any)

## Start Instructions
1. Install dependencies
   - `npm install`
2. Create env file
   - copy `.env.example` to `.env`
3. Run dev server
   - `npm run dev`
4. Run production mode
   - `npm start`

## API Summary
- `GET /health`
- `GET /serverhealth`
- `POST /api/risk`
- `POST /api/assessment`

---

## 1) GET /health
Purpose: basic heartbeat for process liveness.

Request:
- Method: `GET`
- Body: none

Success Response (200):
```json
{
  "success": true,
  "status": "ok",
  "timestamp": "2026-04-04T16:00:00.000Z"
}
```

---

## 2) GET /serverhealth
Purpose: detailed server status including dependency check against KDEDS_LLM and list of available endpoints.

Request:
- Method: `GET`
- Body: none

Behavior:
- Marks server as active
- Reports uptime and response time
- Performs an HTTP check to `${LLM_SERVICE_URL}/health`
- Returns all currently exposed API endpoints

Success Response (200):
```json
{
  "success": true,
  "data": {
    "server": {
      "status": "active",
      "app_name": "KEDS Backend",
      "node_env": "development",
      "uptime_seconds": 145,
      "timestamp": "2026-04-04T16:00:00.000Z",
      "response_time_ms": 24
    },
    "llm": {
      "configured_url": "http://127.0.0.1:8010",
      "reachable": true,
      "status_code": 200,
      "response_time_ms": 12,
      "error": null
    },
    "endpoints": [
      { "method": "GET", "path": "/health", "description": "Basic service heartbeat" },
      { "method": "GET", "path": "/serverhealth", "description": "Detailed server and dependency status" },
      { "method": "POST", "path": "/api/risk", "description": "Deterministic kidney risk scoring" },
      { "method": "POST", "path": "/api/assessment", "description": "Combined risk + LLM explanation" }
    ]
  }
}
```

If LLM is down, `reachable` becomes `false` and `error` contains an error code.

---

## 3) POST /api/risk
Purpose: deterministic risk scoring using symptoms, history, and selected lab values.

Request:
- Method: `POST`
- Content-Type: `application/json`

Accepted body:
```json
{
  "symptoms": ["fatigue", "nocturia", "ankle_swelling"],
  "history": ["diabetes", "hypertension", "family_kidney_disease"],
  "labs": {
    "egfr": 52,
    "uacr": 45
  },
  "demographics": {
    "age": 54,
    "sex": "female"
  }
}
```

Validation Rules:
- Body must be a JSON object
- `symptoms` optional array, max 30 items
- `history` optional array, max 30 items
- each symptom/history item: non-empty string, max 80 chars
- `labs` optional object
- `labs.egfr`: number between 0 and 200
- `labs.uacr`: number between 0 and 10000
- `demographics` optional object

Success Response (200):
```json
{
  "success": true,
  "data": {
    "riskScore": 0.85,
    "riskLevel": "high",
    "topFactors": [
      "history:diabetes",
      "history:hypertension",
      "symptom:ankle_swelling",
      "lab:uacr_elevated",
      "lab:egfr_reduced"
    ]
  }
}
```

Validation Error Response (400):
```json
{
  "success": false,
  "message": "Validation failed",
  "errors": [
    {
      "field": "labs.egfr",
      "message": "labs.egfr must be a number between 0 and 200"
    }
  ]
}
```

---

## 4) POST /api/assessment
Purpose: full assessment response combining deterministic risk with LLM explanation.

Request:
- Method: `POST`
- Content-Type: `application/json`

Accepted body:
```json
{
  "question": "What should be my next kidney screening steps?",
  "symptoms": ["fatigue", "nocturia"],
  "history": ["diabetes"],
  "labs": {
    "egfr": 58,
    "uacr": 36
  },
  "demographics": {
    "age": 49,
    "sex": "male"
  }
}
```

Validation Rules:
- All `POST /api/risk` rules apply
- `question` optional string, 4 to 600 chars

Success Response (200):
```json
{
  "success": true,
  "data": {
    "risk_score": 0.63,
    "risk_level": "moderate",
    "top_factors": [
      "history:diabetes",
      "symptom:fatigue",
      "symptom:nocturia",
      "lab:uacr_elevated",
      "lab:egfr_reduced"
    ],
    "llm_explanation": "Based on the profile, periodic kidney monitoring and clinician follow-up are recommended...",
    "answer_mode": "extractive",
    "sources": [{ "n": 1, "title": "...", "publisher": "...", "url": "https://...", "locator": "", "passage": "..." }],
    "risk_flags": [],
    "confidence_note": "Moderate confidence: response grounded in retrieved context.",
    "disclaimer": "This response is educational decision support and not a diagnosis."
  }
}
```

Fallback LLM Response (LLM unavailable, still HTTP 200 from backend):
```json
{
  "success": true,
  "data": {
    "risk_score": 0.63,
    "risk_level": "moderate",
    "top_factors": ["history:diabetes"],
    "llm_explanation": "LLM guidance is temporarily unavailable. Please rely on clinical screening tests and clinician review.",
    "sources": [],
    "risk_flags": ["llm_unavailable", "ECONNREFUSED"],
    "confidence_note": "Low confidence: fallback response used.",
    "disclaimer": "This response is educational decision support and not a diagnosis."
  }
}
```

Validation Error Response (400): same schema as `POST /api/risk`.

---

## Global Error Responses

404 Not Found:
```json
{
  "success": false,
  "message": "Route not found"
}
```

500 Internal Server Error:
```json
{
  "success": false,
  "message": "Unexpected server error",
  "request_path": "/api/assessment"
}
```

## Tests
`npm test` (node:test, uses a stub LLM server).

## Optimization and Reliability Notes
- Request payloads are validated and sanitized using `express-validator`.
- Backend degrades safely when LLM is unavailable.
- Rate limiting is enabled globally.
- Security headers are set via `helmet`.
- Request logs are produced with `morgan`.

## Current Source Map
- App setup: `src/app.js`
- Server bootstrap: `server.js`
- Routes:
  - `src/routes/health.routes.js`
  - `src/routes/serverhealth.routes.js`
  - `src/routes/risk.routes.js`
  - `src/routes/assessment.routes.js`
- Services:
  - `src/services/risk.service.js`
  - `src/services/llm.service.js`
- Validation:
  - `src/validators/shared.validator.js`
  - `src/middleware/validate.middleware.js`
