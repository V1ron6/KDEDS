"""Validate the knowledge base (no pickled index: TF-IDF is rebuilt in memory at startup)."""
from collections import Counter

from src.config import settings
from src.kb import load_kb


def main() -> None:
    kb = load_kb(settings.kb_dir)
    per_source = Counter(entry.source for entry in kb.entries)
    print(f"OK: {len(kb.entries)} entries, {len(kb.sources)} sources")
    for source_id, count in sorted(per_source.items()):
        print(f"  {source_id}: {count} entries")


if __name__ == "__main__":
    main()
