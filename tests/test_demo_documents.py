"""Teslim edilen eğitim belgelerinin kapsam ve doluluk testleri."""

from src.config import DOCUMENTS_DIR

REQUIRED_DOCUMENTS = {
    "lean_canvas_rehberi.md",
    "musteri_kesfi_rehberi.md",
    "mvp_deneyleri.md",
    "deger_onerisi_rehberi.md",
}
REQUIRED_TOPICS = {
    "problem",
    "müşteri",
    "değer önerisi",
    "riskli varsayım",
    "görüşme",
    "mvp",
    "talep",
    "başarı",
    "yanıltıcı",
}


def test_required_demo_documents_are_nonempty_and_original_sized() -> None:
    """Dört demo belgesi bulunmalı ve eğitim içeriği için yeterli uzunlukta olmalıdır."""

    for name in REQUIRED_DOCUMENTS:
        text = (DOCUMENTS_DIR / name).read_text(encoding="utf-8")
        assert len(text.split()) >= 500


def test_demo_corpus_covers_required_entrepreneurship_topics() -> None:
    """Demo koleksiyonu beklenen tüm girişim doğrulama başlıklarını kapsamalıdır."""

    corpus = " ".join(
        (DOCUMENTS_DIR / name).read_text(encoding="utf-8").casefold()
        for name in REQUIRED_DOCUMENTS
    )

    assert all(topic in corpus for topic in REQUIRED_TOPICS)

