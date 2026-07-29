"""FikirRadar Streamlit kullanıcı arayüzü."""

from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

from src.ai_copilot import (
    COPILOT_ACTIONS,
    MVPBlueprint,
    build_copilot_package,
    build_mvp_blueprint,
    copilot_response_markdown,
    run_copilot_action,
)
from src.ai_insights import LocalAIInsights, build_local_ai_insights
from src.analyzer import RuleBasedAnalysisGenerator
from src.config import (
    APP_DESCRIPTION,
    APP_TITLE,
    APP_VERSION,
    DATABASE_PATH,
    DOCUMENTS_DIR,
    MAX_INPUT_CHARS,
    MIN_SIMILARITY,
    SOURCE_PREVIEW_LENGTH,
    TOP_K,
)
from src.errors import user_error_message
from src.indexing import (
    ensure_document_index,
    rebuild_document_index,
)
from src.models import AnalysisReport, IdeaContext, RetrievedChunk
from src.retriever import TfidfRetriever
from src.report_exporter import (
    average_score,
    build_json_report,
    build_markdown_report,
    json_report_filename,
    report_filename,
    report_identifier,
    validation_decision,
)
from src.ui import (
    apply_theme,
    render_ai_capability_preview,
    render_ai_system_panel,
    render_decision_canvas,
    render_kicker,
    render_product_bar,
    render_rag_pipeline,
    render_steps,
    render_trust_strip,
)
from src.validation import validate_context

EXAMPLE_SCENARIOS = {
    "KampüsFırsat · Öğrenci kampanyaları": {
        "idea": (
            "Kampüs çevresindeki doğrulanmış yerel ve öğrenciye özel kampanyaları tek "
            "haritada toplayan; öğrencinin bütçe, mesafe ve kategori tercihine göre "
            "fırsatları hızlıca sıralayan, işletmelere de yalnızca gerçekleşen ziyaret "
            "ve kupon kullanımı üzerinden ölçülebilir sonuç sunan mobil platform."
        ),
        "target_customer": (
            "İlk segment İstanbul'da kampüse yürüyerek ulaşan, haftada en az iki kez "
            "dışarıda yemek yiyen ve aylık harcamasını takip eden 18-25 yaş arası "
            "üniversite öğrencileridir. Ödeyen müşteri tarafı ise kampüse 2 km "
            "mesafedeki bağımsız kafe ve hızlı servis restoranlarının işletmecileridir."
        ),
        "problem": (
            "Öğrenciler güncel kampanyayı bulmak için dağınık sosyal medya hesaplarını "
            "tek tek kontrol ediyor; kasaya geldiğinde kampanyanın bittiğini öğrenebiliyor "
            "ve fiyat karşılaştırmasına zaman kaybediyor. Küçük işletmeler ise hangi "
            "kampanyanın gerçek ziyaret ürettiğini ölçemediği için indirim bütçesini "
            "takipçi sayısı gibi zayıf göstergelere harcıyor."
        ),
        "alternatives": (
            "Instagram hikâyeleri, WhatsApp öğrenci grupları, Google Haritalar, genel "
            "kupon uygulamaları, işletmenin basılı broşürü ve kampanyasız satın alma. "
            "Bu seçenekler ya güncellik garantisi vermiyor ya da kampanya kaynaklı "
            "ziyareti işletme düzeyinde ölçmüyor."
        ),
    },
    "NakitPilot AI · KOBİ nakit akışı": {
        "idea": (
            "Küçük işletmenin banka ekstresi ve fatura kayıtlarını yerelde sınıflandırıp "
            "önümüzdeki 30 gündeki nakit açığı riskini açıklanabilir göstergelerle "
            "öngören; tahsilat önceliği, ödeme takvimi ve haftalık aksiyon listesi "
            "öneren yapay zekâ destekli finans operasyon asistanı."
        ),
        "target_customer": (
            "Aylık 100-1.000 fatura işleyen, ayrı bir finans ekibi olmayan, sahibi veya "
            "ön muhasebe çalışanı nakit takibini Excel ile yapan 5-30 çalışanlı hizmet "
            "ve hafif üretim KOBİ'leri. İlk pilot segment, vadeli satış oranı yüksek "
            "İstanbul merkezli B2B ajans ve atölyelerdir."
        ),
        "problem": (
            "İşletme sahibi vadesi yaklaşan tahsilat ve ödemeleri farklı dosyalardan "
            "topladığı için haftalık nakit pozisyonunu geç görüyor. Bu durum gecikme "
            "cezası, plansız kredi kullanımı ve kritik tedarikçi ödemesinin atlanmasına "
            "yol açıyor; mevcut tablo her gün manuel güncellenmediğinde hızla eskiyor."
        ),
        "alternatives": (
            "Excel şablonları, muhasebe programı raporları, banka ekranları, mali "
            "müşavirden dönemsel bilgi alma ve sahibin kişisel takvimi. Alternatifler "
            "geçmiş kaydı gösteriyor ancak yaklaşan açığın nedenini, güven düzeyini ve "
            "öncelikli aksiyonu aynı akışta açıklamıyor."
        ),
    },
    "MutfakSinyal AI · Restoran talep planlama": {
        "idea": (
            "Restoranın geçmiş satışları, gün, hava ve yerel etkinlik sinyallerinden "
            "ürün bazında ertesi gün talep aralığı üreten; şefe hazırlık miktarı ve "
            "satın alma önerisini gerekçesiyle gösteren, gerçekleşen israfla kendini "
            "haftalık olarak kalibre eden yapay zekâ destekli planlama paneli."
        ),
        "target_customer": (
            "Günde 150-600 adisyon kesen, 20-80 ürünlü menüsü bulunan ve hazırlık "
            "kararını hâlâ ustabaşı deneyimiyle veren 1-5 şubeli bağımsız restoranlar. "
            "İlk kullanıcı mutfak şefi; satın alma kararını veren işletme müdürü ise "
            "ödeyen ve başarı metriğini takip eden roldür."
        ),
        "problem": (
            "Şef ertesi gün hazırlık miktarını satış hareketini sistematik görmeden "
            "belirlediği için bazı ürünler servis ortasında tükenirken bazıları gün "
            "sonunda çöpe gidiyor. İsraf ürün bazında kaydedilmediğinden gerçek maliyet "
            "ve tahmin hatası bilinmiyor; karar kişiye bağımlı kalıyor."
        ),
        "alternatives": (
            "Şefin sezgisi, geçen haftanın aynı günü, POS cihazının temel satış raporu, "
            "Excel hazırlık listesi ve yüksek güvenlik stoğu. Bunlar dış sinyalleri, "
            "tahmin aralığını ve önerinin nedenini birleştirmediği için ekip öneriye "
            "güvenemiyor veya gereğinden fazla stok tutuyor."
        ),
    },
}
DEFAULT_EXAMPLE = next(iter(EXAMPLE_SCENARIOS))
FORM_KEYS = ("idea", "target_customer", "problem", "alternatives")


