from __future__ import annotations

from dataclasses import dataclass

from backend.agents.base import BaseAgent
from backend.memory.document_store import DocumentStore
from backend.memory.vector_store import SimpleVectorStore
from backend.prompts import RESEARCH_PROMPT
from backend.services.web_search import WebSearchService
from backend.utils.text import normalize_whitespace
from backend.utils.tracing import append_trace


@dataclass
class ResearchAgent(BaseAgent):
    document_store: DocumentStore
    vector_store: SimpleVectorStore
    web_search_service: WebSearchService

    def run(self, state: dict) -> dict:
        documents = self.document_store.load_documents()
        web_results = self.web_search_service.search(state["query"], max_results=3)
        evidence_documents = documents + web_results
        indexed_count = self.vector_store.index_documents(evidence_documents)
        matches = self.vector_store.search(state["query"])
        relevant_matches = [
            item for item in matches if item.get("overlap_count", 0) >= 2 or item.get("score", 99.0) <= 1.15
        ]
        matches = relevant_matches[: self.vector_store.top_k]

        evidence_blocks = [item["content"] for item in matches]
        source_labels = [item["source"] for item in matches]
        if not matches:
            research_summary = (
                f"No sufficiently relevant evidence was found for '{state['query']}' in the current local corpus. "
                "Upload topic-specific papers or enable live web search for better grounding."
            )
            traces = append_trace(
                state,
                agent=self.name,
                summary="Retriever did not find strong topic matches in the local corpus.",
                output_preview=research_summary,
            )
            return {
                "raw_documents": [],
                "evidence_items": [],
                "retrieved_context": research_summary,
                "citations": [],
                "web_results": web_results,
                "agent_traces": traces,
            }
        research_summary = self.llm_client.generate(
            RESEARCH_PROMPT.format(
                query=state["query"],
                evidence="\n\n".join(evidence_blocks) or "No local evidence found.",
            )
        )
        traces = append_trace(
            state,
            agent=self.name,
            summary=f"Indexed {indexed_count} chunks from local documents and web evidence, then retrieved {len(matches)} relevant passages.",
            output_preview=research_summary,
        )
        return {
            "raw_documents": evidence_blocks,
            "evidence_items": matches,
            "retrieved_context": research_summary,
            "citations": source_labels,
            "web_results": web_results,
            "agent_traces": traces,
        }
