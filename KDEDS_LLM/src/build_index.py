import os
import pickle
import re
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer

from src.config import settings


def read_text(path: str) -> str:
    with open(path, "r", encoding="utf-8") as file:
        return file.read()


def collect_raw_documents() -> list[str]:
    raw_dir = Path(settings.kb_data_dir)
    if not raw_dir.exists():
        return [read_text(settings.kb_input_path)]

    supported_ext = {".md", ".txt"}
    collected: list[str] = []
    for file_path in raw_dir.glob("**/*"):
        if file_path.is_file() and file_path.suffix.lower() in supported_ext:
            collected.append(read_text(str(file_path)))

    if not collected:
        collected.append(read_text(settings.kb_input_path))
    return collected


def chunk_text(text: str, chunk_size: int = 600, overlap: int = 120) -> list[str]:
    cleaned = re.sub(r"\s+", " ", text).strip()
    chunks: list[str] = []
    start = 0
    while start < len(cleaned):
        end = min(start + chunk_size, len(cleaned))
        chunks.append(cleaned[start:end])
        if end == len(cleaned):
            break
        start = end - overlap
    return chunks


def build_index() -> str:
    docs = collect_raw_documents()
    chunks: list[str] = []
    for doc in docs:
        chunks.extend(chunk_text(doc))

    vectorizer = TfidfVectorizer(stop_words="english")
    matrix = vectorizer.fit_transform(chunks)

    index_data = {
        "chunks": chunks,
        "vectorizer": vectorizer,
        "matrix": matrix,
    }

    output_path = Path(settings.index_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "wb") as file:
        pickle.dump(index_data, file)

    return str(output_path)


if __name__ == "__main__":
    saved = build_index()
    print(f"Index saved to: {saved}")