def rebuild_index() -> tuple[dict[str, int | str | None], list[str]]:
    """Belgeleri yeniden okuyup SQLite indeksini atomik olarak yeniler."""

    stats, warnings = rebuild_document_index(DOCUMENTS_DIR, DATABASE_PATH)
    load_retriever.clear()
    return stats, warnings


def ensure_index() -> tuple[dict[str, int | str | None], list[str]]:
    """İlk çalıştırmada boş veritabanını otomatik olarak indeksler."""

    return ensure_document_index(DOCUMENTS_DIR, DATABASE_PATH)


@st.cache_resource(show_spinner=False)
def load_retriever(database_token: int) -> TfidfRetriever:
    """Veritabanı değişene kadar TF-IDF matrisini bellekte önbelleğe alır."""

    del database_token
    return TfidfRetriever.from_database(DATABASE_PATH)


def database_token(path: Path) -> int:
    """Cache anahtarı olarak kullanılacak güvenli dosya değişim damgasını verir."""

    return path.stat().st_mtime_ns if path.exists() else 0


def fill_example() -> None:
    """Örnek fikri form alanlarına yerleştirir."""

    selected = st.session_state.get("example_scenario", DEFAULT_EXAMPLE)
    values = EXAMPLE_SCENARIOS.get(selected, EXAMPLE_SCENARIOS[DEFAULT_EXAMPLE])
    for key, value in values.items():
        st.session_state[key] = value
    st.session_state.pop("analysis_result", None)
    st.session_state.pop("copilot_action", None)
    st.session_state.pop("copilot_bundle", None)
    st.session_state.pop("copilot_completed_actions", None)
    st.session_state.pop("copilot_responses", None)


def start_ai_demo() -> None:
    """Seçili profesyonel örnekle uçtan uca AI çalışma alanını tek tıkla başlatır."""

    fill_example()
    st.session_state["auto_analyze"] = True


def start_new_analysis() -> None:
    """Formu ve mevcut raporu temizleyerek yeni bir doğrulama turu başlatır."""

    for key in FORM_KEYS:
        st.session_state[key] = ""
    st.session_state.pop("analysis_result", None)
    st.session_state.pop("copilot_action", None)
    st.session_state.pop("copilot_bundle", None)
    st.session_state.pop("copilot_completed_actions", None)
    st.session_state.pop("copilot_responses", None)
    st.session_state.pop("auto_analyze", None)
    st.session_state["analysis_reset_message"] = (
        "Yeni analiz alanı hazır. Önce hedef müşteriyi ve problemi netleştirin."
    )


def format_index_time(value: int | str | None) -> str:
    """UTC indeks zamanını kullanıcının yerel saatinde kısa biçimde gösterir."""

    if not value:
        return "Henüz indekslenmedi"
    try:
        parsed = datetime.fromisoformat(str(value))
    except ValueError:
        return "Zaman bilgisi okunamadı"
    return parsed.astimezone().strftime("%d.%m.%Y · %H:%M")


def record_analysis_history(
    context: IdeaContext,
    report: AnalysisReport,
) -> None:
    """Bu oturumdaki son analizleri kişisel veri kalıcılığı olmadan özetler."""

    code = report_identifier(context)
    history = list(st.session_state.get("analysis_history", []))
    entry = {
        "code": code,
        "idea": " ".join(context.idea.split())[:72],
        "score": round(average_score(report.scores), 1),
        "decision": validation_decision(report.scores)[0],
    }
    history = [item for item in history if item["code"] != code]
    history.insert(0, entry)
    st.session_state["analysis_history"] = history[:5]


def generate_analysis(
    context: IdeaContext,
) -> tuple[AnalysisReport, list[RetrievedChunk]]:
    """Doğrulanmış bağlam için retrieval ve analiz hattını tek yerde çalıştırır."""

    retriever = load_retriever(database_token(DATABASE_PATH))
    sources = retriever.search(
        context.as_query(),
        top_k=TOP_K,
        min_similarity=MIN_SIMILARITY,
    )
    report = RuleBasedAnalysisGenerator().generate(context, sources)
    return report, sources


def store_analysis_result(
    context: IdeaContext,
    report: AnalysisReport,
    sources: list[RetrievedChunk],
) -> None:
    """Yeni çalışma alanını kaydeder ve önceki Copilot seçimlerini güvenle sıfırlar."""

    st.session_state["analysis_result"] = (context, report, sources)
    st.session_state.pop("copilot_action", None)
    st.session_state.pop("copilot_bundle", None)
    st.session_state.pop("copilot_completed_actions", None)
    st.session_state.pop("copilot_responses", None)
    record_analysis_history(context, report)


def activate_copilot_action(
    action_id: str,
    context: IdeaContext,
    report: AnalysisReport,
    insights: LocalAIInsights,
    blueprint: MVPBlueprint,
    sources: list[RetrievedChunk],
) -> None:
    """Bir Copilot çıktısını başarıyla üretip seçili araç durumunu günceller."""

    response = run_copilot_action(
        action_id,
        context,
        report,
        insights,
        blueprint,
        sources=sources,
    )
    cached_responses = dict(st.session_state.get("copilot_responses", {}))
    cached_responses[action_id] = response
    completed_actions = list(
        dict.fromkeys(st.session_state.get("copilot_completed_actions", []))
    )
    if action_id not in completed_actions:
        completed_actions.append(action_id)
    st.session_state["copilot_responses"] = cached_responses
    st.session_state["copilot_completed_actions"] = completed_actions
    st.session_state["copilot_action"] = action_id
    st.session_state["copilot_bundle"] = False


