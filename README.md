# KEDS 2026

Kidney Early Detection Support (KEDS) is a multi-module project focused on early kidney disease support workflows.

The workspace is organized into frontend, backend, detection/modeling, and LLM modules so each part can evolve independently while integrating through stable API contracts.

## 1. Project Goal

Build an end-to-end system that can:
- collect patient-relevant input (symptoms, history, lab indicators)
- estimate risk for kidney disease screening workflows
- provide explainable, safety-aware guidance through an LLM layer
- support clinician follow-up, not replace diagnosis

Important: this project is a decision-support platform and must not be presented as definitive diagnosis.

## 2. Repository Structure

- aim.txt: initial problem statement
- backend/: Node/Express service layer (risk scoring + LLM orchestration, tested)
- frontend/: React + Vite client app (assessment form, cited guidance)
- dTion/: detection/modeling module (currently scaffold stage)
- KDEDS_LLM/: implemented LLM submodule with retrieval + generation API

## 3. Current Implementation Status

### Completed
- Unified LLM outline and execution strategy
- KDEDS_LLM service scaffold
- Retrieval index builder (TF-IDF)
- LLM inference engine with safety checks
- FastAPI endpoints for health and ask flows
- Fine-tuning starter scripts (LoRA path)
- Seed kidney knowledge base document

### Added 2026-11-28
- Verified-source knowledge base with citations; unverified legacy text moved to KDEDS_LLM/data/legacy_unverified (not indexed)
- LLM tests (pytest) and backend tests (node --test); dependency audit clean
- Fixed: missing labs scored as eGFR 0, top factors dropped lab signals, empty lab fields sent as 0

### Pending
- Detection model pipeline in dTion module
- End-to-end orchestration across all modules
- Automated tests and CI pipeline

## 4. Module Documentation

## 4.1 KDEDS_LLM

Purpose:
- Provide kidney-focused, grounded educational responses for early detection support.

Key files:
- KDEDS_LLM/Outline/combined_outline.md
- KDEDS_LLM/src/kb.py (loader + validation)
- KDEDS_LLM/src/build_index.py (KB validator)
- KDEDS_LLM/src/llm_engine.py
- KDEDS_LLM/src/api.py
- KDEDS_LLM/src/prepare_dataset.py
- KDEDS_LLM/src/fine_tune.py

Behavior:
- Loads a verified knowledge base (KDEDS_LLM/data/kb): 38 paraphrased passages, each tied to one of 7 registered sources (NIDDK, CDC, National Kidney Foundation, KDIGO 2024)
- Retrieves top-k passages with TF-IDF and returns them with numbered citations (title, publisher, URL, locator)
- Default answers are extractive, so they only contain verified text; an optional generator may summarise them but is rejected if it adds numbers or drops citations
- Says so when no verified source matches, instead of guessing
- Emergency wording short-circuits to an escalation message
- Returns a structured response with disclaimer

API contract:
- GET /health (kb size, generation on/off)
- GET /sources (source registry)
- POST /ask

POST /ask response:
- answer: string with [n] citation markers
- mode: extractive | generated | safety | no_source
- sources: array of citations (n, title, publisher, url, locator, passage, score)
- risk_flags, confidence_note, disclaimer

## 4.2 backend

Purpose:
- Unified orchestration service between frontend, dTion, and KDEDS_LLM.

Planned responsibilities:
- request validation
- endpoint orchestration
- data normalization
- observability and logging
- auth and access control (later phase)

Suggested endpoints:
- GET /health
- POST /api/assessment
- POST /api/risk
- POST /api/explanation

## 4.3 frontend

Purpose:
- User-facing workflow for intake, risk summary, and explanation display.

Planned pages:
- intake form page
- risk results dashboard
- explainability details panel
- guidance/next-step recommendations

## 4.4 dTion

Purpose:
- Detection/prediction model pipeline and inference interface.

Planned responsibilities:
- feature schema and preprocessing
- training and evaluation scripts
- model artifact versioning
- inference interface callable by backend

## 5. Recommended API Integration Flow

1. Frontend sends structured intake payload to backend.
2. Backend validates payload and calls dTion prediction interface.
3. Backend sends user question/context to KDEDS_LLM /ask.
4. Backend aggregates outputs into one assessment response.
5. Frontend renders risk score, top factors, guidance, disclaimer.

## 6. Local Setup

Prerequisites:
- Python 3.10-3.13 (tested on 3.12)
- Node.js 20.19+ or 22.12+ (Vite 8)
- pip and virtual environment support

Initial clone/workspace setup:
1. Open workspace root.
2. Configure environment variables where needed.
3. Start module services independently during development.

## 7. Running KDEDS_LLM Locally

From KDEDS_LLM directory:

1. Create environment
- python -m venv .venv
- .\.venv\Scripts\Activate.ps1

2. Install dependencies
- pip install -r requirements.txt

3. Validate the knowledge base
- python -m src.build_index
- pip install -r requirements-dev.txt && pytest

4. Start API server
- uvicorn src.api:app --reload --port 8010

5. Test endpoint (PowerShell)
- Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8010/ask -ContentType "application/json" -Body '{"question":"What are early signs of CKD?"}'

## 8. Safety and Clinical Boundaries

Project safety rules:
- no definitive diagnosis statements
- escalate urgent symptom patterns
- include explicit disclaimer in all model responses
- recommend clinician consultation for persistent or severe symptoms
- maintain source-grounded answer style where possible

## 9. Development Roadmap

Phase 1: Foundation
- scaffold backend and frontend base apps
- standardize shared request/response schemas

Phase 2: Detection MVP
- baseline risk model in dTion
- backend integration for risk endpoint

Phase 3: LLM Integration
- connect backend with KDEDS_LLM /ask
- enrich response schema with explainability fields

Phase 4: End-to-End UX
- complete frontend intake and result pages
- add validation and robust error handling

Phase 5: Hardening
- test coverage
- monitoring and logging improvements
- performance tuning

## 10. Contributing Guidelines

- Keep modules loosely coupled and interface-driven.
- Document contract changes immediately.
- Add tests for all new API behavior.
- Avoid silent breaking changes in payload shape.
- Preserve safety disclaimer and escalation behavior.

## 11. Known Limitations

- Backend/frontend/detection modules are not yet scaffolded.
- Seed knowledge base is minimal and not yet clinical-grade corpus.
- No automated CI, linting, or test suites configured at repository root.
- LLM quality is baseline and intended for iterative improvement.

## 12. Next Recommended Actions

1. Scaffold backend Express project and define /api/assessment contract.
2. Scaffold frontend React app with intake plus result pages.
3. Build dTion baseline model pipeline and inference endpoint.
4. Wire backend to KDEDS_LLM and return unified assessment payload.
5. Add integration tests for full request flow.


## PURELY MADE UP OF OLD CODES AND GPT-5.3 CODES