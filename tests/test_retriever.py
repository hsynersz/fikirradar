"""TF-IDF retrieval sistemi için birim testleri."""

import pytest

from src.chunker import chunk_documents
from src.config import DOCUMENTS_DIR, TOP_K
from src.document_loader import load_documents
from src.models import IdeaContext, TextChunk
from src.retriever import TfidfRetriever


def test_relevant_chunk_is_ranked_first() -> None:
    """Müşteri görüşmesi sorgusu ilgili parçayı ilk sırada getirmelidir."""

    chunks = [
        TextChunk(
            source_name="finans.md",
            file_type=".md",
            page_number=None,
            chunk_index=1,
            text="Nakit akışı, bütçe ve maliyet hesabı finansal planın temelidir.",
        ),
        TextChunk(
            source_name="musteri.md",
            file_type=".md",
            page_number=None,
            chunk_index=1,
            text=(
                "Müşteri görüşmesinde yönlendirici sorular yerine geçmiş davranış "
                "ve yaşanan problem hakkında tarafsız sorular sorulur."
            ),
        ),
        TextChunk(
            source_name="teknik.md",
            file_type=".md",
            page_number=None,
            chunk_index=1,
            text="Web uygulaması dağıtımı için sunucu ve günlük kayıtları izlenir.",
        ),
    ]
    retriever = TfidfRetriever(chunks)

    results = retriever.search(
        "müşteri görüşmesi tarafsız problem soruları",
        top_k=2,
        min_similarity=0.0,
    )

    assert results
    assert results[0].chunk.source_name == "musteri.md"
    assert results[0].similarity > results[1].similarity


def test_unknown_vocabulary_returns_no_results() -> None:
    """İndekste bulunmayan sözcükler yapay kaynak eşleşmesi üretmemelidir."""

    chunks = [
        TextChunk("ornek.md", ".md", None, 1, "müşteri problemi ve değer önerisi")
    ]
    retriever = TfidfRetriever(chunks)

    assert retriever.search("kuantumgalaksisi", min_similarity=0.0) == []


def _demo_retriever() -> TfidfRetriever:
    sections, warnings = load_documents(DOCUMENTS_DIR)
    assert warnings == []
    return TfidfRetriever(chunk_documents(sections))


@pytest.mark.parametrize(
    ("query", "expected_sources"),
    [
        (
            "Müşteri görüşmelerinde hangi sorular sorulmalıdır?",
            {"musteri_kesfi_rehberi.md"},
        ),
        (
            "En riskli varsayım nasıl belirlenir?",
            {"lean_canvas_rehberi.md", "deger_onerisi_rehberi.md"},
        ),
        (
            "MVP ile talep nasıl doğrulanır?",
            {"mvp_deneyleri.md"},
        ),
        (
            "Değer önerisi nedir?",
            {"deger_onerisi_rehberi.md", "lean_canvas_rehberi.md"},
        ),
    ],
)
def test_real_entrepreneurship_queries_return_relevant_sources(
    query: str,
    expected_sources: set[str],
) -> None:
    """Gerçek sorgular en az bir konuya uygun demo kaynağı döndürmelidir."""

    results = _demo_retriever().search(query)
    returned_sources = {result.chunk.source_name for result in results}

    assert results
    assert returned_sources & expected_sources
    assert len(results) <= TOP_K
    assert [result.similarity for result in results] == sorted(
        (result.similarity for result in results),
        reverse=True,
    )


def test_unrelated_spacecraft_query_is_below_threshold() -> None:
    """Genel soru sözcükleri alakasız uzay sorgusuna sahte kaynak üretmemelidir."""

    results = _demo_retriever().search(
        "Uzay aracında nükleer motor nasıl yapılır?"
    )

    assert results == []


def test_unrelated_full_idea_context_is_below_threshold() -> None:
    """Form alanı etiketleri alakasız fikirde yapay girişimcilik eşleşmesi yaratmamalıdır."""

    context = IdeaContext(
        idea="Uzay aracında nükleer motor tasarlayan bir sistem",
        target_customer="Mars kolonisi mühendisleri",
        problem="Yıldızlar arası yolculuk için nükleer itki gerekiyor",
        alternatives="İyon motorları",
    )

    results = _demo_retriever().search(context.as_query())

    assert results == []


def test_pdf_result_keeps_real_page_metadata() -> None:
    """PDF eşleşmesinde dosya adı ve gerçek sayfa numarası korunmalıdır."""

    results = _demo_retriever().search(
        "Microsoft Foundry Local RAG uygulaması",
        top_k=5,
    )
    pdf_results = [
        result
        for result in results
        if result.chunk.source_name == "microsoft_staj_plani_rehberi.pdf"
    ]

    assert pdf_results
    assert all(result.chunk.page_number is not None for result in pdf_results)
    assert all(1 <= int(result.chunk.page_number) <= 7 for result in pdf_results)


def test_top_k_is_enforced_for_large_chunk_collection() -> None:
    """Çok sayıda eşleşen chunk, istenen üst sınırdan fazla sonuç üretmemelidir."""

    chunks = [
        TextChunk(
            source_name=f"belge-{index}.md",
            file_type=".md",
            page_number=None,
            chunk_index=1,
            text=f"Müşteri problemi ve doğrulama deneyi örneği {index}",
        )
        for index in range(100)
    ]
    retriever = TfidfRetriever(chunks)

    results = retriever.search("müşteri problemi doğrulama", top_k=5)

    assert len(results) == 5
