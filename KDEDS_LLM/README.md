# KDEDS_LLM

Kidney-domain LLM service for early detection decision support.

## What this module includes
- Combined execution outline from all existing drafts
- Retrieval + generation pipeline (MVP)
- FastAPI service for backend integration
- Safety guardrails and medical disclaimer behavior
- Fine-tuning starter scripts for future upgrades

## Quick start (Windows PowerShell)
Requires Python `3.10-3.12` (Python 3.14 is not supported by PyTorch yet).

1. Create and activate virtual environment:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Build the retrieval index:

```powershell
python -m src.build_index
```

4. Start API:

```powershell
uvicorn src.api:app --reload --port 8010
```

5. Test query:

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8010/ask -ContentType "application/json" -Body '{"question":"What are early signs of CKD?"}'
```

## Endpoints
- `GET /health`
- `POST /ask`

## Notes
- This service is decision support only.
- Responses include a disclaimer and can return escalation guidance.
- For production, replace the seed knowledge base with validated medical sources.
