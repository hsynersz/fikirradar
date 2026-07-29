"""Belge metinlerini örtüşmeli, okunabilir parçalara ayırma işlevleri."""

import re
from collections import defaultdict

from .config import CHUNK_OVERLAP, CHUNK_SIZE
from .models import DocumentSection, TextChunk


def clean_text(text: str) -> str:
    """Satır ve boşluk tekrarlarını anlamı bozmadan normalleştirir."""

    return re.sub(r"\s+", " ", text).strip()


def split_text(
    text: str,
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP,
) -> list[str]:
    """Metni sözcük sınırlarını gözeten örtüşmeli parçalara ayırır."""

    if chunk_size <= 0:
        raise ValueError("chunk_size pozitif olmalıdır.")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap, 0 ile chunk_size arasında olmalıdır.")

    normalized = clean_text(text)
    if not normalized:
        return []
    if len(normalized) <= chunk_size:
        return [normalized]

    chunks: list[str] = []
    start = 0
    minimum_break = max(1, int(chunk_size * 0.65))

    while start < len(normalized):
        target_end = min(start + chunk_size, len(normalized))
        end = target_end
        if target_end < len(normalized):
            candidate = normalized.rfind(" ", start + minimum_break, target_end)
            if candidate > start:
                end = candidate

        chunk = normalized[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(normalized):
            break

        next_start = max(0, end - overlap)
        space_after = normalized.find(" ", next_start, end)
        if space_after != -1:
            next_start = space_after + 1
        if next_start <= start:
            next_start = end
        start = next_start

    return chunks


def chunk_documents(
    sections: list[DocumentSection],
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP,
) -> list[TextChunk]:
    """Belge bölümlerini dosya bazında artan sıra numarasıyla parçalar."""

    counters: defaultdict[str, int] = defaultdict(int)
    chunks: list[TextChunk] = []

    for section in sections:
        for text in split_text(section.text, chunk_size=chunk_size, overlap=overlap):
            counters[section.source_name] += 1
            chunks.append(
                TextChunk(
                    source_name=section.source_name,
                    file_type=section.file_type,
                    page_number=section.page_number,
                    chunk_index=counters[section.source_name],
                    text=text,
                )
            )
    return chunks

