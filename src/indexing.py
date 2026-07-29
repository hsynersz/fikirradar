"""Belge yükleme, parçalama ve SQLite yenileme orkestrasyonu."""

from collections import defaultdict
from pathlib import Path

from .chunker import split_text
from .config import MAX_TOTAL_CHUNKS
from .database import get_index_stats, initialize_database, replace_chunks
from .document_loader import load_documents
from .models import DocumentSection, TextChunk


def _build_bounded_chunks(
    sections: list[DocumentSection],
) -> tuple[list[TextChunk], bool]:
    """Bölümleri kaynak sırası korunarak toplam parça sınırına kadar böler."""

    counters: defaultdict[str, int] = defaultdict(int)
    chunks: list[TextChunk] = []
    for section in sections:
        for text in split_text(section.text):
            if len(chunks) >= MAX_TOTAL_CHUNKS:
                return chunks, True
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
    return chunks, False


def rebuild_document_index(
    documents_directory: Path,
    database_path: Path,
) -> tuple[dict[str, int | str | None], list[str]]:
    """Belge klasöründen eksiksiz ve atomik bir SQLite indeksi kurar."""

    initialize_database(database_path)
    current_stats = get_index_stats(database_path)
    sections, warnings = load_documents(documents_directory)
    if not sections and int(current_stats["chunk_count"] or 0) > 0:
        warnings.append(
            "Okunabilir belge bulunamadığı için mevcut sağlam indeks korundu."
        )
        return current_stats, warnings

    chunks, limit_reached = _build_bounded_chunks(sections)
    if limit_reached:
        warnings.append(
            f"Belge koleksiyonu en fazla {MAX_TOTAL_CHUNKS:,} metin parçasıyla "
            "sınırlandırıldı; kalan içerik indekslenmedi.".replace(",", ".")
        )
    replace_chunks(database_path, chunks)
    return get_index_stats(database_path), warnings


def ensure_document_index(
    documents_directory: Path,
    database_path: Path,
) -> tuple[dict[str, int | str | None], list[str]]:
    """İlk çalıştırmada eksik veya boş veritabanını otomatik indeksler."""

    initialize_database(database_path)
    stats = get_index_stats(database_path)
    if int(stats["chunk_count"] or 0) == 0:
        return rebuild_document_index(documents_directory, database_path)
    return stats, []
