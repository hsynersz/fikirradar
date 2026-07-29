"""Yerel ve açıklanabilir makine öğrenmesi tabanlı girişim içgörüleri."""

from dataclasses import dataclass
import re

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from .config import TURKISH_STOP_WORDS
from .models import AnalysisReport, IdeaContext, RetrievedChunk, ScoreDetail


@dataclass(frozen=True)
class CoverageSignal:
    """Bir doğrulama alanının yerel kaynaklardaki kanıt kapsamı."""

    name: str
    score: int
    status: str
    detail: str


@dataclass(frozen=True)
class LocalAIInsights:
    """Arayüz ve dışa aktarma katmanının kullandığı yerel AI içgörü paketi."""

    input_quality: int
    evidence_strength: int
    evidence_label: str
    key_terms: list[str]
    coverage: list[CoverageSignal]
    coach_suggestions: list[str]
    action_plan: list[str]
    decision_gate: str
    method_note: str


COVERAGE_TOPICS: dict[str, set[str]] = {
    "Problem kanıtı": {
        "problem",
        "sorun",
        "ihtiyaç",
        "sıklık",
        "maliyet",
        "zaman",
        "davranış",
    },
    "Müşteri kanıtı": {
        "müşteri",
        "segment",
        "kullanıcı",
        "görüşme",
        "katılımcı",
        "hedef kitle",
    },
    "Değer ve fark": {
        "değer önerisi",
        "fayda",
        "sonuç",
        "alternatif",
        "rakip",
        "fark",
    },
    "Deney ve metrik": {
        "mvp",
        "deney",
        "test",
        "metrik",
        "doğrula",
        "pilot",
        "eşik",
        "dönüşüm",
    },
}

COVERAGE_PREFIX_KEYWORDS = {
    "problem",
    "sorun",
    "ihtiyaç",
    "sıklık",
    "maliyet",
    "davranış",
    "müşteri",
    "segment",
    "kullanıcı",
    "görüşme",
    "katılımcı",
    "fayda",
    "sonuç",
    "alternatif",
    "rakip",
    "fark",
    "deney",
    "metrik",
    "doğrula",
    "pilot",
    "eşik",
    "dönüşüm",
}

COACHING_BY_CRITERION: dict[str, str] = {
    "Problem netliği": (
        "Problemi son yaşanan olay, tekrar sıklığı ve zaman/para etkisiyle yeniden yazın."
    ),
    "Hedef kitle netliği": (
        "İlk müşteriyi rol, davranış, konum ve satın alma yetkisiyle daha dar tanımlayın."
    ),
    "Uygulanabilirlik": (
        "Ürünü kodlamadan önce aynı sonucu manuel hizmet veya basit prototiple sunun."
    ),
    "Farklılaşma potansiyeli": (
        "Mevcut alternatife göre ölçülebilir tek farkı süre, maliyet veya başarı oranıyla ifade edin."
    ),
    "Doğrulanabilirlik": (
        "Bir kullanıcı davranışı, tek metrik ve önceden belirlenmiş başarı eşiği seçin."
    ),
}

DEFAULT_COACHING_SUGGESTIONS = [
    "Problemi son yaşanan olay, tekrar sıklığı ve zaman/para etkisiyle yeniden yazın.",
    "İlk müşteriyi rol, davranış, konum ve satın alma yetkisiyle daha dar tanımlayın.",
    "Bir kullanıcı davranışı, tek metrik ve önceden belirlenmiş başarı eşiği seçin.",
]

GENERIC_KEY_TERMS = {
    "az",
    "bir",
    "çok",
    "daha",
    "en",
    "ilk",
    "kadar",
    "tek",
}


def _clamp_percentage(value: float) -> int:
    return max(0, min(100, round(value)))


def _average_score(scores: list[ScoreDetail]) -> float:
    if not scores:
        return 0.0
    return sum(item.score for item in scores) / len(scores)


def _coverage_signals(sources: list[RetrievedChunk]) -> list[CoverageSignal]:
    """Kaynak metinlerinde dört metodolojik doğrulama konusunun izlerini ölçer."""

    corpus = " ".join(source.chunk.text for source in sources).casefold()
    signals: list[CoverageSignal] = []
    for name, keywords in COVERAGE_TOPICS.items():
        hits = sorted(
            keyword
            for keyword in keywords
            if re.search(
                (
                    rf"(?<!\w){re.escape(keyword.casefold())}\w*(?!\w)"
                    if keyword in COVERAGE_PREFIX_KEYWORDS
                    else rf"(?<!\w){re.escape(keyword.casefold())}(?!\w)"
                ),
                corpus,
            )
        )
        if not sources:
            score = 0
        else:
            score = _clamp_percentage((len(hits) / max(3, len(keywords))) * 100)
        if score >= 70:
            status = "Güçlü"
        elif score >= 40:
            status = "Kısmi"
        else:
            status = "Zayıf"
        detail = (
            f"{len(hits)} kavram eşleşti: {', '.join(hits[:4])}."
            if hits
            else "Bu alanı destekleyen belirgin kavram bulunamadı."
        )
        signals.append(CoverageSignal(name, score, status, detail))
    return signals


