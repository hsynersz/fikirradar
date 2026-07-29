"""Belge parçaları için hafif ve sunucusuz SQLite kalıcılık katmanı."""

import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from .models import TextChunk


def _connect(database_path: Path) -> sqlite3.Connection:
    """Yabancı anahtar desteği açık bir SQLite bağlantısı oluşturur."""

    database_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(database_path, timeout=3.0)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 3000")
    return connection


def initialize_database(database_path: Path) -> None:
    """Gerekli tabloları ilk çalıştırmada otomatik oluşturur."""

    with _connect(database_path) as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS chunks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_name TEXT NOT NULL,
                file_type TEXT NOT NULL,
                page_number INTEGER,
                chunk_index INTEGER NOT NULL,
                text TEXT NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_chunks_source
            ON chunks(source_name);

            CREATE TABLE IF NOT EXISTS index_metadata (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            """
        )


def replace_chunks(database_path: Path, chunks: list[TextChunk]) -> None:
    """Mevcut indeksi tek işlem içinde yeni belge parçalarıyla değiştirir."""

    initialize_database(database_path)
    indexed_at = datetime.now(timezone.utc).isoformat()
    non_empty_chunks = [chunk for chunk in chunks if chunk.text.strip()]
    with _connect(database_path) as connection:
        connection.execute("DELETE FROM chunks")
        connection.executemany(
            """
            INSERT INTO chunks
                (source_name, file_type, page_number, chunk_index, text)
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                (
                    chunk.source_name,
                    chunk.file_type,
                    chunk.page_number,
                    chunk.chunk_index,
                    chunk.text,
                )
                for chunk in non_empty_chunks
            ],
        )
        connection.execute(
            """
            INSERT INTO index_metadata(key, value)
            VALUES ('indexed_at', ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value
            """,
            (indexed_at,),
        )


def load_chunks(database_path: Path) -> list[TextChunk]:
    """SQLite içindeki tüm parçaları veri modeli olarak döndürür."""

    initialize_database(database_path)
    with _connect(database_path) as connection:
        rows = connection.execute(
            """
            SELECT id, source_name, file_type, page_number, chunk_index, text
            FROM chunks
            ORDER BY source_name, chunk_index
            """
        ).fetchall()
    return [
        TextChunk(
            id=row["id"],
            source_name=row["source_name"],
            file_type=row["file_type"],
            page_number=row["page_number"],
            chunk_index=row["chunk_index"],
            text=row["text"],
        )
        for row in rows
    ]


def get_index_stats(database_path: Path) -> dict[str, int | str | None]:
    """Belge ve parça sayılarıyla son indeksleme zamanını verir."""

    initialize_database(database_path)
    with _connect(database_path) as connection:
        row = connection.execute(
            """
            SELECT COUNT(*) AS chunk_count,
                   COUNT(DISTINCT source_name) AS document_count
            FROM chunks
            """
        ).fetchone()
        metadata = connection.execute(
            "SELECT value FROM index_metadata WHERE key = 'indexed_at'"
        ).fetchone()
    return {
        "chunk_count": int(row["chunk_count"]),
        "document_count": int(row["document_count"]),
        "indexed_at": metadata["value"] if metadata else None,
    }
