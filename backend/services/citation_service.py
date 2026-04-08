from __future__ import annotations

from backend.utils.text import normalize_whitespace, split_sentences


class CitationService:
    def build_grounded_sections(self, report_text: str, evidence_items: list[dict]) -> list[dict]:
        sections = self._parse_sections(report_text)
        grounded = []
        for section in sections:
            citations = self._find_citations(section["content"], evidence_items)
            grounded.append(
                {
                    "title": section["title"],
                    "content": section["content"],
                    "citations": citations,
                }
            )
        return grounded

    def _parse_sections(self, report_text: str) -> list[dict]:
        sections = []
        current_title = "Overview"
        current_lines = []
        for line in report_text.splitlines():
            stripped = line.strip()
            if stripped and stripped[0].isdigit() and ". " in stripped:
                if current_lines:
                    sections.append(
                        {"title": current_title, "content": normalize_whitespace("\n".join(current_lines))}
                    )
                    current_lines = []
                current_title = stripped
            elif stripped != "References":
                current_lines.append(line)

        if current_lines:
            sections.append({"title": current_title, "content": normalize_whitespace("\n".join(current_lines))})
        return [section for section in sections if section["content"]]

    def _find_citations(self, section_content: str, evidence_items: list[dict]) -> list[dict]:
        query_terms = set(word.lower() for word in section_content.split() if len(word) > 4)
        ranked = []
        for item in evidence_items:
            content = item.get("content", "")
            source_terms = set(word.lower() for word in content.split() if len(word) > 4)
            score = len(query_terms.intersection(source_terms))
            ranked.append((score, item))
        ranked.sort(key=lambda pair: pair[0], reverse=True)

        citations = []
        for score, item in ranked[:3]:
            if score <= 0:
                continue
            excerpt = split_sentences(item.get("content", ""))[:1]
            citations.append(
                {
                    "source": item.get("source", "unknown"),
                    "excerpt": normalize_whitespace(" ".join(excerpt))[:240],
                }
            )
        return citations