def activate_full_copilot_package(
    context: IdeaContext,
    report: AnalysisReport,
    insights: LocalAIInsights,
    blueprint: MVPBlueprint,
    sources: list[RetrievedChunk],
) -> None:
    """Yedi Copilot aracını ürettikten sonra toplu çalışma paketini açar."""

    cached_responses = {
        action.action_id: run_copilot_action(
            action.action_id,
            context,
            report,
            insights,
            blueprint,
            sources=sources,
        )
        for action in COPILOT_ACTIONS
    }
    completed_actions = [action.action_id for action in COPILOT_ACTIONS]
    st.session_state["copilot_responses"] = cached_responses
    st.session_state["copilot_completed_actions"] = completed_actions
    st.session_state["copilot_action"] = COPILOT_ACTIONS[0].action_id
    st.session_state["copilot_bundle"] = True


def render_workspace_header(
    context: IdeaContext,
    report: AnalysisReport,
) -> None:
    """Sonuç modunda büyük tanıtım alanı yerine kompakt ürün üst çubuğu gösterir."""

    decision_title, _ = validation_decision(report.scores)
    with st.container(key="workspace_header"):
        title_column, status_column = st.columns(
            [2.3, 1],
            gap="large",
            vertical_alignment="center",
        )
        with title_column:
            render_kicker("AKTİF AI ÇALIŞMA ALANI")
            st.header("FikirRadar Komuta Merkezi")
            st.caption(
                f"{report_identifier(context)} · {_compact_ui(context.idea, 95)}"
            )
        with status_column:
            st.caption("DOĞRULAMA DURUMU")
            st.subheader(decision_title)
            st.caption("Yerel AI hazır · Oturum belleği")


def _compact_ui(value: str, limit: int) -> str:
    cleaned = " ".join(value.split())
    return f"{cleaned[:limit].rstrip()}…" if len(cleaned) > limit else cleaned


def render_idea_form(
    index_available: bool,
    compact: bool = False,
) -> tuple[bool, str, str, str, str]:
    """Başlangıç ve düzenleme modunda aynı doğrulanan fikir formunu gösterir."""

    with st.container(key="form_shell"):
        render_kicker("01 · BAĞLAMI TANIMLA")
        st.subheader(
            "Analiz girdilerini güncelleyin"
            if compact
            else "Fikrinizi dört başlıkta netleştirin"
        )
        st.caption(
            "Ne yaptığınızı anlatmaktan çok, kimin hangi problemi yaşadığını "
            "somutlaştırın. Yıldızlı alanlar zorunludur."
        )
        reset_message = st.session_state.pop("analysis_reset_message", None)
        if reset_message:
            st.success(reset_message)
        with st.form("idea_form"):
            input_left, input_right = st.columns(2, gap="large")
            with input_left:
                idea = st.text_area(
                    "Girişim fikri *",
                    key="idea",
                    height=135 if compact else 150,
                    max_chars=MAX_INPUT_CHARS,
                    placeholder=(
                        "Örnek: Kampüs çevresindeki öğrenci kampanyalarını "
                        "tek yerde gösteren bir web uygulaması..."
                    ),
                )
                problem = st.text_area(
                    "Çözülmek istenen problem *",
                    key="problem",
                    height=135 if compact else 150,
                    max_chars=MAX_INPUT_CHARS,
                    placeholder=(
                        "Bu kitle bugün hangi somut güçlüğü, ne sıklıkta yaşıyor?"
                    ),
                )
            with input_right:
                target_customer = st.text_area(
                    "Hedef müşteri kitlesi *",
                    key="target_customer",
                    height=135 if compact else 150,
                    max_chars=MAX_INPUT_CHARS,
                    placeholder=(
                        "Rol, yaş, davranış, konum veya ihtiyaçla daraltılmış "
                        "ilk segment..."
                    ),
                )
                alternatives = st.text_area(
                    "Mevcut alternatifler veya rakipler",
                    key="alternatives",
                    height=135 if compact else 150,
                    max_chars=MAX_INPUT_CHARS,
                    placeholder=(
                        "İnsanlar bugün hiçbir şey yapmamak dahil hangi "
                        "yöntemleri kullanıyor?"
                    ),
                )
            submitted = st.form_submit_button(
                "Analizi Güncelle" if compact else "Fikri Analiz Et",
                type="primary",
                width="stretch",
                disabled=not index_available,
            )

        example_picker, example_action, demo_action, helper_column = st.columns(
            [1.5, 1.0, 1.08, 1.5],
            vertical_alignment="center",
        )
        with example_picker:
            st.selectbox(
                "Detaylı örnek senaryo",
                options=list(EXAMPLE_SCENARIOS),
                key="example_scenario",
                help="Üç farklı sektör ve iş modeliyle analiz kalitesini deneyin.",
            )
        with example_action:
            st.button(
                "Örnek fikri forma doldur",
                on_click=fill_example,
                key=f"fill_example_{'compact' if compact else 'start'}",
                width="stretch",
            )
        with demo_action:
            st.button(
                "✦ AI Demoyu Çalıştır",
                on_click=start_ai_demo,
                key=f"run_ai_demo_{'compact' if compact else 'start'}",
                type="primary",
                width="stretch",
                disabled=not index_available,
                help="Seçili örneği analiz eder ve yedi çalışan AI aracını doğrudan açar.",
            )
        with helper_column:
            st.caption(
                "Formu düzenleyin veya örnekle uçtan uca çalışan AI komuta merkezini "
                "tek tıkla deneyin."
            )
        render_trust_strip()
    return submitted, idea, target_customer, problem, alternatives


