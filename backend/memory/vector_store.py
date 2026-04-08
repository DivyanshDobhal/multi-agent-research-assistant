from __future__ import annotations

from dataclasses import dataclass, field
from hashlib import md5
from typing import List, Dict
import logging
import re

from langchain_community.vectorstores import FAISS
from langchain_core.embeddings import Embeddings
from openai import OpenAI

from backend.config import Settings
from backend.utils.text import chunk_text, normalize_whitespace


logger = logging.getLogger(__name__)
GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"


class HashEmbeddings(Embeddings):
    def __init__(self, dimensions: int = 192):
        self.dimensions = dimensions

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return [self._embed(text) for text in texts]

    def embed_query(self, text: str) -> List[float]:
        return self._embed(text)

    def _embed(self, text: str) -> List[float]:
        vector = [0.0] * self.dimensions
        tokens = normalize_whitespace(text).lower().split()
        if not tokens:
            return vector
        for token in tokens:
            bucket = int(md5(token.encode("utf-8")).hexdigest(), 16) % self.dimensions
            vector[bucket] += 1.0
        norm = sum(value * value for value in vector) ** 0.5 or 1.0
        return [value / norm for value in vector]


class GeminiEmbeddings(Embeddings):
    def __init__(self, api_key: str, model: str):
        self.client = OpenAI(api_key=api_key, base_url=GEMINI_BASE_URL)
        self.model = model

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return [self.embed_query(text) for text in texts]

    def embed_query(self, text: str) -> List[float]:
        response = self.client.embeddings.create(model=self.model, input=text)
        return list(response.data[0].embedding)


@dataclass
class SimpleVectorStore:
    settings: Settings
    top_k: int = 5
    documents: List[Dict[str, str]] = field(default_factory=list)
    chunks: List[Dict[str, str]] = field(default_factory=list)
    vector_db: FAISS | None = None

    def index_documents(self, documents: List[Dict[str, str]]) -> int:
        self.documents = documents
        self.chunks = []
        texts = []
        metadatas = []
        for document in documents:
            content = normalize_whitespace(document.get("content", ""))
            if not content:
                continue
            for index, chunk in enumerate(
                chunk_text(
                    content,
                    chunk_size=self.settings.chunk_size,
                    chunk_overlap=self.settings.chunk_overlap,
                )
            ):
                metadata = {
                    "source": document.get("source", "unknown"),
                    "title": document.get("title", document.get("source", "Untitled")),
                    "chunk_id": f"{document.get('source', 'doc')}#{index}",
                    "type": document.get("type", "local"),
                    "url": document.get("url", ""),
                }
                texts.append(chunk)
                metadatas.append(metadata)
                self.chunks.append({"content": chunk, **metadata})

        if not texts:
            self.vector_db = None
            return 0

        try:
            self.vector_db = FAISS.from_texts(
                texts=texts,
                embedding=self._get_embeddings(),
                metadatas=metadatas,
            )
        except Exception as exc:
            logger.warning("Falling back to local hash embeddings because vector indexing failed: %s", exc)
            self.vector_db = FAISS.from_texts(
                texts=texts,
                embedding=HashEmbeddings(),
                metadatas=metadatas,
            )
        return len(self.chunks)

    def search(self, query: str) -> List[Dict[str, str]]:
        if self.vector_db is None:
            return []

        results = self.vector_db.similarity_search_with_score(query, k=self.top_k)
        items: List[Dict[str, str]] = []
        query_terms = self._tokenize(query)
        for document, score in results:
            metadata = dict(document.metadata)
            content_terms = self._tokenize(document.page_content)
            source_terms = self._tokenize(metadata.get("source", "")) | self._tokenize(metadata.get("title", ""))
            overlap_count = len(query_terms.intersection(content_terms | source_terms))
            items.append(
                {
                    "content": document.page_content,
                    "score": float(score),
                    "overlap_count": overlap_count,
                    **metadata,
                }
            )
        return items

    def _get_embeddings(self) -> Embeddings:
        api_key = self.settings.gemini_api_key or self.settings.openai_api_key
        if api_key:
            return GeminiEmbeddings(api_key=api_key, model=self.settings.gemini_embedding_model)
        return HashEmbeddings()

    def _tokenize(self, text: str) -> set:
        return {token for token in re.findall(r"[a-zA-Z]{3,}", text.lower())}
