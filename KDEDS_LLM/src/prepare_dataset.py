"""Build fine-tuning data from the verified knowledge base (answers carry their citation)."""
import json
from pathlib import Path

from src.config import BASE_DIR, settings
from src.kb import load_kb

SYSTEM_PROMPT = (
    "You are a kidney-health support assistant. Give educational information only, "
    "never diagnose, cite your source, and advise clinician follow-up."
)


def build_dataset(output_path: Path) -> int:
    kb = load_kb(settings.kb_dir)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as file:
        for entry in kb.entries:
            src = kb.sources[entry.source]
            answer = f"{entry.text} (Source: {src.publisher}, {src.title})"
            sample = {
                "text": (
                    f"<system>{SYSTEM_PROMPT}</system>\n"
                    f"<user>{entry.question}</user>\n"
                    f"<assistant>{answer}</assistant>"
                )
            }
            file.write(json.dumps(sample, ensure_ascii=True) + "\n")
    return len(kb.entries)


if __name__ == "__main__":
    out = BASE_DIR / "data" / "processed" / "train.jsonl"
    print(f"Wrote {build_dataset(out)} samples to {out}")
