"""Metin parçalama davranışı için birim testleri."""

from src.chunker import split_text


def test_long_text_is_split_into_overlapping_chunks() -> None:
    """Uzun metin birden fazla ve içerik olarak örtüşen parçaya ayrılmalıdır."""

    text = " ".join(f"kelime{i:03d}" for i in range(180))
    chunks = split_text(text, chunk_size=240, overlap=60)

    assert len(chunks) > 2
    for previous, current in zip(chunks, chunks[1:]):
        previous_words = set(previous.split()[-8:])
        current_words = set(current.split()[:8])
        assert previous_words & current_words
        assert len(current) <= 240


def test_invalid_overlap_is_rejected() -> None:
    """Parça boyutuna eşit örtüşme sonsuz döngüye izin vermemelidir."""

    try:
        split_text("örnek metin", chunk_size=20, overlap=20)
    except ValueError as exc:
        assert "overlap" in str(exc)
    else:
        raise AssertionError("Geçersiz overlap için ValueError bekleniyordu.")

