"""Yerel AI Copilot ve uygulanabilir MVP planı için birim testleri."""

from dataclasses import replace

import pytest

from src.ai_copilot import (
    COPILOT_ACTIONS,
    build_copilot_package,
    build_mvp_blueprint,
    copilot_response_markdown,
    run_copilot_action,
)
from src.ai_insights import build_local_ai_insights
from src.analyzer import RuleBasedAnalysisGenerator
from src.models import (
    AnalysisReport,
    IdeaContext,
    RetrievedChunk,
    ScoreDetail,
    TextChunk,
)


def _context(idea: str | None = None) -> IdeaContext:
    return IdeaContext(
        idea=idea or (
            "Küçük işletmenin banka ekstresi ve faturalarından 30 günlük nakit "
            "riskini gösteren yapay zekâ destekli web uygulaması"
        ),
        target_customer=(
            "İstanbul'da Excel ile nakit takibi yapan 5-30 çalışanlı hizmet KOBİ'leri"
        ),
        problem=(
            "İşletme sahibi tahsilat ve ödemeleri geç gördüğü için plansız kredi "
            "kullanıyor ve kritik tedarikçi ödemelerini kaçırıyor"
        ),
        alternatives="Excel, banka ekranı ve muhasebe programı raporları",
    )


def _source() -> list[RetrievedChunk]:
    return [
        RetrievedChunk(
            chunk=TextChunk(
                source_name="mvp_rehberi.md",
                file_type=".md",
                page_number=None,
                chunk_index=1,
                text=(
                    "Müşteri problem görüşmesi, değer önerisi, MVP deney, pilot, "
                    "metrik, başarı eşiği ve alternatif kanıtı birlikte değerlendirilir."
                ),
            ),
            similarity=0.42,
        )
    ]


def _workspace(context: IdeaContext | None = None):
    selected_context = context or _context()
    sources = _source()
    report = RuleBasedAnalysisGenerator().generate(selected_context, sources)
    insights = build_local_ai_insights(selected_context, report, sources)
    blueprint = build_mvp_blueprint(selected_context, report, insights)
    return selected_context, report, insights, blueprint


def test_blueprint_contains_scope_acceptance_architecture_and_roadmap() -> None:
    """Ürün planı MVP teslimi için gerekli tüm yapılandırılmış alanları taşımalıdır."""

    _, _, _, blueprint = _workspace()

    assert blueprint.archetype == "Finans operasyon ürünü"
    assert "nakit açığı" in blueprint.north_star_metric
    assert len(blueprint.must_have) == 4
    assert len(blueprint.out_of_scope) == 4
    assert len(blueprint.acceptance_criteria) == 5
    assert len(blueprint.technical_plan) == 5
    assert len(blueprint.roadmap) == 4
    assert len(blueprint.launch_checklist) == 5
    assert all(stage.decision_gate for stage in blueprint.roadmap)


@pytest.mark.parametrize(
    ("idea", "expected_archetype"),
    [
        (
            "Restoran POS satışından ertesi gün talep ve israf planlayan panel",
            "Operasyon ve talep planlama ürünü",
        ),
        (
            "Öğrenci kampanya ve kuponlarını haritada gösteren platform",
            "İki taraflı keşif ve aktivasyon ürünü",
        ),
        (
            "Yapay zekâ ile aday yetkinliği sınıflandıran açıklanabilir araç",
            "Açıklanabilir AI karar destek ürünü",
        ),
        (
            "Freelance çalışanların haftalık işlerini planlayan basit uygulama",
            "Dikey iş akışı ürünü",
        ),
    ],
)
def test_blueprint_selects_contextual_product_archetype(
    idea: str,
    expected_archetype: str,
) -> None:
    """Farklı fikirler aynı genel kapsam metnini değil bağlamsal ürün tipini seçmelidir."""

    context = IdeaContext(
        idea=idea,
        target_customer="İstanbul'daki belirli bir pilot kullanıcı grubu",
        problem="Kullanıcılar tekrarlanan çekirdek işlerini takip etmekte zorlanıyor",
        alternatives="Excel ve manuel takip",
    )
    _, _, _, blueprint = _workspace(context)

    assert blueprint.archetype == expected_archetype


