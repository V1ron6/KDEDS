import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")


def _path(env_name: str, default: str) -> Path:
    value = Path(os.getenv(env_name, default))
    return value if value.is_absolute() else BASE_DIR / value


def _bool(env_name: str, default: bool) -> bool:
    return os.getenv(env_name, str(default)).strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    kb_dir: Path = _path("KB_DIR", "data/kb")
    top_k: int = int(os.getenv("TOP_K", "3"))
    # Minimum cosine similarity for an entry to count as relevant.
    min_score: float = float(os.getenv("MIN_SCORE", "0.12"))
    # Optional abstractive summary on top of the cited passages (needs requirements-gen.txt).
    use_generation: bool = _bool("USE_GENERATION", False)
    model_name: str = os.getenv("MODEL_NAME", "google/flan-t5-base")
    max_new_tokens: int = int(os.getenv("MAX_NEW_TOKENS", "160"))


settings = Settings()
