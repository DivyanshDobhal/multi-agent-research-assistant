from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path


class HistoryService:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.path.write_text("[]", encoding="utf-8")

    def append(self, item: dict) -> None:
        history = self.list_items(limit=None)
        history.insert(0, item)
        self.path.write_text(json.dumps(history[:100], indent=2), encoding="utf-8")

    def list_items(self, limit: int | None = 20) -> list[dict]:
        if not self.path.exists():
            return []
        raw = json.loads(self.path.read_text(encoding="utf-8") or "[]")
        items = []
        for item in raw:
            entry = dict(item)
            if "created_at" not in entry:
                entry["created_at"] = datetime.utcnow().isoformat()
            items.append(entry)
        return items if limit is None else items[:limit]
