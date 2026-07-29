"""Analiz sonucunu taşınabilir ve deterministik Markdown raporuna dönüştürür."""

from dataclasses import asdict
from hashlib import sha256
from html import escape as escape_html
import json
from math import isfinite
from unicodedata import normalize

from .ai_copilot import (
    COPILOT_ACTIONS,
    MVPBlueprint,
    build_mvp_blueprint,
    run_copilot_action,
)
from .ai_insights import LocalAIInsights, build_local_ai_insights
from .config import APP_VERSION, SOURCE_PREVIEW_LENGTH
from .models import AnalysisReport, IdeaContext, RetrievedChunk, ScoreDetail


def report_identifier(context: IdeaContext) -> str:
    """Kullanıcı bağlamından kişisel veri saklamayan kısa bir rapor kodu üretir."""

    normalized_fields = (
        " ".join(normalize("NFKC", value).split())
        for value in (
            context.idea,
            context.target_customer,
            context.problem,
            context.alternatives,
        )
    )
    fingerprint = "\x1f".join(normalized_fields)
    digest = sha256(fingerprint.encode("utf-8")).hexdigest()[:16].upper()
    return f"FR-{digest}"


def average_score(scores: list[ScoreDetail]) -> float:
    """Skor kartlarının aritmetik ortalamasını güvenli biçimde hesaplar."""

    if not scores:
        return 0.0
    return sum(item.score for item in scores) / len(scores)


def validation_decision(scores: list[ScoreDetail]) -> tuple[str, str]:
    """Ortalama skoru kullanıcıya eylem odaklı bir karar bandı olarak açıklar."""

    value = average_score(scores)
    if value >= 8:
        return (
            "Saha testine hazır",
            "Bağlam yeterince net. Yeni özellik eklemeden en riskli varsayımı gerçek kullanıcı davranışıyla sınayın.",
        )
    if value >= 6:
        return (
            "Kontrollü teste hazır",
            "Fikir test edilebilir durumda. İlk deneyden önce düşük puanlı kriteri bir kademe netleştirin.",
        )
    return (
        "Önce odağı daraltın",
        "Müşteri, problem veya fark ifadesini keskinleştirip ardından küçük bir talep testi tasarlayın.",
    )


def _markdown_cell(value: str) -> str:
    """Markdown tablo hücresinde satır ve ayraç bozulmasını önler."""

    return " ".join(value.split()).replace("|", "\\|")


def _markdown_text(value: str) -> str:
    """Kullanıcı veya kaynak metninin rapor yapısını/HTML yüzeyini bozmasını önler."""

    cleaned = " ".join(value.split())
    if cleaned.startswith(("#", ">", "-", "+", "*", "`")):
        cleaned = f"\\{cleaned}"
    return escape_html(cleaned, quote=False)


def _unique_sources(
    sources: list[RetrievedChunk],
) -> list[RetrievedChunk]:
    """Her belge/sayfa kimliğinin en güçlü eşleşmesini kararlı biçimde tutar."""

    seen: set[tuple[str, int | None]] = set()
    unique: list[RetrievedChunk] = []
    ordered = sorted(
        sources,
        key=lambda source: (
            -source.similarity
            if isfinite(source.similarity)
            else float("inf"),
            source.chunk.source_name.casefold(),
            (
                source.chunk.page_number
                if source.chunk.page_number is not None
                else -1
            ),
            source.chunk.chunk_index,
            source.chunk.text,
        ),
    )
    for source in ordered:
        identity = (source.chunk.source_name, source.chunk.page_number)
        if identity in seen:
            continue
        seen.add(identity)
        unique.append(source)
    return unique


def _slug(value: str, limit: int = 42) -> str:
    """Dosya adı için Türkçe metni güvenli ASCII slug biçimine getirir."""

    transliterated = (
        normalize("NFKD", value)
        .encode("ascii", "ignore")
        .decode("ascii")
        .casefold()
    )
    characters = [
        character if character.isalnum() else "-"
        for character in transliterated
    ]
    compact = "-".join(filter(None, "".join(characters).split("-")))
    return compact[:limit].strip("-") or "girisim-fikri"


def report_filename(context: IdeaContext) -> str:
    """Rapor için kararlı, güvenli ve okunabilir bir dosya adı üretir."""

    return f"fikirradar-{_slug(context.idea)}-{report_identifier(context).casefold()}.md"


def json_report_filename(context: IdeaContext) -> str:
    """Makinece okunabilir çalışma alanı çıktısı için güvenli dosya adı üretir."""

    return f"fikirradar-{_slug(context.idea)}-{report_identifier(context).casefold()}.json"