def render_ai_insights(insights: LocalAIInsights) -> None:
    """Yerel AI sinyallerini açıklanabilir ve eyleme dönük bir panelde gösterir."""

    st.write("")
    with st.container(key="ai_overview"):
        render_kicker("YEREL AI İÇGÖRÜ MOTORU")
        st.subheader("Kanıtı karara, kararı uygulanabilir plana dönüştürün")
        st.caption(insights.method_note)

        with st.container(key="ai_metrics"):
            quality_column, evidence_column, coverage_column = st.columns(3)
            quality_column.metric(
                "AI girdi netliği",
                f"%{insights.input_quality}",
                help="Beş açıklanabilir doğrulama kriterinin normalize edilmiş ortalaması.",
            )
            evidence_column.metric(
                "Metodolojik kaynak ilgisi",
                f"%{insights.evidence_strength}",
                help=(
                    "Yerel rehberlerin fikir bağlamıyla yöntem düzeyindeki eşleşmesi; "
                    "müşteri talebi veya pazar kanıtı değildir."
                ),
            )
            coverage_column.metric(
                "Kapsanan alan",
                f"{sum(item.score >= 40 for item in insights.coverage)}/4",
                help="Problem, müşteri, değer ve deney alanlarından en az kısmi kanıt bulunanlar.",
            )

        with st.container(key="ai_decision_gate"):
            st.caption("AI KARAR KAPISI")
            st.subheader(insights.decision_gate.split(" · ", maxsplit=1)[0])
            st.write(
                insights.decision_gate.split(" · ", maxsplit=1)[-1]
            )
            st.caption(f"Kanıt yorumu: {insights.evidence_label}")

        coach_tab, coverage_tab, sprint_tab = st.tabs(
            ["AI koçu", "Kanıt kapsamı", "7 günlük sprint"]
        )
        with coach_tab:
            if insights.key_terms:
                st.caption("Fikir ve kaynaklarda kesişen anahtar kavramlar")
                st.write(" · ".join(insights.key_terms))
            else:
                st.info(
                    "Fikir ile yerel kaynaklar arasında güçlü ortak kavram bulunamadı. "
                    "Problem ve mevcut davranış bağlamını ayrıntılandırın."
                )
            for index, suggestion in enumerate(
                insights.coach_suggestions,
                start=1,
            ):
                with st.container(border=True, key=f"ai_coach_{index}"):
                    st.markdown(f"**{index:02d} · Koç önerisi**")
                    st.write(suggestion)

        with coverage_tab:
            st.caption(
                "Her sinyal, yalnızca getirilen gerçek belge parçalarında bulunan "
                "kavramlara dayanır."
            )
            for index, signal in enumerate(insights.coverage, start=1):
                with st.container(border=True, key=f"ai_coverage_{index}"):
                    label_column, status_column = st.columns([2, 1])
                    label_column.markdown(f"**{signal.name}**")
                    status_column.caption(f"{signal.status} · %{signal.score}")
                    st.progress(signal.score / 100)
                    st.caption(signal.detail)

        with sprint_tab:
            st.caption(
                "Analiz sonucunu yeni özellik listesine değil, yedi günlük saha "
                "öğrenme döngüsüne çevirir."
            )
            for index, action in enumerate(insights.action_plan, start=1):
                with st.container(border=True, key=f"ai_plan_{index}"):
                    st.write(action)


def render_copilot_center(
    context: IdeaContext,
    report: AnalysisReport,
    insights: LocalAIInsights,
    blueprint: MVPBlueprint,
    sources: list[RetrievedChunk],
) -> None:
    """Yedi yerel AI aracını tamamlanma ve toplu çıktı akışıyla sunar."""

    workspace_slug = report_identifier(context).lower()
    with st.container(key="copilot_center"):
        heading_column, package_column = st.columns(
            [2.4, 1],
            gap="large",
            vertical_alignment="bottom",
        )
        with heading_column:
            render_kicker("AI COPILOT · 7 UZMAN ARAÇ")
            st.subheader("Karar işinizi tek tıkla uzman AI görevine dönüştürün")
            st.caption(
                "Her araç aynı bağlamı farklı bir ürün kararına dönüştürür; kanıt sentezi "
                "gerçek kaynak adını, PDF sayfasını ve benzerlik yüzdesini korur."
            )
        with package_column:
            st.button(
                "✦ Tüm AI Paketini Üret",
                key="copilot_run_all",
                type="primary",
                width="stretch",
                on_click=activate_full_copilot_package,
                args=(context, report, insights, blueprint, sources),
                help="Yedi AI aracının tüm çıktılarını tek seferde üretir ve indirilebilir paket hazırlar.",
            )

        completed_actions = list(
            dict.fromkeys(st.session_state.get("copilot_completed_actions", []))
        )
        cached_responses = dict(st.session_state.get("copilot_responses", {}))

        selected_action = st.session_state.get("copilot_action")
        for row_start, row_size in ((0, 4), (4, 3)):
            action_columns = st.columns(row_size, gap="medium")
            for column, action in zip(
                action_columns,
                COPILOT_ACTIONS[row_start : row_start + row_size],
            ):
                with column:
                    with st.container(
                        border=True,
                        key=(
                            f"copilot_action_card_{action.action_id}"
                            f"{'_active' if selected_action == action.action_id else ''}"
                        ),
                    ):
                        status_text = (
                            "● ÇIKTI ÜRETİLDİ"
                            if action.action_id in completed_actions
                            else "○ ÇALIŞMAYA HAZIR"
                        )
                        st.caption(status_text)
                        st.caption(action.description)
                        st.button(
                            action.label,
                            key=f"copilot_button_{action.action_id}",
                            width="stretch",
                            on_click=activate_copilot_action,
                            args=(
                                action.action_id,
                                context,
                                report,
                                insights,
                                blueprint,
                                sources,
                            ),
                        )

        completion = round(
            len(completed_actions) / len(COPILOT_ACTIONS) * 100
        )
        progress_column, status_column = st.columns(
            [2.2, 1],
            vertical_alignment="center",
        )
        with progress_column:
            st.progress(completion / 100)
        with status_column:
            st.caption(
                f"AI görev ilerlemesi · {len(completed_actions)}/{len(COPILOT_ACTIONS)} "
                f"tamamlandı · %{completion}"
            )

        selected_action = st.session_state.get("copilot_action")
        if not selected_action:
            st.info(
                "Bir AI aksiyonu seçin. İlk kez kullanıyorsanız "
                "“AI · Fikri Keskinleştir” ile başlayın.",
                icon="🤖",
            )
            return

        response = cached_responses.get(selected_action)
        if response is None:
            response = run_copilot_action(
                selected_action,
                context,
                report,
                insights,
                blueprint,
                sources=sources,
            )
            cached_responses[selected_action] = response
            st.session_state["copilot_responses"] = cached_responses
        with st.container(key="copilot_response"):
            render_kicker(response.eyebrow)
            st.subheader(response.title)
            st.write(response.summary)
            for index, item in enumerate(response.bullets, start=1):
                with st.container(
                    border=True,
                    key=f"copilot_output_{response.action_id}_{index}",
                ):
                    st.write(item)
            st.success(response.next_action, icon="✅")
            output_column, bundle_column = st.columns(2)
            with output_column:
                st.download_button(
                    "Seçili AI Çıktısını İndir",
                    data=copilot_response_markdown(response),
                    file_name=(
                        f"fikirradar-{workspace_slug}-{response.action_id}.md"
                    ),
                    mime="text/markdown; charset=utf-8",
                    width="stretch",
                    on_click="ignore",
                )
            with bundle_column:
                full_package = build_copilot_package(
                    context,
                    report,
                    insights,
                    blueprint,
                    sources=sources,
                )
                st.download_button(
                    "Tam AI Paketini İndir",
                    data=full_package,
                    file_name=(
                        f"fikirradar-{workspace_slug}-tam-ai-paketi.md"
                    ),
                    mime="text/markdown; charset=utf-8",
                    width="stretch",
                    on_click="ignore",
                )

        if st.session_state.get("copilot_bundle"):
            render_kicker("TAM AI ÇALIŞMA PAKETİ")
            st.subheader("Yedi uzman çıktı birlikte hazır")
            st.caption(
                "Aşağıdaki bölümler aynı analiz bağlamından üretildi. Her çıktı ayrı "
                "karar amacına sahiptir ve paket halinde indirilebilir."
            )
            for index, action in enumerate(COPILOT_ACTIONS, start=1):
                package_response = cached_responses.get(
                    action.action_id
                ) or run_copilot_action(
                    action.action_id,
                    context,
                    report,
                    insights,
                    blueprint,
                    sources=sources,
                )
                with st.expander(
                    f"{index:02d} · {package_response.title}",
                    expanded=index == 1,
                ):
                    st.write(package_response.summary)
                    for item in package_response.bullets:
                        st.write(f"• {item}")
                    st.caption(f"Sonraki aksiyon · {package_response.next_action}")