def _key_terms(
    context: IdeaContext,
    sources: list[RetrievedChunk],
    limit: int = 6,
) -> list[str]:
    """Sorgu ve kaynakların ortak en güçlü TF-IDF kavramlarını çıkarır."""

    if not sources:
        return []
    source_texts = [source.chunk.text for source in sources]
    vectorizer = TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2),
        stop_words=sorted(TURKISH_STOP_WORDS),
        token_pattern=r"(?u)\b\w\w+\b",
        max_features=600,
        sublinear_tf=True,
    )
    try:
        source_matrix = vectorizer.fit_transform(source_texts)
    except ValueError:
        return []
    query_vector = vectorizer.transform([context.as_query()])
    query_weights = query_vector.toarray()[0]
    source_weights = np.asarray(source_matrix.mean(axis=0)).ravel()
    shared_weights = query_weights * source_weights
    feature_names = vectorizer.get_feature_names_out()
    ranked_indices = np.argsort(shared_weights)[::-1]

    terms: list[str] = []
    for index in ranked_indices:
        if shared_weights[index] <= 0:
            break
        term = str(feature_names[index])
        if all(token in GENERIC_KEY_TERMS for token in term.split()):
            continue
        if term not in terms:
            terms.append(term)
        if len(terms) == limit:
            break
    return terms


def _coach_suggestions(scores: list[ScoreDetail]) -> list[str]:
    """En düşük puanlı kriterleri doğrudan iyileştirme görevlerine çevirir."""

    if not scores:
        return list(DEFAULT_COACHING_SUGGESTIONS)
    ordered = sorted(scores, key=lambda item: (item.score, item.criterion))
    selected = ordered[:3]
    return [
        COACHING_BY_CRITERION.get(
            item.criterion,
            f"{item.criterion} için ölçülebilir bir saha kanıtı tanımlayın.",
        )
        for item in selected
    ]


def _short(value: str, limit: int = 92) -> str:
    cleaned = " ".join(value.split())
    return f"{cleaned[:limit].rstrip()}..." if len(cleaned) > limit else cleaned


def _action_plan(
    context: IdeaContext,
    report: AnalysisReport,
    weakest_criterion: str,
) -> list[str]:
    """Analiz çıktısını uygulanabilir yedi günlük doğrulama sprintine dönüştürür."""

    return [
        (
            f"Gün 1 · Segment listesi: {_short(context.target_customer)} "
            "tanımına uyan en az 15 gerçek görüşme adayı bulun."
        ),
        (
            "Gün 2-3 · Problem görüşmeleri: Beş tarafsız görüşme yapın; "
            "son olay, sıklık, mevcut çözüm ve maliyet kanıtlarını aynı tabloya yazın."
        ),
        (
            f"Gün 4 · Zayıf halka: “{weakest_criterion}” kriterini güçlendirecek "
            "tek varsayımı ve yanlışlanma koşulunu belirleyin."
        ),
        (
            f"Gün 5-6 · Davranış deneyi: {report.mvp_experiments[0]}"
            if report.mvp_experiments
            else "Gün 5-6 · Davranış deneyi: Tek metrikli küçük bir talep testi çalıştırın."
        ),
        (
            "Gün 7 · Karar kapısı: Eşiği geçtiyse aynı segmentte pilotu büyütün; "
            "geçmediyse özellik eklemek yerine müşteri/problem varsayımını değiştirin."
        ),
    ]


def build_local_ai_insights(
    context: IdeaContext,
    report: AnalysisReport,
    sources: list[RetrievedChunk],
) -> LocalAIInsights:
    """Kullanıcı bağlamı ve gerçek kaynaklardan deterministik AI içgörüleri üretir."""

    coverage = _coverage_signals(sources)
    input_quality = _clamp_percentage(_average_score(report.scores) * 10)
    if sources:
        top_similarity = max(source.similarity for source in sources)
        unique_source_count = len(
            {source.chunk.source_name for source in sources}
        )
        average_coverage = sum(item.score for item in coverage) / len(coverage)
        evidence_strength = _clamp_percentage(
            min(top_similarity / 0.20, 1.0) * 45
            + min(unique_source_count / 3, 1.0) * 25
            + average_coverage * 0.30
        )
    else:
        evidence_strength = 0

    if evidence_strength >= 70:
        evidence_label = "Güçlü metodolojik kaynak ilgisi"
    elif evidence_strength >= 45:
        evidence_label = "Kısmi metodolojik kaynak ilgisi"
    else:
        evidence_label = "Sınırlı metodolojik kaynak ilgisi"

    weakest = min(
        report.scores,
        key=lambda item: (item.score, item.criterion),
        default=ScoreDetail("Doğrulanabilirlik", 1, ""),
    )
    if input_quality >= 75 and evidence_strength >= 60:
        decision_gate = (
            "İLERLE · Yeni özellik eklemeden en riskli varsayımı saha davranışıyla test edin."
        )
    elif input_quality >= 60:
        decision_gate = (
            "İYİLEŞTİR · En düşük puanlı alanı netleştirip küçük bir talep testi çalıştırın."
        )
    else:
        decision_gate = (
            "YENİDEN ÇERÇEVELE · Müşteri ve problemi daraltmadan ürün geliştirmeye başlamayın."
        )

    return LocalAIInsights(
        input_quality=input_quality,
        evidence_strength=evidence_strength,
        evidence_label=evidence_label,
        key_terms=_key_terms(context, sources),
        coverage=coverage,
        coach_suggestions=_coach_suggestions(report.scores),
        action_plan=_action_plan(context, report, weakest.criterion),
        decision_gate=decision_gate,
        method_note=(
            "Yerel AI motoru; TF-IDF ortak kavram ağırlıkları, cosine similarity, "
            "kaynak kapsam sinyalleri ve açıklanabilir puan kuralları kullanır. "
            "Bu değer yalnızca yerel rehberlerin fikirle metodolojik ilgisini ölçer; "
            "fikrin pazar talebini, müşteri problemini veya başarı olasılığını kanıtlamaz. "
            "Üretken LLM değildir ve internet bağlantısı kurmaz."
        ),
    )