def build_markdown_report(
    context: IdeaContext,
    report: AnalysisReport,
    sources: list[RetrievedChunk],
    ai_insights: LocalAIInsights | None = None,
    blueprint: MVPBlueprint | None = None,
) -> str:
    """Tam analiz sonucunu UTF-8 uyumlu Markdown belgesine dönüştürür."""

    report_code = report_identifier(context)
    score_average = average_score(report.scores)
    decision_title, decision_detail = validation_decision(report.scores)
    unique_sources = _unique_sources(sources)
    insights = ai_insights or build_local_ai_insights(context, report, sources)
    product_plan = blueprint or build_mvp_blueprint(context, report, insights)

    lines = [
        "# FikirRadar Girişim Doğrulama Raporu",
        "",
        f"**Rapor kodu:** {report_code}  ",
        f"**FikirRadar sürümü:** {APP_VERSION}  ",
        f"**Doğrulama kararı:** {decision_title}  ",
        f"**Ortalama skor:** {score_average:.1f}/10",
        "",
        f"> {decision_detail}",
        "",
        "## Yerel AI içgörüleri",
        "",
        f"- **AI girdi netliği:** %{insights.input_quality}",
        (
            f"- **AI metodolojik kaynak ilgisi:** %{insights.evidence_strength} "
            f"({insights.evidence_label})"
        ),
        f"- **AI karar kapısı:** {insights.decision_gate}",
        (
            "- **Ortak anahtar kavramlar:** "
            + (
                ", ".join(insights.key_terms)
                if insights.key_terms
                else "Güçlü ortak kavram bulunamadı"
            )
        ),
        "",
        "### AI koç önerileri",
        "",
    ]
    lines.extend(
        f"{index}. {suggestion}"
        for index, suggestion in enumerate(insights.coach_suggestions, 1)
    )
    lines.extend(["", "### Metodolojik kaynak kapsamı", ""])
    lines.extend(
        (
            f"- **{signal.name}:** %{signal.score} · {signal.status} — "
            f"{signal.detail}"
        )
        for signal in insights.coverage
    )
    lines.extend(["", "### 7 günlük doğrulama sprinti", ""])
    lines.extend(
        f"{index}. {action}"
        for index, action in enumerate(insights.action_plan, 1)
    )
    lines.extend(
        [
            "",
            f"> {insights.method_note}",
            "",
            "## MVP uygulama planı",
            "",
            f"- **Ürün tipi:** {product_plan.archetype}",
            f"- **Çekirdek vaat:** {product_plan.core_promise}",
            f"- **Kuzey yıldızı metriği:** {product_plan.north_star_metric}",
            "",
            "### İlk sürümde zorunlu",
            "",
        ]
    )
    lines.extend(f"- {item}" for item in product_plan.must_have)
    lines.extend(["", "### Şimdilik kapsam dışında", ""])
    lines.extend(f"- {item}" for item in product_plan.out_of_scope)
    lines.extend(["", "### Kabul kriterleri", ""])
    lines.extend(
        f"{index}. {item}"
        for index, item in enumerate(product_plan.acceptance_criteria, 1)
    )
    lines.extend(["", "### Dört haftalık yol haritası", ""])
    for stage in product_plan.roadmap:
        lines.extend(
            [
                f"#### {stage.timebox} · {stage.title}",
                "",
                f"- **Amaç:** {stage.objective}",
                f"- **Teslim:** {stage.deliverable}",
                f"- **Karar kapısı:** {stage.decision_gate}",
                "",
            ]
        )
    lines.extend(
        [
            "## AI Copilot çalışma paketi",
            "",
            (
                "Aşağıdaki yedi çıktı aynı bağlamdan, tamamen yerel ve açıklanabilir "
                "karar kurallarıyla üretilmiştir."
            ),
            "",
        ]
    )
    for action in COPILOT_ACTIONS:
        response = run_copilot_action(
            action.action_id,
            context,
            report,
            insights,
            product_plan,
            sources=sources,
        )
        lines.extend(
            [
                f"### {action.label}",
                "",
                _markdown_text(response.summary),
                "",
                *(f"- {_markdown_text(item)}" for item in response.bullets),
                "",
                f"**Sonraki aksiyon:** {_markdown_text(response.next_action)}",
                "",
            ]
        )
    lines.extend(
        [
            "## Kullanıcı bağlamı",
            "",
            f"- **Girişim fikri:** {_markdown_text(context.idea)}",
            f"- **Hedef müşteri:** {_markdown_text(context.target_customer)}",
            f"- **Problem:** {_markdown_text(context.problem)}",
            (
                f"- **Mevcut alternatifler:** {_markdown_text(context.alternatives)}"
                if context.alternatives
                else "- **Mevcut alternatifler:** Belirtilmedi"
            ),
            "",
            "## A. Fikrin kısa özeti",
            "",
            _markdown_text(report.summary),
            "",
            "## B. Problem tanımı",
            "",
            _markdown_text(report.problem_definition),
            "",
            "## C. Hedef müşteri analizi",
            "",
            _markdown_text(report.target_analysis),
            "",
            "## D. Değer önerisi",
            "",
            _markdown_text(report.value_proposition),
            "",
            "## E. En riskli varsayım",
            "",
            _markdown_text(report.riskiest_assumption),
            "",
            "## F. Temel riskler",
            "",
        ]
    )
    lines.extend(
        f"{index}. {_markdown_text(risk)}"
        for index, risk in enumerate(report.risks, 1)
    )
    lines.extend(["", "## G. Müşteri görüşmesi soruları", ""])
    lines.extend(
        f"{index}. {_markdown_text(question)}"
        for index, question in enumerate(report.interview_questions, 1)
    )
    lines.extend(["", "## H. MVP deneyleri", ""])
    lines.extend(
        f"{index}. {_markdown_text(experiment)}"
        for index, experiment in enumerate(report.mvp_experiments, 1)
    )
    lines.extend(
        [
            "",
            "## I. Sonraki adım",
            "",
            _markdown_text(report.next_step),
            "",
            "## J. Puanlama",
            "",
            "| Kriter | Puan | Gerekçe |",
            "|---|---:|---|",
        ]
    )
    lines.extend(
        (
            f"| {_markdown_cell(item.criterion)} | {item.score}/10 | "
            f"{_markdown_cell(item.reason)} |"
        )
        for item in report.scores
    )
    lines.extend(["", "## Kullanılan kaynaklar", ""])
    if unique_sources:
        for source in unique_sources:
            chunk = source.chunk
            page = (
                f", sayfa {chunk.page_number}"
                if chunk.page_number is not None
                else ""
            )
            preview = " ".join(
                chunk.text[:SOURCE_PREVIEW_LENGTH].strip().split()
            )
            if len(chunk.text) > SOURCE_PREVIEW_LENGTH:
                preview = f"{preview}..."
            lines.extend(
                [
                    (
                        f"### {_markdown_text(chunk.source_name)}{page} "
                        f"— benzerlik {source.similarity:.1%}"
                    ),
                    "",
                    _markdown_text(preview),
                    "",
                ]
            )
    else:
        lines.extend([_markdown_text(report.source_note), ""])
    lines.extend(
        [
            "## Sınırlılık ve etik notu",
            "",
            (
                "Bu rapor kesin yatırım veya başarı tahmini değildir. "
                "Kural tabanlı göstergeler, yerel belgeler ve kullanıcı bağlamı "
                "üzerinden bir sonraki doğrulama adımını seçmeye yardımcı olur; "
                "gerçek müşteri görüşmelerinin ve saha testlerinin yerini tutmaz."
            ),
            "",
            (
                "FikirRadar bu raporu indirme anında bellekte üretir; kullanıcı "
                "girdilerini ayrı bir geçmiş veya uzak serviste saklamaz."
            ),
            "",
        ]
    )
    return "\n".join(lines)


