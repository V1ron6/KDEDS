# KDEDS_LLM Combined Outline

## 1. Objective
Build a kidney-disease-focused LLM module that supports early detection workflows by providing:
- symptom-aware guidance
- explainable medical context
- safe response behavior with uncertainty handling

This module is decision support only, not diagnosis.

## 2. Combined Strategy From Existing Drafts
The existing outlines suggest two complementary paths. We combine them into one execution track:

1. Baseline MVP path (fast):
- Lightweight RAG (retrieval + generation)
- Small instruction model for quick deployment
- Source-grounded answers with medical disclaimer

2. Advanced path (scale-up):
- Domain data pipeline from PubMed/KDIGO/clinical summaries
- Supervised fine-tuning or LoRA for domain alignment
- Structured evaluation and safety gate before release

## 3. Target Architecture
- Data layer: curated kidney knowledge base + optional QA dataset
- Retrieval layer: chunking + TF-IDF/BM25 (MVP), vector retrieval later
- Generation layer: instruction model with strict prompt policy
- Safety layer: emergency keyword detection, uncertainty fallback, clinical escalation messaging
- API layer: FastAPI endpoints for backend integration

## 4. Directory Plan
- `data/raw/`: source documents and curated kidney content
- `data/processed/`: chunks, index files, train/val/test artifacts
- `src/build_index.py`: builds retrieval index
- `src/llm_engine.py`: retrieval + generation + safety pipeline
- `src/api.py`: service endpoints (`/health`, `/ask`)
- `src/prepare_dataset.py`: transforms QA data for training
- `src/fine_tune.py`: optional LoRA/SFT training path

## 5. Execution Phases

## Phase A: Bootstrap (Day 1)
- Set requirements and project scripts
- Add knowledge base seed content
- Build index generation script
- Stand up local API with one ask endpoint

Exit: local query returns grounded answer with sources.

## Phase B: Safety and Integration (Day 2-3)
- Add emergency/intense-risk keyword gate
- Add uncertainty fallback message
- Add structured response schema for backend consumption

Exit: API response includes `answer`, `sources`, `risk_flags`, `disclaimer`.

## Phase C: Data and Evaluation (Week 1)
- Add QA validation set
- Add retrieval quality checks
- Add response quality rubric (factuality, relevance, safety)

Exit: baseline scorecard available.

## Phase D: Fine-Tuning Upgrade (Week 2+)
- Prepare training JSONL
- Run parameter-efficient tuning
- Compare tuned vs baseline on same evaluation set

Exit: adopt tuned model only if it improves safety and factuality.

## 6. MVP API Contract
`POST /ask`
Request:
- `question` string
- `patient_context` optional object

Response:
- `answer` string
- `sources` array
- `risk_flags` array
- `confidence_note` string
- `disclaimer` string

## 7. Safety Rules
- Never present output as final diagnosis
- Escalate severe symptom patterns immediately
- Recommend clinical testing/consultation for persistent symptoms
- Keep responses concise, grounded, and source-linked

## 8. Success Metrics
- Retrieval relevance at top-k
- Groundedness rate (answer supported by retrieved chunks)
- Unsafe-response rate
- Latency target per question

## 9. Immediate Build Scope Implemented Now
- Combined outline (this file)
- Runnable local LLM service scaffold under KDEDS_LLM
- Retrieval index build script
- Inference endpoint with safety guardrails
- Fine-tuning starter scripts for later expansion