def render_blueprint(
    blueprint: MVPBlueprint,
    workspace_id: str,
) -> None:
    """Ürün kapsamını, teknik planı ve teslim kapılarını uygulama panosunda gösterir."""

    render_kicker("MVP UYGULAMA PLANI")
    st.subheader("Fikri dört haftada çalışan pilota dönüştürün")
    st.caption(
        "Bu plan özellik listesi değil; ölçülebilir teslimler ve devam/yön değiştirme "
        "kapıları içeren bir uygulama çerçevesidir."
    )

    with st.container(key="blueprint_metrics"):
        type_column, metric_column, horizon_column = st.columns(3)
        with type_column:
            with st.container(
                border=True,
                key="blueprint_summary_type",
            ):
                st.caption("ÜRÜN TİPİ")
                st.subheader(blueprint.archetype)
        with metric_column:
            with st.container(
                border=True,
                key="blueprint_summary_metric",
            ):
                st.caption("KUZEY YILDIZI")
                st.subheader(blueprint.north_star_metric)
        with horizon_column:
            with st.container(
                border=True,
                key="blueprint_summary_horizon",
            ):
                st.caption("PİLOT UFKU")
                st.subheader("4 hafta")

    with st.container(key="core_promise"):
        st.caption("ÇEKİRDEK ÜRÜN VAADİ")
        st.subheader(blueprint.core_promise)

    scope_column, boundary_column = st.columns(2, gap="large")
    with scope_column:
        with st.container(border=True, key="must_have_scope"):
            st.caption("MUST HAVE · İLK SÜRÜM")
            st.subheader("Kanıt üretmek için gerekli")
            for index, item in enumerate(blueprint.must_have, start=1):
                st.markdown(f"**{index:02d}** · {item}")
    with boundary_column:
        with st.container(border=True, key="out_of_scope"):
            st.caption("ŞİMDİ DEĞİL")
            st.subheader("Kapsamı koruyan sınırlar")
            for index, item in enumerate(blueprint.out_of_scope, start=1):
                st.markdown(f"**{index:02d}** · {item}")

    criteria_tab, architecture_tab = st.tabs(
        ["Kabul kriterleri", "Teknik uygulanabilirlik"]
    )
    with criteria_tab:
        for index, criterion in enumerate(
            blueprint.acceptance_criteria,
            start=1,
        ):
            with st.container(border=True, key=f"acceptance_{index}"):
                st.markdown(f"**AC-{index:02d}**")
                st.write(criterion)
    with architecture_tab:
        for index, layer in enumerate(blueprint.technical_plan, start=1):
            with st.container(border=True, key=f"technical_layer_{index}"):
                st.markdown(f"**Katman {index:02d}**")
                st.write(layer)

    st.write("")
    render_kicker("4 HAFTALIK TESLİM YOLU")
    roadmap_columns = st.columns(4, gap="small")
    for index, (column, stage) in enumerate(
        zip(roadmap_columns, blueprint.roadmap),
        start=1,
    ):
        with column:
            with st.container(border=True, key=f"roadmap_stage_{index}"):
                st.caption(stage.timebox.upper())
                st.subheader(stage.title)
                st.write(stage.objective)
                st.markdown("**Teslim**")
                st.caption(stage.deliverable)
                st.markdown("**Karar kapısı**")
                st.caption(stage.decision_gate)

    with st.container(key="launch_readiness"):
        render_kicker("PİLOT HAZIRLIK KONTROLÜ")
        st.subheader("Çıkış kapılarını tamamlayın")
        completed = 0
        for index, item in enumerate(blueprint.launch_checklist, start=1):
            if st.checkbox(
                item,
                key=f"launch_{workspace_id}_{index}",
            ):
                completed += 1
        readiness = round((completed / len(blueprint.launch_checklist)) * 100)
        st.progress(readiness / 100)
        st.caption(
            f"Pilot hazırlığı: %{readiness} · "
            f"{completed}/{len(blueprint.launch_checklist)} kapı tamamlandı"
        )


