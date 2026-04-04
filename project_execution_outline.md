# KEDS 2026 - Comprehensive Outline and Method of Execution

## 1. Workspace Analysis (Current State)

### 1.1 Folder Inventory
- `backend/`: only placeholder file (`nomedia.txt`)
- `frontend/`: only placeholder file (`nomedia.txt`)
- `dTion/`: only placeholder file (`nomedia.txt`)
- `KDEDS_LLM/Outline/`: draft outline notes exist
- `aim.txt`: clear project objective statement

### 1.2 Interpreted Project Goal
Build an integrated system for early kidney disease support that includes:
- Predictive risk estimation
- Early detection support workflow
- Explainable guidance layer
- User-facing interface and API

### 1.3 Readiness Assessment
- Product intent exists
- Implementation code does not yet exist
- Technical design is not yet unified across modules
- Best immediate action: initialize architecture and execution sequence before coding

---

## 2. Target System Blueprint

## 2.1 High-Level Components
- `frontend` (React + Vite): Patient/clinician UI and visual analytics
- `backend` (Express.js): API gateway, auth, business rules, orchestration
- `dTion` (Detection module): feature engineering + prediction logic + model artifacts
- `KDEDS_LLM` (Python): medical Q&A, explanation generation, triage assistant

## 2.2 Data Flow
1. User enters profile, symptoms, lab values.
2. Frontend sends data to backend validation endpoints.
3. Backend calls detection module for risk score.
4. Backend calls LLM module for explanation + next-step guidance.
5. Backend returns unified response to frontend.
6. Frontend renders risk score, explanation, and recommended actions.

## 2.3 Core Non-Functional Requirements
- Privacy-first design and minimal PHI storage
- Explainability for risk output
- Audit logging for model responses
- Reproducible model training and versioning
- Safe fallback responses when uncertainty is high

---

## 3. Folder-Level Responsibilities

## 3.1 `frontend/`
Deliverables:
- App shell with route structure
- Intake forms (demographics, symptoms, labs)
- Risk dashboard (score, confidence, trend)
- Explainability panel (top risk factors)
- Guidance panel (screening recommendations)
- Error/loading states and input guardrails

Suggested structure:
- `src/pages/`
- `src/components/`
- `src/services/api.ts`
- `src/types/`
- `src/state/`

## 3.2 `backend/`
Deliverables:
- Express server bootstrap + environment config
- Input schema validation (zod/joi)
- Risk prediction endpoint
- Explanation endpoint
- Combined assessment endpoint
- Logging, health check, and API docs

Suggested structure:
- `src/server.ts`
- `src/routes/`
- `src/controllers/`
- `src/services/`
- `src/middleware/`
- `src/config/`

## 3.3 `dTion/`
Deliverables:
- Dataset definition and feature schema
- Baseline model training scripts
- Metrics report (AUC, recall, precision, calibration)
- Inference interface callable by backend
- Versioned model artifacts and metadata

Suggested structure:
- `data/`
- `notebooks/`
- `src/features/`
- `src/training/`
- `src/inference/`
- `models/`

## 3.4 `KDEDS_LLM/`
Deliverables:
- Domain corpus ingestion + cleaning
- Prompt strategy for medical-safe responses
- RAG or fine-tuning pipeline (phase-dependent)
- Guardrails (uncertainty, escalation, disclaimer rules)
- Evaluation set for factuality and safety

Suggested structure:
- `data/raw/`
- `data/processed/`
- `src/ingest/`
- `src/retrieval/`
- `src/generation/`
- `src/evaluation/`

---

## 4. Method of Execution (Phased)

## Phase 0: Alignment and Definition (Week 1)
Objectives:
- Lock scope and user personas
- Define clinical boundaries (decision support only)
- Finalize architecture and interfaces

Outputs:
- Product requirements doc
- API contract draft
- Risk model target definition
- LLM safety policy v1

Exit criteria:
- Team agreement on measurable MVP definition

