from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List, Dict

from backend.utils.text import first_nonempty_line, normalize_whitespace


@dataclass
class DocumentStore:
    data_dir: Path

    def load_documents(self) -> List[Dict[str, str]]:
        if not self.data_dir.exists():
            return self._default_documents()

        candidate_files = sorted(
            [path for path in self.data_dir.rglob("*") if path.is_file() and path.suffix.lower() in {".txt", ".md"}]
        )
        documents: List[Dict[str, str]] = []
        for path in candidate_files:
            relative_path = path.relative_to(self.data_dir)
            content = normalize_whitespace(path.read_text(encoding="utf-8", errors="ignore"))
            documents.append(
                {
                    "source": str(relative_path),
                    "title": first_nonempty_line(content) or path.stem.replace("_", " ").title(),
                    "content": content,
                    "type": "local",
                }
            )

        return documents or self._default_documents()

    def _default_documents(self) -> List[Dict[str, str]]:
        return [
            {
                "source": "sample_ai_jobs_india_report.txt",
                "title": "Sample AI Jobs India Report",
                "content": (
                    "AI adoption in India is accelerating across services, healthcare, finance, "
                    "and public sector modernization. Common workforce effects include productivity "
                    "gains, role redesign, and rising demand for digital and analytical skills."
                ),
                "type": "local",
            },
            {
                "source": "sample_future_of_work_notes.txt",
                "title": "Sample Future of Work Notes",
                "content": (
                    "Automation tends to affect repetitive tasks first, while new jobs emerge around "
                    "AI operations, compliance, data curation, model oversight, and human-in-the-loop systems."
                ),
                "type": "local",
            },
            {
                "source": "sample_policy_brief.txt",
                "title": "Sample Policy Brief",
                "content": (
                    "Reskilling, vocational education, and sector-specific policy support are key to "
                    "reducing displacement risk and improving long-term employment outcomes."
                ),
                "type": "local",
            },
        ]