def test_all_seven_copilot_actions_generate_distinct_structured_outputs() -> None:
    """Arayüzdeki her AI düğmesi gerçek ve farklı bir çıktı üretmelidir."""

    context, report, insights, blueprint = _workspace()
    responses = [
        run_copilot_action(
            action.action_id,
            context,
            report,
            insights,
            blueprint,
        )
        for action in COPILOT_ACTIONS
    ]

    assert len(responses) == 7
    assert len({response.title for response in responses}) == 7
    assert all(response.summary for response in responses)
    assert all(response.bullets for response in responses)
    assert all(response.next_action for response in responses)
    assert {response.action_id for response in responses} == {
        action.action_id for action in COPILOT_ACTIONS
    }


def test_evidence_copilot_preserves_real_source_identity_and_similarity() -> None:
    """Kanıt sentezi gerçek kaynak kimliğini ve ölçülen benzerliği korumalıdır."""

    context, report, insights, blueprint = _workspace()
    response = run_copilot_action(
        "evidence",
        context,
        report,
        insights,
        blueprint,
        sources=_source(),
    )

    assert response.action_id == "evidence"
    assert "mvp_rehberi.md" in response.bullets[0]
    assert "42.0" in response.bullets[0]
    assert "uydur" not in response.bullets[0].casefold()


def test_full_copilot_package_contains_every_ai_output() -> None:
    """Tek paket üretimi yedi AI aracının tamamını indirilebilir metinde birleştirmelidir."""

    context, report, insights, blueprint = _workspace()
    package = build_copilot_package(
        context,
        report,
        insights,
        blueprint,
        sources=_source(),
    )

    assert package.startswith("# FikirRadar · Tam AI Çalışma Paketi")
    assert package.count("\n---\n") == len(COPILOT_ACTIONS) - 1
    for action in COPILOT_ACTIONS:
        response = run_copilot_action(
            action.action_id,
            context,
            report,
            insights,
            blueprint,
            sources=_source(),
        )
        assert f"# {response.title}" in package
        assert response.next_action in copilot_response_markdown(response)


def test_experiment_copilot_prioritizes_weakest_score_and_real_experiments() -> None:
    """Deney pilotu en zayıf kriteri ve rapordaki gerçek deneyleri kullanmalıdır."""

    context, report, insights, blueprint = _workspace()
    weakest = min(report.scores, key=lambda item: (item.score, item.criterion))

    response = run_copilot_action(
        "experiment",
        context,
        report,
        insights,
        blueprint,
    )

    assert weakest.criterion in response.title
    assert len(response.bullets) == len(report.mvp_experiments)
    assert response.bullets[0].startswith("P1 · ")
    assert "Değer önerisine yönelik ilk talebi" in response.bullets[0]


@pytest.mark.parametrize(
    ("weakest_criterion", "expected_first_experiment"),
    [
        ("Problem netliği", "Problem sıklığını doğrulamak"),
        ("Hedef kitle netliği", "Problem sıklığını doğrulamak"),
        ("Uygulanabilirlik", "Çekirdek sonucun tekrar kullanım"),
        ("Farklılaşma potansiyeli", "Değer önerisine yönelik ilk talebi"),
        ("Doğrulanabilirlik", "Değer önerisine yönelik ilk talebi"),
    ],
)
def test_experiment_priority_really_changes_with_weakest_criterion(
    weakest_criterion: str,
    expected_first_experiment: str,
) -> None:
    """Deney sırası yalnız başlıkta değil, kriterle ilgili ilk deneyde de değişmelidir."""

    context, report, _, _ = _workspace()
    scores = [
        ScoreDetail(
            score.criterion,
            1 if score.criterion == weakest_criterion else 8,
            score.reason,
        )
        for score in report.scores
    ]
    report = replace(report, scores=scores)
    insights = build_local_ai_insights(context, report, _source())
    blueprint = build_mvp_blueprint(context, report, insights)

    response = run_copilot_action(
        "experiment",
        context,
        report,
        insights,
        blueprint,
    )

    assert response.bullets[0].startswith("P1 · ")
    assert expected_first_experiment in response.bullets[0]


