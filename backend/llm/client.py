from __future__ import annotations

from dataclasses import dataclass
import logging

from openai import OpenAI

from backend.config import Settings
from backend.utils.text import normalize_whitespace, split_sentences


logger = logging.getLogger(__name__)
GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"


@dataclass
class LLMClient:
    settings: Settings

    def generate(self, system_prompt: str) -> str:
        api_key = self.settings.gemini_api_key or self.settings.openai_api_key
        if api_key:
            try:
                client = OpenAI(
                    api_key=api_key,
                    base_url=GEMINI_BASE_URL,
                )
                response = client.chat.completions.create(
                    model=self.settings.gemini_model,
                    messages=[{"role": "user", "content": system_prompt}],
                    temperature=0.2,
                )
                return response.choices[0].message.content or ""
            except Exception as exc:
                logger.warning("Falling back to offline synthesis because Gemini generation failed: %s", exc)
        return self._offline_generate(system_prompt)

    def _offline_generate(self, system_prompt: str) -> str:
        query = self._extract_section(system_prompt, "User query:", ["Evidence:", "Research summary:", "Mode:", "Insights:"])
        query = query or "the requested topic"

        if "You are the Research Agent" in system_prompt:
            evidence = self._extract_section(system_prompt, "Evidence:", [])
            sentences = self._select_sentences(evidence, limit=4)
            bullets = "\n".join(f"- {sentence}" for sentence in sentences[:4])
            return bullets or f"- Retrieved evidence for {query} was limited."

        if "You are the Analyst Agent" in system_prompt:
            summary = self._extract_section(system_prompt, "Research summary:", [])
            insights = self._build_insights(summary)
            return "\n".join(f"- {insight}" for insight in insights)

        if "You are the Writer Agent" in system_prompt:
            mode = self._extract_section(system_prompt, "Mode:", ["Insights:", "Research summary:"]).lower()
            insights = self._extract_section(system_prompt, "Insights:", ["Research summary:"])
            research_summary = self._extract_section(system_prompt, "Research summary:", [])
            return self._compose_report(query, mode or "detailed", insights, research_summary)

        if "You are the Reviewer Agent" in system_prompt:
            draft_report = self._extract_section(system_prompt, "Draft report:", [])
            return self._review_report(draft_report)

        if "You are the Fact-Check Agent" in system_prompt:
            reviewed_report = self._extract_section(system_prompt, "Reviewed report:", ["Evidence:", "Sources:"])
            evidence = self._extract_section(system_prompt, "Evidence:", ["Sources:"])
            sources = self._extract_section(system_prompt, "Sources:", [])
            return self._fact_check(reviewed_report, evidence, sources)

        return "Offline synthesis completed."

    def _compose_report(self, query: str, mode: str, insights_text: str, summary_text: str) -> str:
        insights = self._normalize_bullets(insights_text)
        summary_sentences = self._select_sentences(summary_text, limit=6)

        intro_basis = summary_sentences[0] if summary_sentences else f"The retrieved evidence for {query} highlights several important themes."
        analysis_basis = " ".join(summary_sentences[1:4]) if len(summary_sentences) > 1 else intro_basis
        conclusion_basis = summary_sentences[-1] if summary_sentences else f"Overall, the available evidence suggests that {query.lower()} requires careful evaluation."

        detail_prefix = "This report offers a detailed overview." if mode == "detailed" else "This report offers a concise overview."
        findings = insights[:5] if mode == "detailed" else insights[:3]

        return (
            f"Title: {query}\n\n"
            "1. Introduction\n"
            f"{detail_prefix} {intro_basis}\n\n"
            "2. Key Findings\n"
            + "\n".join(f"- {item}" for item in findings)
            + "\n\n"
            "3. Analysis\n"
            f"{analysis_basis}\n\n"
            "4. Conclusion\n"
            f"{conclusion_basis}"
        )

    def _review_report(self, draft_report: str) -> str:
        cleaned_lines = []
        for line in draft_report.splitlines():
            cleaned_lines.append(" ".join(line.split()))
        cleaned = "\n".join(cleaned_lines).strip()
        cleaned = cleaned.replace("This report offers a detailed overview. Research summary for", "This report offers a detailed overview. The retrieved evidence for")
        cleaned = cleaned.replace("This report offers a concise overview. Research summary for", "This report offers a concise overview. The retrieved evidence for")
        return cleaned.replace(" .", ".")

    def _fact_check(self, reviewed_report: str, evidence: str, sources: str) -> str:
        evidence_sentences = self._select_sentences(evidence, limit=2)
        note = "Fact-check note: This offline synthesis is grounded in the retrieved local evidence."
        if evidence_sentences:
            note += f" Supporting evidence includes: {' '.join(evidence_sentences)}"
        if sources.strip():
            note += " Claims that need precise statistics or dates should still be verified against the cited source documents."
        return f"{reviewed_report.strip()}\n\n{note}"

    def _build_insights(self, summary: str) -> list[str]:
        sentences = self._select_sentences(summary, limit=6)
        insights = []
        for sentence in sentences:
            insight = sentence
            if not insight.lower().startswith(("the ", "this ", "these ")):
                insight = insight[0].upper() + insight[1:]
            insights.append(insight.rstrip("."))
        return insights or ["The retrieved evidence was limited, so further ingestion would improve the report."]

    def _select_sentences(self, text: str, limit: int = 4) -> list[str]:
        sentences = []
        seen = set()
        for sentence in split_sentences(text):
            cleaned = self._clean_sentence(sentence)
            key = cleaned.lower()
            if len(cleaned) < 40 or key in seen:
                continue
            if key.startswith(("title:", "authors:", "year:", "source:")):
                continue
            sentences.append(cleaned)
            seen.add(key)
            if len(sentences) >= limit:
                break
        return sentences

    def _extract_section(self, text: str, start_marker: str, end_markers: list[str]) -> str:
        if start_marker not in text:
            return ""
        section = text.split(start_marker, 1)[1]
        for marker in end_markers:
            if marker in section:
                section = section.split(marker, 1)[0]
        return section.strip()

    def _clean_sentence(self, text: str) -> str:
        cleaned = normalize_whitespace(text)
        for prefix in ("Abstract:", "Key Findings:", "Implications:", "Research summary for"):
            if cleaned.startswith(prefix):
                cleaned = cleaned.split(":", 1)[-1].strip()
        cleaned = cleaned.replace(" - ", " ")
        return cleaned

    def _normalize_bullets(self, text: str) -> list[str]:
        items = []
        for raw_line in text.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            if line.startswith("-"):
                line = line[1:].strip()
            items.append(line.rstrip(".") + ".")
        return items
