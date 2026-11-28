"""Retrieval-grounded kidney assistant.

Default mode is extractive: the answer is assembled from verified, cited passages only,
so it cannot invent facts. An optional generator may rewrite those passages in plain
language, but its output is rejected unless it stays inside the cited material.
"""
import re
from dataclasses import dataclass, field
from typing import Any, Protocol

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from src.config import Settings, settings as default_settings
from src.kb import Entry, KnowledgeBase, load_kb

DISCLAIMER = (
    "This is educational decision support, not a diagnosis. "
    "Please consult a licensed clinician for medical decisions."
)

EMERGENCY_PATTERNS = {
    "chest pain": r"\bchest (pain|pressure|tightness)\b",
    "breathing difficulty": r"\b(shortness of breath|short of breath|trouble breathing|difficulty breathing|can(?:no|')?t breathe|cannot breathe)\b",
    "seizure": r"\b(seizure|seizures|convulsion|convulsions)\b",
    "fainting": r"\b(faint|fainted|fainting|passed out|unconscious)\b",
    "confusion": r"\b(confusion|confused|disoriented)\b",
    "no urine": r"\b(no urine|not (?:passing|producing) (?:any )?urine|stopped (?:peeing|urinating))\b",
}
PROMPT_CARE_PATTERNS = {
    "blood in urine": r"\b(blood in (?:my |the )?urine|bloody urine)\b",
    "reduced urine": r"\b(little urine|reduced urine|much less urine|urinating (?:much )?less)\b",
}

_NUMBER = re.compile(r"\d+(?:[.,]\d+)?")
_CITATION = re.compile(r"\[(\d+)\]")
OUT_OF_SCOPE_MESSAGE = (
    "I could not find a verified source in my knowledge base that answers this. "
    "Please ask a clinician or check the NIDDK, CDC, National Kidney Foundation or KDIGO websites."
)


CONTEXT_WEIGHT = 0.5
MIN_QUESTION_SCORE = 0.05  # context alone must never make an unrelated question look answerable

# Lay terms -> vocabulary used by the sources (the TF-IDF index is purely lexical).
SYNONYMS = {
    r"\b(ibuprofen|naproxen|aspirin|diclofenac|painkillers?|pain killers?|advil|motrin|aleve)\b": "NSAID nephrotoxic medicines",
    r"\b(cure|curable|curing|reversible|reverse|reversed|heal)\b": "reversed early detection protect kidneys",
    r"\b(bp|hypertension)\b": "blood pressure",
    r"\b(pee|peeing|urinate|urinating)\b": "urine urination",
    r"\b(sugar|diabetic)\b": "diabetes glycemic A1C",
    r"\b(salt|food|foods|eat|eating)\b": "diet sodium protein dietitian",
    r"\b(exercise|workout|walking)\b": "physical activity",
    r"\b(screen|screening|checkup|check-up)\b": "tested testing eGFR UACR",
    r"\b(dialysis|transplant)\b": "kidney failure dialysis transplant",
}


def _expand(question: str) -> str:
    lowered = question.lower()
    extra = [terms for pattern, terms in SYNONYMS.items() if re.search(pattern, lowered)]
    return f"{question} {' '.join(extra)}" if extra else question


class TextGenerator(Protocol):
    def __call__(self, prompt: str, max_new_tokens: int) -> str: ...


@dataclass
class Citation:
    n: int
    entry_id: str
    source_id: str
    title: str
    publisher: str
    url: str
    locator: str
    topic: str
    passage: str
    score: float


@dataclass
class AnswerResult:
    answer: str
    mode: str
    sources: list[Citation]
    risk_flags: list[str]
    confidence_note: str
    disclaimer: str = DISCLAIMER
    meta: dict[str, Any] = field(default_factory=dict)


def _context_terms(patient_context: dict | None) -> str:
    """Turn structured patient context into extra retrieval keywords (never into free prompt text)."""
    if not isinstance(patient_context, dict):
        return ""
    terms: list[str] = []
    for key in ("history", "symptoms"):
        value = patient_context.get(key)
        if isinstance(value, list):
            terms.extend(str(v).replace("_", " ") for v in value[:10])
    labs = patient_context.get("labs")
    if isinstance(labs, dict):
        if labs.get("egfr") is not None:
            terms.append("eGFR GFR")
        if labs.get("uacr") is not None:
            terms.append("uACR albumin")
    return " ".join(terms)[:300]


