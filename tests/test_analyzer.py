"""Kural tabanlı analiz üreticisinin güvenli geri dönüş testleri."""

import re

from src.analyzer import RuleBasedAnalysisGenerator
from src.config import SOURCE_GAP_MESSAGE
from src.models import IdeaContext, RetrievedChunk, TextChunk


def test_report_marks_missing_source_evidence() -> None:
    """Retrieval sonucu yoksa rapor kaynak desteğinin yetersizliğini söylemelidir."""

    context = IdeaContext(
        idea="Mahalle esnafı için basit sipariş formu.",
        target_customer="Kadıköy'deki küçük mahalle esnafı.",
        problem="Telefon siparişleri yoğun saatlerde kayboluyor.",
        alternatives="Mesajlaşma uygulamaları.",
    )

    report = RuleBasedAnalysisGenerator().generate(context, [])

    assert report.source_note == SOURCE_GAP_MESSAGE
    assert SOURCE_GAP_MESSAGE in report.value_proposition
    assert "İzlenebilir yöntem dayanağı:" not in report.value_proposition
    assert ". için" not in report.value_proposition
    assert ".." not in report.value_proposition


def test_report_uses_a_real_source_excerpt() -> None:
    """Kaynaklı rapor, uydurma yerine getirilen parçadan kısa dayanak göstermelidir."""

    context = IdeaContext(
        idea="Küçük işletmeler için sipariş formu",
        target_customer="Kadıköy'deki küçük mahalle esnafı",
        problem="Telefon siparişleri yoğun saatlerde kayboluyor",
        alternatives="Mesajlaşma uygulamaları",
    )
    source_text = (
        "Müşteri görüşmeleri geçmiş davranışa odaklanmalı ve başarı ölçütü "
        "deney başlamadan önce belirlenmelidir."
    )
    sources = [
        RetrievedChunk(
            chunk=TextChunk("rehber.md", ".md", None, 1, source_text),
            similarity=0.42,
        )
    ]

    report = RuleBasedAnalysisGenerator().generate(context, sources)

    assert "rehber.md" in report.source_note
    assert source_text in report.source_note
    assert "rehber.md" in report.value_proposition
    assert source_text in report.value_proposition
    assert "değer vaadini doğrulamaz" in report.value_proposition


def test_report_grounding_changes_when_the_retrieved_corpus_changes() -> None:
    """Aynı fikir, farklı gerçek corpus eşleşmesinde farklı yöntem dayanağı üretmelidir."""

    context = IdeaContext(
        idea="Küçük işletmeler için sipariş formu",
        target_customer="Kadıköy'deki küçük mahalle esnafı",
        problem="Telefon siparişleri yoğun saatlerde kayboluyor",
        alternatives="Mesajlaşma uygulamaları",
    )
    discovery_text = (
        "Müşteri keşfinde geçmiş davranış soruları varsayımsal niyet sorularından "
        "daha güvenilir kanıt üretir."
    )
    experiment_text = (
        "Pilot deney başlamadan önce başarı eşiği ve durdurma koşulu açıkça "
        "yazılmalıdır."
    )
    discovery_sources = [
        RetrievedChunk(
            chunk=TextChunk("kesif-rehberi.md", ".md", 3, 1, discovery_text),
            similarity=0.61,
        )
    ]
    experiment_sources = [
        RetrievedChunk(
            chunk=TextChunk("deney-kitabi.pdf", ".pdf", 8, 4, experiment_text),
            similarity=0.54,
        )
    ]

    discovery_report = RuleBasedAnalysisGenerator().generate(
        context,
        discovery_sources,
    )
    experiment_report = RuleBasedAnalysisGenerator().generate(
        context,
        experiment_sources,
    )

    assert discovery_report.value_proposition != experiment_report.value_proposition
    assert "kesif-rehberi.md, sayfa 3" in discovery_report.value_proposition
    assert discovery_text in discovery_report.value_proposition
    assert "deney-kitabi.pdf" not in discovery_report.value_proposition
    assert "deney-kitabi.pdf, sayfa 8" in experiment_report.value_proposition
    assert experiment_text in experiment_report.value_proposition
    assert "kesif-rehberi.md" not in experiment_report.value_proposition


