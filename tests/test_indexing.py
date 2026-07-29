"""İlk çalıştırma ve belge indeksi orkestrasyonu testleri."""

from pathlib import Path

from src.database import load_chunks
from src import indexing
from src.indexing import ensure_document_index, rebuild_document_index


def test_first_run_creates_database_and_indexes_documents(tmp_path: Path) -> None:
    """Temiz klon benzeri durumda documents ve veritabanı otomatik hazırlanmalıdır."""

    documents = tmp_path / "documents"
    documents.mkdir()
    (documents / "bir.txt").write_text(
        "Müşteri problemi için kısa ama anlamlı bir doğrulama metni.",
        encoding="utf-8",
    )
    (documents / "iki.md").write_text(
        "# MVP\n\nTalep doğrulama deneyi ve başarı metriği.",
        encoding="utf-8",
    )
    database_path = tmp_path / "data" / "index.db"

    stats, warnings = ensure_document_index(documents, database_path)

    assert warnings == []
    assert database_path.is_file()
    assert stats["document_count"] == 2
    assert stats["chunk_count"] == 2


def test_rebuild_reflects_source_changes_without_duplicates(tmp_path: Path) -> None:
    """Kaynak değişikliği sonrası eski belge kalmamalı ve yeni belge görünmelidir."""

    documents = tmp_path / "documents"
    documents.mkdir()
    first_document = documents / "ilk.txt"
    first_document.write_text("İlk müşteri araştırması metni.", encoding="utf-8")
    database_path = tmp_path / "data" / "index.db"
    rebuild_document_index(documents, database_path)

    first_document.unlink()
    (documents / "yeni.md").write_text(
        "Yeni değer önerisi ve MVP deneyi metni.", encoding="utf-8"
    )
    stats, warnings = rebuild_document_index(documents, database_path)

    assert warnings == []
    assert stats["document_count"] == 1
    assert {chunk.source_name for chunk in load_chunks(database_path)} == {"yeni.md"}


def test_empty_or_missing_documents_directory_stays_operational(
    tmp_path: Path,
) -> None:
    """Belgesiz ilk çalıştırma boş indeks ve anlaşılır uyarı üretmelidir."""

    documents = tmp_path / "documents"
    database_path = tmp_path / "data" / "index.db"

    stats, warnings = ensure_document_index(documents, database_path)

    assert documents.is_dir()
    assert database_path.is_file()
    assert stats["document_count"] == 0
    assert stats["chunk_count"] == 0
    assert warnings


def test_empty_reindex_preserves_existing_healthy_index(tmp_path: Path) -> None:
    """Geçici boş/okunamayan koleksiyon sağlam indeksi geri döndürülemez biçimde silmemelidir."""

    documents = tmp_path / "documents"
    documents.mkdir()
    source = documents / "rehber.md"
    source.write_text("Müşteri problemi ve doğrulama deneyi.", encoding="utf-8")
    database_path = tmp_path / "data" / "index.db"
    rebuild_document_index(documents, database_path)
    original_chunks = load_chunks(database_path)
    source.unlink()

    stats, warnings = rebuild_document_index(documents, database_path)

    assert stats["chunk_count"] == len(original_chunks) == 1
    assert load_chunks(database_path) == original_chunks
    assert any("mevcut sağlam indeks korundu" in warning for warning in warnings)


def test_total_chunk_count_is_bounded_with_warning(
    tmp_path: Path,
    monkeypatch,
) -> None:
    """Büyük koleksiyon yapılandırılan toplam parça sınırını aşmamalıdır."""

    monkeypatch.setattr(indexing, "MAX_TOTAL_CHUNKS", 2)
    documents = tmp_path / "documents"
    documents.mkdir()
    (documents / "uzun.md").write_text(
        " ".join(f"kelime{index}" for index in range(600)),
        encoding="utf-8",
    )
    database_path = tmp_path / "data" / "index.db"

    stats, warnings = rebuild_document_index(documents, database_path)

    assert stats["chunk_count"] == 2
    assert any("en fazla 2 metin parçasıyla" in warning for warning in warnings)