def test_empty_and_short_report_lists_keep_every_action_and_package_operational() -> None:
    """Eksik üretici çıktısı yedi aracın veya birleşik paketin çökmesine yol açmamalıdır."""

    context, report, _, _ = _workspace()
    sparse_report: AnalysisReport = replace(
        report,
        risks=["Tek mevcut risk"],
        interview_questions=[],
        mvp_experiments=[],
        scores=[],
    )
    insights = build_local_ai_insights(context, sparse_report, [])
    blueprint = build_mvp_blueprint(context, sparse_report, insights)

    responses = [
        run_copilot_action(
            action.action_id,
            context,
            sparse_report,
            insights,
            blueprint,
            sources=[],
        )
        for action in COPILOT_ACTIONS
    ]
    package = build_copilot_package(
        context,
        sparse_report,
        insights,
        blueprint,
        sources=[],
    )

    assert len(responses) == 7
    assert all(response.summary for response in responses)
    assert all(response.bullets for response in responses)
    assert all(response.next_action for response in responses)
    assert any("P1 · " in item for item in responses[2].bullets)
    assert len(responses[3].bullets) == 3
    assert package.count("\n---\n") == 6


def test_archetype_uses_full_context_without_broad_demand_or_business_matches() -> None:
    """Bağlam sinyali kullanılmalı; tek başına işletme/talep sözcüğü yanlış tipe yetmemelidir."""

    finance_context = IdeaContext(
        idea="KOBİ işletmeleri için sade bir operasyon dashboardu",
        target_customer="Finans ekibi olmayan küçük şirketler",
        problem="Banka ekstresi ile fatura kayıtları eşleşmediği için nakit açığı geç görülüyor",
        alternatives="Excel",
    )
    generic_context = IdeaContext(
        idea="B2B talep toplama ve takip portalı",
        target_customer="KOBİ satış ekipleri",
        problem="Gelen istekler e-postada kayboluyor",
        alternatives="Excel",
    )

    assert _workspace(finance_context)[3].archetype == "Finans operasyon ürünü"
    assert _workspace(generic_context)[3].archetype == "Dikey iş akışı ürünü"


def test_evidence_deduplication_selects_strongest_chunk_deterministically() -> None:
    """Aynı belge/sayfa kimliğinde giriş sırası değil en yüksek benzerlik korunmalıdır."""

    context, report, _, _ = _workspace()
    weak = RetrievedChunk(
        TextChunk("aynı.md", ".md", None, 1, "Daha zayıf metodolojik parça"),
        0.11,
    )
    strong = RetrievedChunk(
        TextChunk("aynı.md", ".md", None, 2, "Daha güçlü metodolojik parça"),
        0.81,
    )
    insights = build_local_ai_insights(context, report, [weak, strong])
    blueprint = build_mvp_blueprint(context, report, insights)

    first = run_copilot_action(
        "evidence",
        context,
        report,
        insights,
        blueprint,
        sources=[weak, strong],
    )
    second = run_copilot_action(
        "evidence",
        context,
        report,
        insights,
        blueprint,
        sources=[strong, weak],
    )

    assert first == second
    assert len(first.bullets) == 1
    assert "%81.0" in first.bullets[0]
    assert "Daha güçlü" in first.bullets[0]
    assert first.next_action.startswith("Bu kaynağın")


def test_unknown_copilot_action_is_rejected() -> None:
    """Tanımsız bir AI aksiyonu sessizce yanlış çıktı üretmemelidir."""

    context, report, insights, blueprint = _workspace()

    with pytest.raises(ValueError, match="Bilinmeyen AI Copilot"):
        run_copilot_action(
            "unknown",
            context,
            report,
            insights,
            blueprint,
        )
