from __future__ import annotations

from langgraph.graph import END, START, StateGraph

from backend.agents import (
    AnalystAgent,
    FactCheckerAgent,
    ResearchAgent,
    ReviewerAgent,
    WriterAgent,
)
from backend.config import Settings
from backend.llm.client import LLMClient
from backend.memory.document_store import DocumentStore
from backend.memory.vector_store import SimpleVectorStore
from backend.services.citation_service import CitationService
from backend.services.web_search import WebSearchService
from backend.state import ResearchState


def build_graph(settings: Settings):
    llm_client = LLMClient(settings=settings)
    document_store = DocumentStore(data_dir=settings.research_data_dir)
    vector_store = SimpleVectorStore(settings=settings, top_k=settings.top_k_documents)
    web_search_service = WebSearchService(settings=settings)
    citation_service = CitationService()

    researcher = ResearchAgent(
        name="researcher",
        llm_client=llm_client,
        document_store=document_store,
        vector_store=vector_store,
        web_search_service=web_search_service,
    )
    analyst = AnalystAgent(name="analyst", llm_client=llm_client)
    writer = WriterAgent(name="writer", llm_client=llm_client)
    reviewer = ReviewerAgent(name="reviewer", llm_client=llm_client)
    fact_checker = FactCheckerAgent(
        name="fact_checker",
        llm_client=llm_client,
        citation_service=citation_service,
    )

    workflow = StateGraph(ResearchState)
    workflow.add_node("research", researcher.run)
    workflow.add_node("analyze", analyst.run)
    workflow.add_node("write", writer.run)
    workflow.add_node("review", reviewer.run)
    workflow.add_node("fact_check", fact_checker.run)

    workflow.add_edge(START, "research")
    workflow.add_edge("research", "analyze")
    workflow.add_edge("analyze", "write")
    workflow.add_edge("write", "review")
    workflow.add_edge("review", "fact_check")
    workflow.add_edge("fact_check", END)

    return workflow.compile()