def render_strategic_analysis(
    report: AnalysisReport,
) -> None:
    """Stratejik rapor, risk ve deney içeriğini tek sekmede toplar."""

    render_kicker("STRATEJİK ÇERÇEVE")
    st.subheader("Fikrin bugünkü fotoğrafı")
    st.caption(
        "Çözümden önce doğrulanması gereken müşteri, problem ve değer bağlamı."
    )

    summary_column, problem_column = st.columns(2, gap="large")
    with summary_column:
        with st.container(border=True, key="frame_card_summary"):
            st.subheader("A. Fikrin kısa özeti")
            st.write(report.summary)
    with problem_column:
        with st.container(border=True, key="frame_card_problem"):
            st.subheader("B. Problem tanımı")
            st.write(report.problem_definition)

    target_column, value_column = st.columns(2, gap="large")
    with target_column:
        with st.container(border=True, key="frame_card_target"):
            st.subheader("C. Hedef müşteri analizi")
            st.write(report.target_analysis)
    with value_column:
        with st.container(border=True, key="frame_card_value"):
            st.subheader("D. Değer önerisi")
            st.write(report.value_proposition)

    with st.container(key="assumption_card"):
        render_kicker("KRİTİK VARSAYIM")
        st.subheader("E. Önce bunu kanıtlayın")
        st.write(report.riskiest_assumption)

    st.write("")
    render_kicker("RİSK RADARI")
    st.subheader("Fikri zayıflatabilecek üç nokta")
    risk_columns = st.columns(3, gap="medium")
    for index, (column, risk) in enumerate(
        zip(risk_columns, report.risks),
        start=1,
    ):
        with column:
            with st.container(border=True, key=f"risk_card_{index}"):
                st.caption(f"RİSK {index:02d}")
                st.subheader(risk.split(":", maxsplit=1)[0])
                st.write(risk)

    st.write("")
    render_kicker("DOĞRULAMA PLANI")
    st.subheader("Konuşun, ölçün, karar verin")
    questions_tab, experiments_tab = st.tabs(
        ["G. Görüşme soruları", "H. MVP deneyleri"]
    )
    with questions_tab:
        for index, question in enumerate(report.interview_questions, start=1):
            with st.container(border=True, key=f"list_card_question_{index}"):
                st.markdown(f"**{index:02d} · Soru**")
                st.write(question)
    with experiments_tab:
        for index, experiment in enumerate(report.mvp_experiments, start=1):
            with st.container(border=True, key=f"list_card_experiment_{index}"):
                st.markdown(f"**{index:02d} · Deney**")
                st.write(experiment)

    with st.container(key="next_action"):
        render_kicker("I · 48 SAATLİK EYLEM")
        st.subheader("Şimdi atılacak ilk adım")
        st.write(report.next_step)


def render_evidence_and_scores(
    report: AnalysisReport,
    sources: list[RetrievedChunk],
) -> None:
    """Açıklanabilir skorları ve gerçek kaynakları tek denetim sekmesinde sunar."""

    render_kicker("SKOR KARTI")
    st.subheader("Beş boyutta doğrulama skoru")
    st.caption(
        "Puanlar yatırım kararı değil; bir sonraki doğrulama adımını seçen "
        "açıklanabilir göstergelerdir."
    )
    for row_start in range(0, len(report.scores), 3):
        remaining_score_count = min(3, len(report.scores) - row_start)
        score_columns = st.columns(remaining_score_count, gap="medium")
        for offset, score_column in enumerate(score_columns):
            score_index = row_start + offset
            item = report.scores[score_index]
            with score_column:
                with st.container(
                    border=True,
                    key=f"score_card_{score_index + 1}",
                ):
                    st.caption("DOĞRULAMA KRİTERİ")
                    st.subheader(item.criterion)
                    st.markdown(f"### {item.score}/10")
                    st.progress(item.score / 10)
                    st.caption(item.reason)

    score_frame = pd.DataFrame(
        [
            {
                "Kriter": item.criterion,
                "Puan (10 üzerinden)": item.score,
                "Gerekçe": item.reason,
            }
            for item in report.scores
        ]
    )
    with st.expander("Puanlama tablosunu ayrıntılı göster"):
        st.dataframe(score_frame, hide_index=True, width="stretch")

    st.write("")
    render_kicker("KANIT KÜTÜPHANESİ")
    st.subheader("Kullanılan gerçek kaynaklar")
    if not sources:
        st.info(
            "Yüklenen kaynaklarda bu değerlendirmeyi destekleyecek yeterli bilgi "
            "bulunamadı."
        )
        return

    st.caption(
        f"Benzerlik eşiğini geçen {len(sources)} metin parçası bulundu. "
        "Aynı dosyadan gelen tekrarlar birleştirildi."
    )
    seen_sources: set[str] = set()
    for source in sources:
        chunk = source.chunk
        if chunk.source_name in seen_sources:
            continue
        seen_sources.add(chunk.source_name)
        page_label = (
            f" · Sayfa {chunk.page_number}"
            if chunk.page_number is not None
            else ""
        )
        title = (
            f"{chunk.source_name}{page_label} · "
            f"Benzerlik: {source.similarity:.1%}"
        )
        preview = chunk.text[:SOURCE_PREVIEW_LENGTH].strip()
        if len(chunk.text) > SOURCE_PREVIEW_LENGTH:
            preview = f"{preview}..."
        with st.expander(title):
            st.write(preview)
            st.caption(
                f"Dosya türü: {chunk.file_type} · Parça: {chunk.chunk_index}"
            )