def build_json_report(
    context: IdeaContext,
    report: AnalysisReport,
    sources: list[RetrievedChunk],
    ai_insights: LocalAIInsights | None = None,
    blueprint: MVPBlueprint | None = None,
) -> str:
    """Tam çalışma alanını entegrasyona uygun, deterministik JSON'a dönüştürür."""

    insights = ai_insights or build_local_ai_insights(context, report, sources)
    product_plan = blueprint or build_mvp_blueprint(context, report, insights)
    payload = {
        "schema_version": "2.0",
        "report_code": report_identifier(context),
        "app_version": APP_VERSION,
        "context": asdict(context),
        "analysis": asdict(report),
        "local_ai": asdict(insights),
        "mvp_blueprint": asdict(product_plan),
        "ai_copilot": [
            asdict(
                run_copilot_action(
                    action.action_id,
                    context,
                    report,
                    insights,
                    product_plan,
                    sources=sources,
                )
            )
            for action in COPILOT_ACTIONS
        ],
        "sources": [
            {
                "source_name": source.chunk.source_name,
                "file_type": source.chunk.file_type,
                "page_number": source.chunk.page_number,
                "chunk_index": source.chunk.chunk_index,
                "similarity": round(source.similarity, 6),
            }
            for source in _unique_sources(sources)
        ],
    }
    return json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True)
