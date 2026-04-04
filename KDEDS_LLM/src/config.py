import os
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    model_name: str = os.getenv("MODEL_NAME", "google/flan-t5-small")
    kb_input_path: str = os.getenv("KB_INPUT_PATH", "data/raw/kidney_basics.md")
    kb_data_dir: str = os.getenv("KB_DATA_DIR", "data/raw")
    index_path: str = os.getenv("INDEX_PATH", "data/processed/kidney_index.pkl")
    top_k: int = int(os.getenv("TOP_K", "3"))
    max_new_tokens: int = int(os.getenv("MAX_NEW_TOKENS", "180"))
    temperature: float = float(os.getenv("TEMPERATURE", "0.2"))


settings = Settings()