def render_workspace_report(
    context: IdeaContext,
    report: AnalysisReport,
    sources: list[RetrievedChunk],
) -> None:
    """Analiz sonucunu dört bölümlü profesyonel ürün çalışma alanında gösterir."""

    unique_source_count = len(
        {source.chunk.source_name for source in sources}
    )
    score_average = average_score(report.scores)
    decision_title, decision_detail = validation_decision(report.scores)
    report_code = report_identifier(context)
    ai_insights = build_local_ai_insights(context, report, sources)
    blueprint = build_mvp_blueprint(context, report, ai_insights)
    weakest_score = min(
        report.scores,
        key=lambda item: (item.score, item.criterion),
        default=None,
    )
    markdown_report = build_markdown_report(
        context,
        report,
        sources,
        ai_insights=ai_insights,
        blueprint=blueprint,
    )
    json_report = build_json_report(
        context,
        report,
        sources,
        ai_insights=ai_insights,
        blueprint=blueprint,
    )

    with st.container(key="analysis_overview"):
        render_kicker("ANALİZ TAMAMLANDI · ÇALIŞMA ALANI HAZIR")
        st.header("Girişim Doğrulama Raporu")
        st.caption(
            "Stratejik analiz, yerel AI aksiyonları ve uygulanabilir MVP teslim planı "
            "tek çalışma alanında birleştirildi."
        )
        render_decision_canvas(
            score_average=score_average,
            evidence_strength=ai_insights.evidence_strength,
            decision_title=decision_title,
            decision_detail=decision_detail,
            weakest_criterion=(
                weakest_score.criterion
                if weakest_score is not None
                else "Doğrulanabilirlik"
            ),
            weakest_score=weakest_score.score if weakest_score is not None else 1,
            next_step=report.next_step,
        )
        with st.container(key="result_metrics"):
            score_column, evidence_column, source_column, experiment_column = (
                st.columns(4)
            )
            score_column.metric(
                "Doğrulama skoru",
                f"{score_average:.1f}/10",
            )
            evidence_column.metric(
                "Metodolojik kaynak ilgisi",
                f"%{ai_insights.evidence_strength}",
                help="Bu değer müşteri talebi değil, yerel rehberlerin yöntem düzeyindeki eşleşmesidir.",
            )
            source_column.metric(
                "Gerçek kaynak",
                str(unique_source_count),
            )
            experiment_column.metric(
                "Hazır deney",
                str(len(report.mvp_experiments)),
            )

        render_copilot_center(
            context,
            report,
            ai_insights,
            blueprint,
            sources,
        )

        render_rag_pipeline(
            source_count=unique_source_count,
            key_term_count=len(ai_insights.key_terms),
            evidence_strength=ai_insights.evidence_strength,
        )

        if sources:
            primary_chunk = sources[0].chunk
            primary_page = (
                f" · sayfa {primary_chunk.page_number}"
                if primary_chunk.page_number is not None
                else ""
            )
            st.success(
                f"{len(sources)} eşik üstü metodolojik parça ve {unique_source_count} gerçek "
                f"kaynak kullanıldı. En güçlü kaynak eşleşmesi: "
                f"{primary_chunk.source_name}{primary_page}.",
                icon="📚",
            )
        else:
            st.warning(report.source_note, icon="📚")

        with st.container(key="report_actions"):
            markdown_column, json_column, restart_column = st.columns(3)
            with markdown_column:
                st.download_button(
                    "Tam Rapor · Markdown",
                    data=markdown_report,
                    file_name=report_filename(context),
                    mime="text/markdown; charset=utf-8",
                    type="primary",
                    width="stretch",
                    on_click="ignore",
                )
            with json_column:
                st.download_button(
                    "Çalışma Alanı · JSON",
                    data=json_report,
                    file_name=json_report_filename(context),
                    mime="application/json; charset=utf-8",
                    width="stretch",
                    on_click="ignore",
                )
            with restart_column:
                st.button(
                    "Yeni Analiz Başlat",
                    on_click=start_new_analysis,
                    width="stretch",
                )
        st.caption(
            f"Rapor kodu: {report_code} · FikirRadar v{APP_VERSION} · "
            "Çıktılar bu oturumda bellekte hazırlanır."
        )

    with st.container(key="workspace_navigation"):
        ai_tab, blueprint_tab, strategy_tab, evidence_tab = st.tabs(
            [
                "✦ AI İçgörüleri",
                "▦ MVP Uygulama Planı",
                "◎ Stratejik Analiz",
                "◈ Kanıt & Skor",
            ]
        )
        with ai_tab:
            render_ai_insights(ai_insights)
        with blueprint_tab:
            render_blueprint(blueprint, report_code)
        with strategy_tab:
            render_strategic_analysis(report)
        with evidence_tab:
            render_evidence_and_scores(report, sources)


