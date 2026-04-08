from __future__ import annotations


def build_reference_list(citations: list[str]) -> str:
    unique = []
    seen = set()
    for citation in citations:
        if citation not in seen:
            unique.append(citation)
            seen.add(citation)
    return "\n".join(f"- {citation}" for citation in unique)