## Phase 1: Foundation Setup (Week 2)
Objectives:
- Initialize all repositories/modules
- Add linting, formatting, testing, CI basics
- Configure environment management

Outputs:
- Running frontend skeleton
- Running backend skeleton
- Python module scaffolds for dTion + LLM
- Shared `.env.example` and config docs

Exit criteria:
- All modules boot locally with health checks

## Phase 2: Detection MVP (Weeks 3-4)
Objectives:
- Create first predictive baseline
- Build reproducible training and evaluation pipeline
- Expose inference contract

Outputs:
- Trained baseline model
- Model card with assumptions/limits
- Prediction endpoint integrated in backend

Exit criteria:
- Minimum target: high recall for at-risk screening use case

## Phase 3: LLM Guidance MVP (Weeks 5-6)
Objectives:
- Build medical QA/explanation capability
- Add confidence and refusal behavior
- Integrate with backend orchestration

Outputs:
- LLM service with prompt templates
- Source-attributed answers where possible
- Safety filters and escalation messages

Exit criteria:
- Responses pass internal safety and factual checks

## Phase 4: Frontend Integration (Weeks 7-8)
Objectives:
- Connect backend + dTion + LLM outputs into one UX
- Design user-friendly interpretation views

Outputs:
- End-to-end assessment flow
- Risk + explanation + recommendation rendering
- Validation/error UX hardening

Exit criteria:
- Stable full workflow demo

## Phase 5: Validation and Hardening (Weeks 9-10)
Objectives:
- Performance, reliability, and edge-case testing
- Calibration and threshold tuning
- Prompt and retrieval quality tuning

Outputs:
- Test report (functional + model + safety)
- Updated thresholds and mitigation rules
- Pre-release checklist

Exit criteria:
- All critical issues closed

## Phase 6: Release and Monitoring (Weeks 11-12)
Objectives:
- Deploy MVP
- Set up post-release monitoring and feedback loop

Outputs:
- Deployment scripts and runbooks
- Monitoring dashboards
- Iteration backlog for v2

Exit criteria:
- Production-like pilot readiness

---

## 5. Execution Governance

## 5.1 Team Cadence
- Weekly planning + demo
- Daily sync on blockers
- Bi-weekly model review and safety review

## 5.2 Definition of Done (DoD)
A task is complete only when:
- Code merged with review
- Tests pass
- Documentation updated
- Observability/logging added where needed
- Clinical safety constraints checked

## 5.3 Risk Register (Initial)
- Data quality and representativeness risk
- Medical hallucination risk in LLM responses
- Over-reliance on score without clinical context
- Integration drift between modules
- Privacy and compliance constraints

Mitigations:
- Human-in-the-loop review for sensitive outputs
- Threshold-based uncertainty warnings
- Standardized API contracts and versioning
- Regular bias/performance audits

---

## 6. Immediate Action Plan (Next 7 Days)

1. Finalize API contracts for risk and explanation payloads.
2. Scaffold backend endpoints and health checks.
3. Scaffold frontend intake + result pages.
4. Establish dTion baseline dataset schema and training script skeleton.
5. Build LLM ingestion + prompt template skeleton.
6. Implement end-to-end mock path with synthetic outputs.
7. Review against safety checklist and adjust scope.

---

## 7. Suggested Initial API Contract (MVP)

`POST /api/assessment`

Request:
- demographics
- symptoms
- labs
- history

Response:
- `risk_score` (0-1)
- `risk_level` (low/moderate/high)
- `top_factors` (array)
- `llm_explanation` (text)
- `recommended_next_steps` (array)
- `confidence` (0-1)
- `disclaimer` (text)

---

## 8. Success Metrics (MVP)
- Detection recall target for at-risk class
- Calibration error within acceptable threshold
- LLM factuality score on evaluation set
- Response latency target for combined endpoint
- Task completion rate in UI flow

---

## 9. Decision Notes
- Keep architecture modular from day 1.
- Prioritize safe and explainable outputs over model complexity.
- Ship MVP quickly with baseline models, then iterate with measured improvements.
