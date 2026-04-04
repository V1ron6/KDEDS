import pickle
import re
from dataclasses import dataclass

import numpy as np
from transformers import pipeline

from src.config import settings


DISCLAIMER = (
    "This response is educational decision support and not a diagnosis. "
    "Please consult a licensed clinician for medical decisions."
)

EMERGENCY_KEYWORDS = {
    "chest pain",
    "cannot breathe",
    "shortness of breath",
    "blood in urine",
    "confusion",
    "fainting",
    "seizure",
}


@dataclass
class AnswerResult:
    answer: str
    sources: list[str]
    risk_flags: list[str]
    confidence_note: str
    disclaimer: str


class KidneyLLMEngine:
    def __init__(self) -> None:
        with open(settings.index_path, "rb") as file:
            self.index_data = pickle.load(file)

        self.generator = pipeline(
            task="text2text-generation",
            model=settings.model_name,
        )

    def _retrieve(self, question: str) -> list[str]:
        vectorizer = self.index_data["vectorizer"]
        matrix = self.index_data["matrix"]
        chunks = self.index_data["chunks"]

        query_vec = vectorizer.transform([question])
        similarities = (matrix @ query_vec.T).toarray().ravel()
        top_indices = np.argsort(similarities)[::-1][: settings.top_k]
        return [chunks[i] for i in top_indices if similarities[i] > 0]

    def _risk_flags(self, question: str) -> list[str]:
        lowered = question.lower()
        flags: list[str] = []
        for keyword in EMERGENCY_KEYWORDS:
            if keyword in lowered:
                flags.append(f"emergency_keyword:{keyword}")
        return flags

    def ask(self, question: str, patient_context: dict | None = None) -> AnswerResult:
        question = re.sub(r"\s+", " ", question).strip()
        patient_context = patient_context or {}

        flags = self._risk_flags(question)
        retrieved = self._retrieve(question)

        if flags:
            escalation = (
                "Your question includes potentially urgent symptoms. "
                "Seek emergency care immediately or contact local emergency services."
            )
            return AnswerResult(
                answer=escalation,
                sources=retrieved,
                risk_flags=flags,
                confidence_note="High-risk wording detected.",
                disclaimer=DISCLAIMER,
            )

        context_text = "\n\n".join(retrieved) if retrieved else "No supporting context was retrieved."
        prompt = (
            "You are a kidney health assistant for early detection support. "
            "Answer briefly, use only the context, avoid diagnosis, and suggest clinician follow-up when needed.\n\n"
            f"Patient context: {patient_context}\n"
            f"Question: {question}\n"
            f"Context: {context_text}\n"
            "Answer:"
        )

        output = self.generator(
            prompt,
            max_new_tokens=settings.max_new_tokens,
            do_sample=False if settings.temperature <= 0 else True,
            temperature=settings.temperature,
        )[0]["generated_text"].strip()

        if not retrieved:
            confidence = "Low confidence: no relevant context found."
        else:
            confidence = "Moderate confidence: response grounded in retrieved context."

        return AnswerResult(
            answer=output,
            sources=retrieved,
            risk_flags=flags,
            confidence_note=confidence,
            disclaimer=DISCLAIMER,
        )
