"""Markdown rapor dışa aktarma katmanı için birim testleri."""

from dataclasses import replace
import json

from src.analyzer import RuleBasedAnalysisGenerator
from src.models import (
    AnalysisReport,
    IdeaContext,
    RetrievedChunk,
    ScoreDetail,
    TextChunk,
)
from src.report_exporter import (
    average_score,
    build_json_report,
    build_markdown_report,
    json_report_filename,
    report_filename,
    report_identifier,
    validation_decision,
)


def _context() -> IdeaContext:
    return IdeaContext(
        idea="Üniversite öğrencileri için yerel kampanya platformu",
        target_customer="18-25 yaş kampüs çevresindeki üniversite öğrencileri",
        problem="Öğrenciler güncel ve uygun kampanyaları kolayca bulamıyor",
        alternatives="Sosyal medya hesapları ve kupon uygulamaları",
    )


def _sources() -> list[RetrievedChunk]:
    return [
        RetrievedChunk(
            chunk=TextChunk(
                source_name="deger_onerisi_rehberi.md",
                file_type=".md",
                page_number=None,
                chunk_index=1,
                text="Değer önerisi müşterinin önemli bir sonucunu açıklar.",
            ),
            similarity=0.41,
        ),
        RetrievedChunk(
            chunk=TextChunk(
                source_name="deger_onerisi_rehberi.md",
                file_type=".md",
                page_number=None,
                chunk_index=2,
                text="İkinci ve daha zayıf eşleşen parça.",
            ),
            similarity=0.20,
        ),
        RetrievedChunk(
            chunk=TextChunk(
                source_name="staj_rehberi.pdf",
                file_type=".pdf",
                page_number=4,
                chunk_index=3,
                text="Çalışan MVP için test, dokümantasyon ve canlı demo gerekir.",
            ),
            similarity=0.35,
        ),
    ]


def test_report_identifier_is_stable_and_context_specific() -> None:
    """Aynı bağlam aynı kodu, değişen bağlam farklı kodu üretmelidir."""

    context = _context()
    changed = IdeaContext(
        idea=f"{context.idea} mobil",
        target_customer=context.target_customer,
        problem=context.problem,
        alternatives=context.alternatives,
    )

    assert report_identifier(context) == report_identifier(context)
    assert report_identifier(context).startswith("FR-")
    assert len(report_identifier(context)) == 19
    assert report_identifier(context) != report_identifier(changed)


def test_report_identifier_normalizes_internal_whitespace() -> None:
    """Aynı semantik bağlam yalnızca boşluk farkıyla yeni çalışma kimliği üretmemelidir."""

    context = _context()
    whitespace_variant = IdeaContext(
        idea=f"  {context.idea.replace(' ', '   ')}  ",
        target_customer=f"{context.target_customer}\n",
        problem=context.problem,
        alternatives=context.alternatives,
    )

    assert report_identifier(whitespace_variant) == report_identifier(context)


def test_report_filename_is_safe_and_readable() -> None:
    """Dosya adı boşluk veya Türkçe dosya sistemi riski taşımamalıdır."""

    filename = report_filename(_context())

    assert filename.startswith("fikirradar-universite-ogrencileri")
    assert filename.endswith(".md")
    assert " " not in filename
    assert all(character.isascii() for character in filename)
    assert json_report_filename(_context()).endswith(".json")


def test_average_and_decision_bands_are_deterministic() -> None:
    """Karar özeti ortalama skora göre kararlı bir ürün mesajı vermelidir."""

    strong = [ScoreDetail(f"Kriter {index}", 8, "Gerekçe") for index in range(5)]
    medium = [ScoreDetail(f"Kriter {index}", 6, "Gerekçe") for index in range(5)]
    weak = [ScoreDetail(f"Kriter {index}", 4, "Gerekçe") for index in range(5)]

    assert average_score(strong) == 8.0
    assert validation_decision(strong)[0] == "Saha testine hazır"
    assert validation_decision(medium)[0] == "Kontrollü teste hazır"
    assert validation_decision(weak)[0] == "Önce odağı daraltın"
    assert average_score([]) == 0.0


def test_markdown_report_contains_complete_analysis_and_deduplicated_sources() -> None:
    """İndirilen rapor tüm zorunlu bölümleri ve gerçek kaynakları taşımalıdır."""

    context = _context()
    sources = _sources()
    report = RuleBasedAnalysisGenerator().generate(context, sources)

    exported = build_markdown_report(context, report, sources)
    source_section = exported.split("## Kullanılan kaynaklar", maxsplit=1)[1]

    assert "# FikirRadar Girişim Doğrulama Raporu" in exported
    assert report_identifier(context) in exported
    assert context.idea in exported
    assert "## E. En riskli varsayım" in exported
    assert "## Yerel AI içgörüleri" in exported
    assert "### AI koç önerileri" in exported
    assert "### Metodolojik kaynak kapsamı" in exported
    assert "### 7 günlük doğrulama sprinti" in exported
    assert "## MVP uygulama planı" in exported
    assert "### Dört haftalık yol haritası" in exported
    assert "## AI Copilot çalışma paketi" in exported
    assert exported.count("### AI · ") == 7
    assert "### AI · Kanıt Sentezi" in exported
    assert "### AI · Görüşme Tasarımcısı" in exported
    assert "**Kuzey yıldızı metriği:**" in exported
    assert "**AI metodolojik kaynak ilgisi:**" in exported
    assert "## G. Müşteri görüşmesi soruları" in exported
    assert "## H. MVP deneyleri" in exported
    assert "| Kriter | Puan | Gerekçe |" in exported
    assert source_section.count("### deger_onerisi_rehberi.md") == 1
    assert "### staj_rehberi.pdf, sayfa 4" in source_section
    assert "## Sınırlılık ve etik notu" in exported