def main() -> None:
    """Streamlit sayfasını yapılandırır ve ana kullanıcı akışını çalıştırır."""

    st.set_page_config(
        page_title=APP_TITLE,
        page_icon="◉",
        layout="wide",
        initial_sidebar_state="auto",
    )
    apply_theme()

    index_available = True
    try:
        stats, startup_warnings = ensure_index()
    except Exception as exc:
        st.error(user_error_message("Belge indeksi hazırlama işlemi", exc))
        stats = {"document_count": 0, "chunk_count": 0, "indexed_at": None}
        startup_warnings = []
        index_available = False

    with st.sidebar:
        st.markdown("## ◉ FikirRadar")
        st.caption(f"LOCAL VALIDATION STUDIO · v{APP_VERSION}")
        st.write(
            "Fikrinizi yerel bilgi tabanıyla karşılaştırın; riskleri ve "
            "test edilebilir ilk adımı dakikalar içinde görün."
        )

        st.markdown("### Bilgi tabanı")
        metric_left, metric_right = st.columns(2)
        metric_left.metric("Belge", int(stats["document_count"] or 0))
        metric_right.metric("Parça", int(stats["chunk_count"] or 0))
        st.caption(f"Son indeks: {format_index_time(stats['indexed_at'])}")

        reindex_message = st.session_state.pop("reindex_message", None)
        if reindex_message:
            st.success(reindex_message)

        if st.button("Belgeleri Yeniden İndeksle", width="stretch"):
            try:
                with st.spinner("Belgeler indeksleniyor..."):
                    stats, warnings = rebuild_index()
                st.session_state["index_warnings"] = warnings
                st.session_state.pop("analysis_result", None)
                st.session_state["reindex_message"] = (
                    f"İndeks yenilendi: {stats['document_count']} belge, "
                    f"{stats['chunk_count']} parça."
                )
                st.rerun()
            except Exception as exc:
                st.error(user_error_message("İndeks yenileme işlemi", exc))

        with st.container(key="sidebar_status"):
            if not index_available:
                st.write("● Sistem durumu · İndeks kullanılamıyor")
            elif int(stats["chunk_count"] or 0) == 0:
                st.write("● Sistem durumu · Kaynak belge bekleniyor")
            else:
                st.write("● Sistem durumu · AI çalışma alanı hazır")

        st.markdown("### Çalışma alanı")
        history = st.session_state.get("analysis_history", [])
        if history:
            st.caption(f"Bu oturumda {len(history)} benzersiz analiz")
            for entry in history[:3]:
                st.markdown(
                    f"**{entry['score']}/10 · {entry['code']}**  \n"
                    f"{entry['idea']}"
                )
        else:
            st.caption(
                "Henüz analiz yok. İlk fikir tamamlandığında çalışma alanı burada özetlenecek."
            )

        st.markdown("### Nasıl çalışır?")
        st.caption(
            "TF-IDF + cosine similarity ile kaynak eşleştirme; açıklanabilir AI "
            "aksiyonları ve ürün planı."
        )
        st.caption(
            "Ücretli API, API anahtarı veya internet bağlantısı kullanılmaz."
        )

        all_warnings = startup_warnings + st.session_state.get("index_warnings", [])
        for warning in dict.fromkeys(all_warnings):
            st.warning(warning)

    if st.session_state.pop("auto_analyze", False):
        demo_context = IdeaContext.from_raw(
            idea=st.session_state.get("idea", ""),
            target_customer=st.session_state.get("target_customer", ""),
            problem=st.session_state.get("problem", ""),
            alternatives=st.session_state.get("alternatives", ""),
        )
        demo_errors = validate_context(demo_context)
        if not index_available:
            st.error(
                "AI demo başlatılamadı: yerel belge indeksi kullanılamıyor. "
                "Bilgi tabanını yeniden indeksleyip tekrar deneyin."
            )
        elif demo_errors:
            for error in demo_errors:
                st.error(error)
        else:
            try:
                with st.spinner(
                    "Örnek senaryo taranıyor; AI çalışma alanı hazırlanıyor..."
                ):
                    demo_report, demo_sources = generate_analysis(demo_context)
                store_analysis_result(
                    demo_context,
                    demo_report,
                    demo_sources,
                )
                st.rerun()
            except Exception as exc:
                st.session_state.pop("analysis_result", None)
                st.error(user_error_message("AI demo analizi", exc))

    active_result = st.session_state.get("analysis_result")
    render_product_bar(
        APP_VERSION,
        has_result=bool(active_result),
        system_ready=(
            index_available and int(stats["chunk_count"] or 0) > 0
        ),
    )
    if active_result:
        render_workspace_header(active_result[0], active_result[1])
        with st.expander(
            "Analiz girdilerini düzenle ve yeniden çalıştır",
            expanded=False,
        ):
            submitted, idea, target_customer, problem, alternatives = (
                render_idea_form(index_available, compact=True)
            )
    else:
        with st.container(key="hero"):
            hero_content, hero_badges = st.columns(
                [1.9, 1],
                gap="large",
                vertical_alignment="center",
            )
            with hero_content:
                render_kicker("GİRİŞİM DOĞRULAMA STÜDYOSU")
                st.title("FikirRadar")
                st.markdown("### Fikrinizi kanıtla, varsayımlarınızı değil.")
                st.write(APP_DESCRIPTION)
                st.button(
                    "✦ Örnekle AI Komuta Merkezini Aç",
                    on_click=start_ai_demo,
                    key="hero_ai_demo",
                    type="primary",
                    width="stretch",
                    disabled=not index_available,
                    help="Profesyonel örneği analiz eder ve yedi AI aracını tek tıkla açar.",
                )
                st.caption(
                    "Kurulum yok · API anahtarı yok · örnekle uçtan uca çalışan demo"
                )
            with hero_badges:
                render_ai_system_panel(
                    action_count=len(COPILOT_ACTIONS),
                    document_count=int(stats["document_count"] or 0),
                    chunk_count=int(stats["chunk_count"] or 0),
                    system_ready=index_available,
                )
        submitted, idea, target_customer, problem, alternatives = (
            render_idea_form(index_available)
        )
        render_ai_capability_preview(
            [(action.label, action.description) for action in COPILOT_ACTIONS]
        )
        render_steps()

    if submitted:
        context = IdeaContext.from_raw(
            idea=idea,
            target_customer=target_customer,
            problem=problem,
            alternatives=alternatives,
        )
        errors = validate_context(context)
        if errors:
            st.session_state.pop("analysis_result", None)
            for error in errors:
                st.error(error)
        else:
            try:
                with st.spinner("Belgeler taranıyor ve fikir analiz ediliyor..."):
                    report, sources = generate_analysis(context)
                store_analysis_result(context, report, sources)
                st.rerun()
            except Exception as exc:
                st.session_state.pop("analysis_result", None)
                st.error(user_error_message("Analiz", exc))

    result = st.session_state.get("analysis_result")
    if result:
        render_workspace_report(*result)

    with st.container(key="footer_note"):
        st.caption("SORUMLU KULLANIM")
        st.write(
            "FikirRadar'ın ürettiği puanlar ve öneriler kesin yatırım veya başarı "
            "tahmini değildir. Sonuçlar, kullanıcı girdileri, örnek girişimcilik "
            "belgeleri ve açıklanabilir MVP kuralları üzerinden oluşturulur. Gerçek "
            "müşteri görüşmelerinin ve saha testlerinin yerini tutmaz."
        )


if __name__ == "__main__":
    main()