class KidneyLLMEngine:
    def __init__(
        self,
        kb: KnowledgeBase | None = None,
        generator: TextGenerator | None = None,
        config: Settings | None = None,
    ) -> None:
        self.config = config or default_settings
        self.kb = kb or load_kb(self.config.kb_dir)
        self.generator = generator
        self._vectorizer = TfidfVectorizer(
            stop_words="english", ngram_range=(1, 2), sublinear_tf=True
        )
        docs = [f"{e.topic}. {e.question} {e.text}" for e in self.kb.entries]
        self._matrix = self._vectorizer.fit_transform(docs)

    # ---- safety -------------------------------------------------------------
    @staticmethod
    def risk_flags(question: str) -> list[str]:
        lowered = question.lower()
        flags = [f"emergency:{name}" for name, pat in EMERGENCY_PATTERNS.items() if re.search(pat, lowered)]
        flags += [f"prompt_care:{name}" for name, pat in PROMPT_CARE_PATTERNS.items() if re.search(pat, lowered)]
        return flags

    # ---- retrieval ----------------------------------------------------------
    def retrieve(self, question: str, patient_context: dict | None = None) -> list[tuple[Entry, float]]:
        """Rank entries by question similarity; patient context only adds a smaller boost."""
        q_scores = self._similarity(_expand(question))
        context = _context_terms(patient_context)
        c_scores = self._similarity(context) if context else np.zeros_like(q_scores)
        scores = q_scores + CONTEXT_WEIGHT * c_scores
        order = np.argsort(scores)[::-1][: self.config.top_k]
        return [
            (self.kb.entries[i], float(scores[i]))
            for i in order
            if q_scores[i] >= MIN_QUESTION_SCORE and scores[i] >= self.config.min_score
        ]

    def _similarity(self, text: str) -> np.ndarray:
        return (self._matrix @ self._vectorizer.transform([text]).T).toarray().ravel()

    def _citations(self, hits: list[tuple[Entry, float]]) -> list[Citation]:
        citations = []
        for n, (entry, score) in enumerate(hits, start=1):
            src = self.kb.sources[entry.source]
            citations.append(
                Citation(
                    n=n, entry_id=entry.id, source_id=src.id, title=src.title, publisher=src.publisher,
                    url=src.url, locator=entry.locator, topic=entry.topic, passage=entry.text,
                    score=round(score, 3),
                )
            )
        return citations

    # ---- answering ----------------------------------------------------------
    @staticmethod
    def _extractive(citations: list[Citation]) -> str:
        return "\n".join(f"- {c.passage} [{c.n}]" for c in citations)

    @staticmethod
    def _grounded(output: str, citations: list[Citation]) -> bool:
        """Accept generated text only if it cites valid sources and adds no new numbers."""
        cited = {int(n) for n in _CITATION.findall(output)}
        if not cited or not cited <= {c.n for c in citations}:
            return False
        allowed = set(_NUMBER.findall(" ".join(c.passage for c in citations)))
        stripped = _CITATION.sub("", output)
        return set(_NUMBER.findall(stripped)) <= allowed

    def _generate(self, question: str, citations: list[Citation]) -> str | None:
        if self.generator is None:
            return None
        passages = "\n".join(f"[{c.n}] {c.passage}" for c in citations)
        prompt = (
            "Summarise the passages below in plain language to answer the question. "
            "Use only the passages, do not add numbers or advice that are not in them, "
            "and cite passages like [1] after each statement.\n\n"
            f"Passages:\n{passages}\n\nQuestion: {question}\nAnswer:"
        )
        try:
            output = self.generator(prompt, self.config.max_new_tokens).strip()
        except Exception:  # generator failure must never break a safe extractive answer
            return None
        return output if output and self._grounded(output, citations) else None

    def ask(self, question: str, patient_context: dict | None = None) -> AnswerResult:
        question = re.sub(r"\s+", " ", question).strip()
        flags = self.risk_flags(question)
        citations = self._citations(self.retrieve(question, patient_context))

        if any(f.startswith("emergency:") for f in flags):
            return AnswerResult(
                answer=(
                    "Your message mentions symptoms that can be urgent. Seek emergency care now "
                    "or contact your local emergency number; do not wait for an online answer."
                ),
                mode="safety",
                sources=[],
                risk_flags=flags,
                confidence_note="Safety rule triggered; no medical claim is made from the knowledge base.",
            )

        if not citations:
            return AnswerResult(
                answer=OUT_OF_SCOPE_MESSAGE, mode="no_source", sources=[], risk_flags=flags,
                confidence_note="No sufficiently relevant verified source found.",
            )

        prefix = ""
        if any(f.startswith("prompt_care:") for f in flags):
            prefix = "Blood in the urine or sharply reduced urine should be assessed promptly by a clinician.\n\n"

        generated = self._generate(question, citations)
        mode = "generated" if generated else "extractive"
        body = generated or self._extractive(citations)
        top = citations[0].score
        relevance = "high" if top >= 0.35 else "moderate" if top >= 0.2 else "low"
        return AnswerResult(
            answer=prefix + body,
            mode=mode,
            sources=citations,
            risk_flags=flags,
            confidence_note=(
                f"Retrieval relevance: {relevance}. Passages are paraphrased from the cited sources; "
                "this is not a measure of medical certainty."
            ),
        )


def build_transformers_generator(model_name: str) -> TextGenerator:
    """Load a seq2seq model lazily. Requires `pip install -r requirements-gen.txt`."""
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForSeq2SeqLM.from_pretrained(model_name)

    def generate(prompt: str, max_new_tokens: int) -> str:
        inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=1024)
        output_ids = model.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=False, num_beams=2)
        return tokenizer.decode(output_ids[0], skip_special_tokens=True)

    return generate