def test_markdown_report_explains_missing_source_evidence() -> None:
    """Kaynak bulunmadığında rapor uydurma referans üretmemelidir."""

    context = _context()
    report = RuleBasedAnalysisGenerator().generate(context, [])

    exported = build_markdown_report(context, report, [])

    assert report.source_note in exported
    assert "**AI metodolojik kaynak ilgisi:** %0" in exported
    assert "Güçlü ortak kavram bulunamadı" in exported
    assert "benzerlik " not in exported.split(
        "## Kullanılan kaynaklar",
        maxsplit=1,
    )[1]


def test_markdown_table_escapes_pipe_characters() -> None:
    """Kullanıcı benzeri ayraçlar Markdown puan tablosunu bozmamalıdır."""

    context = _context()
    report = AnalysisReport(
        summary="Özet",
        problem_definition="Problem",
        target_analysis="Hedef",
        value_proposition="Değer",
        riskiest_assumption="Varsayım",
        risks=["Risk 1", "Risk 2", "Risk 3"],
        interview_questions=["Soru 1"],
        mvp_experiments=["Deney 1"],
        next_step="Adım",
        scores=[ScoreDetail("Netlik | kapsam", 7, "Açık | ölçülebilir")],
        source_note="Kaynak yok",
    )

    exported = build_markdown_report(context, report, [])

    assert "Netlik \\| kapsam" in exported
    assert "Açık \\| ölçülebilir" in exported


def test_markdown_export_neutralizes_html_and_heading_injection() -> None:
    """Kullanıcı metni indirilen raporda HTML veya yeni bölüm enjekte etmemelidir."""

    context = IdeaContext(
        idea="<script>alert('x')</script>\n# Sahte bölüm",
        target_customer="Yerel pilot kullanıcılar",
        problem="Kayıt akışı güvenli biçimde denenemiyor",
        alternatives="Manuel süreç",
    )
    report = RuleBasedAnalysisGenerator().generate(context, [])

    exported = build_markdown_report(context, report, [])

    assert "<script>" not in exported
    assert "&lt;script&gt;" in exported
    assert "\n# Sahte bölüm" not in exported


def test_json_report_is_structured_utf8_and_source_deduplicated() -> None:
    """JSON çıktısı tüm çalışma alanını makinece okunabilir biçimde taşımalıdır."""

    context = _context()
    sources = _sources()
    report = RuleBasedAnalysisGenerator().generate(context, sources)

    exported = build_json_report(context, report, sources)
    payload = json.loads(exported)

    assert payload["schema_version"] == "2.0"
    assert payload["report_code"] == report_identifier(context)
    assert payload["context"]["idea"] == context.idea
    assert payload["local_ai"]["evidence_strength"] >= 0
    assert len(payload["mvp_blueprint"]["roadmap"]) == 4
    assert len(payload["mvp_blueprint"]["acceptance_criteria"]) == 5
    assert len(payload["ai_copilot"]) == 7
    assert {item["action_id"] for item in payload["ai_copilot"]} >= {
        "evidence",
        "interview",
    }
    assert len(payload["sources"]) == 2
    assert "öğrencileri" in exported


def test_sparse_report_still_exports_all_ai_actions_to_markdown_and_json() -> None:
    """Eksik liste alanları tam AI paketini ve iki dışa aktarım biçimini bozmamalıdır."""

    context = _context()
    report = RuleBasedAnalysisGenerator().generate(context, [])
    sparse_report = replace(
        report,
        risks=[],
        interview_questions=[],
        mvp_experiments=[],
        scores=[],
    )

    markdown = build_markdown_report(context, sparse_report, [])
    payload = json.loads(build_json_report(context, sparse_report, []))

    assert markdown.count("### AI · ") == 7
    assert "P1 · " in markdown
    assert len(payload["ai_copilot"]) == 7
    assert all(item["summary"] for item in payload["ai_copilot"])
    assert all(item["bullets"] for item in payload["ai_copilot"])
    assert len(payload["mvp_blueprint"]["acceptance_criteria"]) == 5


def test_source_export_selects_strongest_chunk_independent_of_input_order() -> None:
    """Belge/sayfa tekilleştirmesi ilk parçayı değil en güçlü parçayı korumalıdır."""

    context = _context()
    weak = RetrievedChunk(
        TextChunk("aynı.md", ".md", None, 1, "Zayıf parça"),
        0.11,
    )
    strong = RetrievedChunk(
        TextChunk("aynı.md", ".md", None, 2, "Güçlü parça"),
        0.91,
    )
    report = RuleBasedAnalysisGenerator().generate(context, [strong, weak])

    first = json.loads(build_json_report(context, report, [weak, strong]))
    second = json.loads(build_json_report(context, report, [strong, weak]))

    assert first["sources"] == second["sources"]
    assert first["sources"] == [
        {
            "chunk_index": 2,
            "file_type": ".md",
            "page_number": None,
            "similarity": 0.91,
            "source_name": "aynı.md",
        }
    ]
