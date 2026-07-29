"""TF-IDF ve cosine similarity tabanlı açıklanabilir belge getirici."""

import re
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .config import MIN_SIMILARITY, TOP_K, TURKISH_STOP_WORDS
from .database import load_chunks
from .models import RetrievedChunk, TextChunk


class TfidfRetriever:
    """Bellekte TF-IDF indeksi kurar ve en yakın belge parçalarını bulur."""

    def __init__(self, chunks: list[TextChunk]) -> None:
        self.chunks = chunks
        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            sublinear_tf=True,
            stop_words=sorted(TURKISH_STOP_WORDS),
            token_pattern=r"(?u)\b\w\w+\b",
        )
        self.matrix = None
        if chunks:
            try:
                self.matrix = self.vectorizer.fit_transform(
                    chunk.text for chunk in chunks
                )
            except ValueError:
                self.matrix = None

    @classmethod
    def from_database(cls, database_path: Path) -> "TfidfRetriever":
        """SQLite'taki parçaları kullanarak getirici oluşturur."""

        return cls(load_chunks(database_path))

    def search(
        self,
        query: str,
        top_k: int = TOP_K,
        min_similarity: float = MIN_SIMILARITY,
    ) -> list[RetrievedChunk]:
        """Eşik üstündeki en alakalı parçaları azalan skorla döndürür."""

        if not query.strip() or self.matrix is None or not self.chunks:
            return []

        query_vector = self.vectorizer.transform([query.strip()])
        if query_vector.nnz == 0:
            return []
        meaningful_tokens = {
            token
            for token in re.findall(r"(?u)\b\w\w+\b", query.casefold())
            if token not in TURKISH_STOP_WORDS
        }
        if len(meaningful_tokens) >= 4 and query_vector.nnz < 2:
            return []
        scores = cosine_similarity(query_vector, self.matrix).ravel()
        top_indices = np.argsort(scores)[::-1][: max(0, top_k)]

        return [
            RetrievedChunk(chunk=self.chunks[int(index)], similarity=float(scores[index]))
            for index in top_indices
            if float(scores[index]) >= min_similarity
        ]
