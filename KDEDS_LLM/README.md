# KDEDS_LLM

Kidney-domain LLM service for early detection decision support.

## What this module includes
- Verified knowledge base (`data/kb/`): paraphrased passages, each citing a registered source (`sources.json`)
- Cited, extractive answers by default; optional generator guarded against hallucinated numbers
- Emergency-symptom short-circuit and "no verified source" refusal
- FastAPI service, tests, LoRA fine-tuning starter (dataset built from the KB)

## Quick start
Python 3.10-3.13 (tested on 3.12).

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m src.build_index                                # validates KB and sources
uvicorn src.api:app --port 8010
curl -X POST localhost:8010/ask -H "Content-Type: application/json" -d '{"question":"What eGFR suggests kidney disease?"}'
```

Tests: `pip install -r requirements-dev.txt && pytest`

## Endpoints
- `GET /health`, `GET /sources`, `POST /ask` (see root README for the response shape)

## Adding knowledge
1. Open the source page, then add it to `data/kb/sources.json` (https URL, date retrieved).
2. Add a short paraphrased passage to `data/kb/entries.json` citing that source id, with a `locator` (recommendation number) where one exists. One source per passage; never mix claims from two pages.
3. `python -m src.build_index` fails on unknown sources, duplicates or uncited sources. Run `pytest`.

## Optional generation / fine-tuning
`pip install -r requirements-gen.txt`, set `USE_GENERATION=true` (model downloads from Hugging Face on first start). Generated text is only used if every `[n]` is valid and it adds no numbers beyond the cited passages; otherwise the extractive answer is returned. `python -m src.prepare_dataset` then `python -m src.fine_tune` builds a LoRA adapter.

## Notes
- Decision support only, not a diagnosis. Sources are US/international guidance; BP and diet numbers differ between NIDDK/NKDEP and KDIGO and both are shown.
- Re-check source pages periodically; guidance changes (`retrieved` dates are recorded).
- Not tested here: real model downloads (Hugging Face was unreachable in the build sandbox). The generation and LoRA code was checked against the installed torch 2.15, transformers 5.24, peft 0.22 using tiny offline models.
