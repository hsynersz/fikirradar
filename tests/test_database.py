"""SQLite şeması, kayıt ve atomik yeniden indeksleme testleri."""

import sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from src.database import (
    get_index_stats,
    initialize_database,
    load_chunks,
    replace_chunks,
)
from src.models import TextChunk


def test_database_is_created_with_required_tables(tmp_path: Path) -> None:
    """Yeni bir yolda gerekli SQLite tabloları otomatik oluşmalıdır."""

    database_path = tmp_path / "data" / "test.db"

    initialize_database(database_path)

    assert database_path.is_file()
    with sqlite3.connect(database_path) as connection:
        tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
        }
    assert {"chunks", "index_metadata"}.issubset(tables)
    assert get_index_stats(database_path)["chunk_count"] == 0


def test_chunk_metadata_is_saved_and_loaded(tmp_path: Path) -> None:
    """Dosya, sayfa ve chunk sıra numarası SQLite turunda korunmalıdır."""

    database_path = tmp_path / "test.db"
    chunk = TextChunk(
        source_name="rehber.pdf",
        file_type=".pdf",
        page_number=4,
        chunk_index=2,
        text="Müşteri görüşmesi geçmiş davranışı araştırır.",
    )

    replace_chunks(database_path, [chunk])
    loaded = load_chunks(database_path)

    assert len(loaded) == 1
    assert loaded[0].id is not None
    assert loaded[0].source_name == "rehber.pdf"
    assert loaded[0].page_number == 4
    assert loaded[0].chunk_index == 2
    assert loaded[0].text == chunk.text


def test_reindex_replaces_old_rows_and_filters_empty_text(tmp_path: Path) -> None:
    """Yeniden indeksleme eski veriyi çoğaltmamalı ve boş chunk yazmamalıdır."""

    database_path = tmp_path / "test.db"
    old_chunk = TextChunk("eski.md", ".md", None, 1, "Eski içerik")
    new_chunk = TextChunk("yeni.txt", ".txt", None, 1, "Yeni içerik")
    empty_chunk = TextChunk("bos.txt", ".txt", None, 2, "  ")

    replace_chunks(database_path, [old_chunk])
    replace_chunks(database_path, [new_chunk, empty_chunk])
    loaded = load_chunks(database_path)
    stats = get_index_stats(database_path)

    assert [chunk.source_name for chunk in loaded] == ["yeni.txt"]
    assert stats["document_count"] == 1
    assert stats["chunk_count"] == 1


def test_concurrent_reads_and_reindex_are_serialized(tmp_path: Path) -> None:
    """Eşzamanlı analiz okuması ve indeks yazımı kontrolsüz hata üretmemelidir."""

    database_path = tmp_path / "test.db"
    replace_chunks(
        database_path,
        [TextChunk("ilk.md", ".md", None, 1, "İlk müşteri problemi")],
    )

    def write_versions() -> None:
        for version in range(8):
            replace_chunks(
                database_path,
                [
                    TextChunk(
                        "rehber.md",
                        ".md",
                        None,
                        1,
                        f"Müşteri problemi sürüm {version}",
                    )
                ],
            )

    def read_versions() -> None:
        for _ in range(20):
            chunks = load_chunks(database_path)
            assert len(chunks) == 1
            assert chunks[0].text.strip()

    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = [executor.submit(write_versions), executor.submit(read_versions)]
        for future in futures:
            future.result()

    assert get_index_stats(database_path)["chunk_count"] == 1