def test_summary_is_bounded_for_long_multi_sentence_input() -> None:
    """Çok uzun girdiler rapor özetini sınırsız ve çok cümleli hale getirmemelidir."""

    long_idea = (
        "Restoranların günlük hazırlık kararlarını açıklanabilir talep sinyalleriyle "
        "destekleyen bir operasyon paneli " * 20
        + ". İkinci ayrıntı özette tekrar edilmemelidir. Üçüncü ayrıntı da dışarıda kalır."
    )
    long_target = (
        "Günde yüzlerce adisyon işleyen ve hazırlık kararını manuel veren bağımsız "
        "restoran yöneticileri " * 20
        + ". İkinci hedef segment özete taşınmamalıdır."
    )
    context = IdeaContext(
        idea=long_idea,
        target_customer=long_target,
        problem="Gereğinden fazla hazırlık israfa, eksik hazırlık satış kaybına yol açıyor.",
        alternatives="Şef sezgisi ve geçen haftanın satış raporu.",
    )

    report = RuleBasedAnalysisGenerator().generate(context, [])

    sentence_parts = [
        part for part in re.split(r"[.!?…]+", report.summary) if part.strip()
    ]
    assert len(report.summary) <= 400
    assert len(sentence_parts) <= 3
    assert "İkinci ayrıntı" not in report.summary
    assert "İkinci hedef segment" not in report.summary


def test_complete_report_contains_all_required_sections() -> None:
    """Örnek fikir raporu zorunlu içerik sayılarını ve risk türlerini sağlamalıdır."""

    context = IdeaContext(
        idea=(
            "Üniversite öğrencilerini yakındaki işletmelerin özel kampanyalarıyla "
            "buluşturan bir platform"
        ),
        target_customer=(
            "18-25 yaş üniversite öğrencileri ile kampüs çevresindeki küçük işletmeler"
        ),
        problem=(
            "Öğrenciler uygun kampanyaları bulamıyor ve işletmeler öğrencilere "
            "düzenli ulaşamıyor"
        ),
        alternatives="Sosyal medya, kupon uygulamaları ve işletme kampanyaları",
    )
    sources = [
        RetrievedChunk(
            chunk=TextChunk(
                "musteri.md",
                ".md",
                None,
                1,
                "Müşteri keşfi geçmiş davranışa ve ölçülebilir deneylere dayanır.",
            ),
            similarity=0.35,
        )
    ]

    report = RuleBasedAnalysisGenerator().generate(context, sources)

    text_fields = (
        report.summary,
        report.problem_definition,
        report.target_analysis,
        report.value_proposition,
        report.riskiest_assumption,
        report.next_step,
        report.source_note,
    )
    assert all(field.strip() for field in text_fields)
    assert len(report.risks) >= 3
    assert any("Müşteri riski" in risk for risk in report.risks)
    assert any("operasyon riski" in risk.casefold() for risk in report.risks)
    assert any("Rekabet/farklılaşma riski" in risk for risk in report.risks)
    assert len(report.interview_questions) == 5
    assert len(report.mvp_experiments) == 3
    assert len(report.scores) == 5
    assert all(score.reason.strip() for score in report.scores)


def test_questions_are_neutral_and_experiments_are_measurable() -> None:
    """Sorular yönlendirmemeli; deneyler amaç, yöntem, metrik ve eşik içermelidir."""

    context = IdeaContext(
        idea="Küçük işletmeler için sipariş formu",
        target_customer="Kadıköy'deki küçük mahalle esnafı",
        problem="Telefon siparişleri yoğun saatlerde kayboluyor",
        alternatives="Mesajlaşma uygulamaları",
    )

    report = RuleBasedAnalysisGenerator().generate(context, [])

    questions_text = " ".join(report.interview_questions).casefold()
    assert "kullanır mıydınız" not in questions_text
    assert "satın alır mıydınız" not in questions_text
    for experiment in report.mvp_experiments:
        assert "Amaç:" in experiment
        assert "Yöntem:" in experiment
        assert "Metrik:" in experiment
        assert "Başarı eşiği:" in experiment
