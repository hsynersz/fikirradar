"""Yerel, açıklanabilir AI içgörü motoru için birim testleri."""

from dataclasses import replace

from src.ai_insights import build_local_ai_insights
from src.analyzer import RuleBasedAnalysisGenerator
from src.models import (
    AnalysisReport,
    IdeaContext,
    RetrievedChunk,
    ScoreDetail,
    TextChunk,
)


def _context() -> IdeaContext:
    return IdeaContext(
        idea=(
            "Üniversite öğrencileri için yerel kampanyaları sıralayan mobil "
            "uygulama"
        ),
        target_customer=(
            "İstanbul'da kampüse yürüyen 18-25 yaş üniversite öğrencileri"
        ),
        problem=(
            "Öğrenciler güncel kampanyayı bulamadığı için zaman ve para kaybediyor"
        ),
        alternatives="Sosyal medya, kupon uygulaması ve kampanyasız satın alma",
    )


def _sources() -> list[RetrievedChunk]:
    source_texts = [
        (
            "Öğrenci müşteri segmenti için problem görüşmesi yapın. Kullanıcının son "
            "yaşadığı sorunun sıklık, zaman ve maliyet kanıtını ölçün."
        ),
        (
            "Değer önerisi müşterinin beklediği fayda ve sonucu mevcut alternatif "
            "ve rakipten ölçülebilir bir farkla açıklamalıdır."
        ),
        (
            "MVP deney ve pilot tasarımında tek metrik, başarı eşiği, test ve "
            "dönüşüm oranı önceden belirlenmelidir."
        ),
    ]
    return [
        RetrievedChunk(
            chunk=TextChunk(
                source_name=f"kaynak_{index}.md",
                file_type=".md",
                page_number=None,
                chunk_index=index,
                text=text,
            ),
            similarity=0.42 - (index * 0.04),
        )
        for index, text in enumerate(source_texts, start=1)
    ]


def _manual_report(score: int = 6) -> AnalysisReport:
    criteria = [
        "Problem netliği",
        "Hedef kitle netliği",
        "Uygulanabilirlik",
        "Farklılaşma potansiyeli",
        "Doğrulanabilirlik",
    ]
    return AnalysisReport(
        summary="Özet",
        problem_definition="Problem",
        target_analysis="Hedef",
        value_proposition="Değer",
        riskiest_assumption="Varsayım",
        risks=["Risk 1", "Risk 2", "Risk 3"],
        interview_questions=["Soru"],
        mvp_experiments=["Tek metrikli davranış deneyi çalıştırın."],
        next_step="Adım",
        scores=[
            ScoreDetail(criterion, score, "Açıklama")
            for criterion in criteria
        ],
        source_note="Kaynak notu",
    )


def test_ai_insights_are_deterministic_bounded_and_explainable() -> None:
    """Aynı veri aynı, sınırlandırılmış ve yöntem notlu sonuç üretmelidir."""

    context = _context()
    report = RuleBasedAnalysisGenerator().generate(context, _sources())

    first = build_local_ai_insights(context, report, _sources())
    second = build_local_ai_insights(context, report, _sources())

    assert first == second
    assert 0 <= first.input_quality <= 100
    assert 0 <= first.evidence_strength <= 100
    assert len(first.coverage) == 4
    assert len(first.coach_suggestions) == 3
    assert len(first.action_plan) == 5
    assert "TF-IDF" in first.method_note
    assert "Üretken LLM değildir" in first.method_note
    assert "pazar talebini" in first.method_note
    assert "kanıtlamaz" in first.method_note


def test_ai_insights_detect_common_terms_and_strong_source_coverage() -> None:
    """İlgili kaynaklar ortak kavram ve çok boyutlu kanıt sinyali vermelidir."""

    report = RuleBasedAnalysisGenerator().generate(_context(), _sources())

    insights = build_local_ai_insights(_context(), report, _sources())

    assert insights.key_terms
    assert "zaman" in insights.key_terms
    assert insights.evidence_strength >= 70
    assert insights.evidence_label == "Güçlü metodolojik kaynak ilgisi"
    assert all(signal.score >= 40 for signal in insights.coverage)


def test_ai_insights_do_not_invent_evidence_when_sources_are_missing() -> None:
    """Kaynak yokken metodolojik ilgi ve ortak kavramlar sıfır/boş kalmalıdır."""

    insights = build_local_ai_insights(
        _context(),
        _manual_report(),
        [],
    )

    assert insights.evidence_strength == 0
    assert insights.evidence_label == "Sınırlı metodolojik kaynak ilgisi"
    assert insights.key_terms == []
    assert all(signal.score == 0 for signal in insights.coverage)


def test_input_quality_tracks_report_score_and_changes_decision_gate() -> None:
    """AI karar kapısı girdi netliğine göre kontrollü biçimde değişmelidir."""

    weak = build_local_ai_insights(_context(), _manual_report(4), _sources())
    strong = build_local_ai_insights(_context(), _manual_report(8), _sources())

    assert weak.input_quality == 40
    assert strong.input_quality == 80
    assert weak.decision_gate.startswith("YENİDEN ÇERÇEVELE")
    assert strong.decision_gate.startswith("İLERLE")


def test_ai_coach_and_sprint_prioritize_the_weakest_criterion() -> None:
    """En düşük kriter koç önerisine ve yedi günlük plana taşınmalıdır."""

    report = _manual_report(8)
    scores = list(report.scores)
    scores[2] = ScoreDetail("Uygulanabilirlik", 3, "Zayıf")
    report = AnalysisReport(
        summary=report.summary,
        problem_definition=report.problem_definition,
        target_analysis=report.target_analysis,
        value_proposition=report.value_proposition,
        riskiest_assumption=report.riskiest_assumption,
        risks=report.risks,
        interview_questions=report.interview_questions,
        mvp_experiments=report.mvp_experiments,
        next_step=report.next_step,
        scores=scores,
        source_note=report.source_note,
    )

    insights = build_local_ai_insights(_context(), report, _sources())

    assert "kodlamadan önce" in insights.coach_suggestions[0]
    assert any("Uygulanabilirlik" in action for action in insights.action_plan)


def test_empty_score_card_gets_safe_coaching_defaults() -> None:
    """Boş skor kartı AI koçunu ve karar planını boş ya da kırık bırakmamalıdır."""

    report = replace(
        _manual_report(),
        scores=[],
        mvp_experiments=[],
    )

    insights = build_local_ai_insights(_context(), report, [])

    assert insights.input_quality == 0
    assert len(insights.coach_suggestions) == 3
    assert all(insights.coach_suggestions)
    assert len(insights.action_plan) == 5
    assert insights.decision_gate.startswith("YENİDEN ÇERÇEVELE")


def test_coverage_keywords_use_word_boundaries() -> None:
    """`test` gibi sinyaller başka bir sözcüğün içinden sahte kapsam üretmemelidir."""

    misleading_source = RetrievedChunk(
        chunk=TextChunk(
            source_name="uretim.md",
            file_type=".md",
            page_number=None,
            chunk_index=1,
            text="Testere üreticileri için kesim ekipmanı bakım rehberi.",
        ),
        similarity=0.25,
    )

    insights = build_local_ai_insights(
        _context(),
        _manual_report(),
        [misleading_source],
    )
    experiment_signal = next(
        signal
        for signal in insights.coverage
        if signal.name == "Deney ve metrik"
    )

    assert experiment_signal.score == 0
