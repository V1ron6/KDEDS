import json
from pathlib import Path


SYSTEM_PROMPT = (
    "You are a kidney-disease support assistant. Provide educational guidance only, "
    "avoid diagnosis, and advise clinician follow-up for persistent symptoms."
)


def convert_qa_to_jsonl(input_path: str, output_path: str) -> None:
    input_file = Path(input_path)
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    # Expected input format: JSON array of objects with keys: question, answer
    qa_items = json.loads(input_file.read_text(encoding="utf-8"))

    with output_file.open("w", encoding="utf-8") as file:
        for item in qa_items:
            sample = {
                "text": (
                    f"<system>{SYSTEM_PROMPT}</system>\n"
                    f"<user>{item['question']}</user>\n"
                    f"<assistant>{item['answer']}</assistant>"
                )
            }
            file.write(json.dumps(sample, ensure_ascii=True) + "\n")


if __name__ == "__main__":
    convert_qa_to_jsonl(
        "data/raw/kidney_qa.json",
        "data/processed/train.jsonl",
    )
    print("Prepared data/processed/train.jsonl")
