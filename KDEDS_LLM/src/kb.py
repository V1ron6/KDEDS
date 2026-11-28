"""Verified knowledge base: every passage must cite a registered source."""
import json
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse


class KnowledgeBaseError(ValueError):
    pass


@dataclass(frozen=True)
class Source:
    id: str
    title: str
    publisher: str
    url: str
    retrieved: str


@dataclass(frozen=True)
class Entry:
    id: str
    topic: str
    question: str
    text: str
    source: str
    locator: str = ""


@dataclass(frozen=True)
class KnowledgeBase:
    sources: dict[str, Source]
    entries: list[Entry]


def load_kb(kb_dir: Path) -> KnowledgeBase:
    kb_dir = Path(kb_dir)
    try:
        raw_sources = json.loads((kb_dir / "sources.json").read_text(encoding="utf-8"))
        raw_entries = json.loads((kb_dir / "entries.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise KnowledgeBaseError(f"Cannot read knowledge base in {kb_dir}: {exc}") from exc

    sources: dict[str, Source] = {}
    for item in raw_sources:
        source = Source(**item)
        if source.id in sources:
            raise KnowledgeBaseError(f"Duplicate source id: {source.id}")
        parsed = urlparse(source.url)
        if parsed.scheme != "https" or not parsed.netloc:
            raise KnowledgeBaseError(f"Source {source.id} needs an https URL")
        sources[source.id] = source

    entries: list[Entry] = []
    seen: set[str] = set()
    for item in raw_entries:
        entry = Entry(**item)
        if entry.id in seen:
            raise KnowledgeBaseError(f"Duplicate entry id: {entry.id}")
        seen.add(entry.id)
        if entry.source not in sources:
            raise KnowledgeBaseError(f"Entry {entry.id} cites unknown source '{entry.source}'")
        if len(entry.text.strip()) < 40 or not entry.question.strip():
            raise KnowledgeBaseError(f"Entry {entry.id} has empty or too-short content")
        entries.append(entry)

    if not entries:
        raise KnowledgeBaseError("Knowledge base has no entries")
    unused = set(sources) - {e.source for e in entries}
    if unused:
        raise KnowledgeBaseError(f"Sources never cited: {sorted(unused)}")
    return KnowledgeBase(sources=sources, entries=entries)
