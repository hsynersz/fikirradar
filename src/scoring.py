"""Şeffaf, deterministik ve açıklanabilir girişim puanlama kuralları."""

from collections import Counter
import re

from .models import IdeaContext, ScoreDetail

GENERAL_AUDIENCE_PHRASES = {
    "herkes",
    "tüm insanlar",
    "her yaştan insan",
    "bütün kullanıcılar",
    "genel kitle",
}
SEGMENT_SIGNALS = {
    "yaş",
    "öğrenci",
    "işletme",
    "uzman",
    "çalışan",
    "ebeveyn",
    "şehir",
    "bölge",
    "mahalle",
    "üniversite",
    "sektör",
    "freelance",
    "kobi",
}
PROBLEM_SIGNALS = {
    "zorlan",
    "kaybed",
    "bulam",
    "gecik",
    "maliyet",
    "zaman",
    "hata",
    "ihtiyaç",
    "sorun",
}
COMPLEXITY_SIGNALS = {
    "donanım",
    "lisans",
    "izin",
    "regülasyon",
    "blokzincir",
    "üretim tesisi",
    "tıbbi",
    "banka entegrasyonu",
    "çok taraflı",
}
SIMPLE_MVP_SIGNALS = {
    "web",
    "mobil",
    "uygulama",
    "platform",
    "hizmet",
    "form",
    "danışmanlık",
    "pazar yeri",
}
DIFFERENTIATION_SIGNALS = {
    "özel",
    "yerel",
    "yakın",
    "hızlı",
    "kişiselleştiril",
    "yalnızca",
    "odaklı",
    "otomatik",
}
REACHABLE_SEGMENTS = {
    "öğrenci",
    "işletme",
    "kobi",
    "freelance",
    "çalışan",
    "ebeveyn",
    "üniversite",
    "mahalle",
}
ALL_SCORING_SIGNALS = (
    SEGMENT_SIGNALS
    | PROBLEM_SIGNALS
    | COMPLEXITY_SIGNALS
    | SIMPLE_MVP_SIGNALS
    | DIFFERENTIATION_SIGNALS
    | REACHABLE_SEGMENTS
)


def _clamp(value: int) -> int:
    """Puanı kullanıcı arayüzünün 1-10 aralığında tutar."""

    return max(1, min(10, value))


def _contains_any(text: str, signals: set[str]) -> bool:
    return any(signal in text.casefold() for signal in signals)


def _text_quality_issue(text: str, signals: set[str]) -> str | None:
    """Tekrar veya bağlamsız sinyal yığınının uzunluk puanını şişirmesini önler."""

    normalized = text.casefold()
    tokens = re.findall(r"(?u)\b\w+\b", normalized)
    if len(tokens) < 8:
        return None

    counts = Counter(tokens)
    unique_ratio = len(counts) / len(tokens)
    most_common_count = counts.most_common(1)[0][1]
    if unique_ratio < 0.55 or (
        most_common_count >= 4
        and most_common_count / len(tokens) >= 0.25
    ):
        return "repeat"

    matched_signal_count = sum(signal in normalized for signal in signals)
    if (
        len(tokens) >= 10
        and matched_signal_count >= 4
        and matched_signal_count / len(counts) >= 0.30
    ):
        return "keyword_stuffing"
    return None


def _apply_text_quality_guard(
    score: int,
    text: str,
    signals: set[str],
) -> tuple[int, str | None]:
    """Şüpheli metinde puanı açıklanabilir bir üst sınırla sınırlar."""

    issue = _text_quality_issue(text, signals)
    if issue == "repeat":
        return min(score, 4), issue
    if issue == "keyword_stuffing":
        return min(score, 5), issue
    return score, None


def _quality_reason(issue: str) -> str:
    if issue == "repeat":
        return (
            "Aynı kelimelerin aşırı tekrarı bağlam kanıtı sayılmadığı için "
            "puan sınırlandırıldı."
        )
    return (
        "Bağlamsız anahtar kelime yığını açıklama netliği sayılmadığı için "
        "puan sınırlandırıldı."
    )


def score_problem_clarity(problem: str) -> ScoreDetail:
    """Problem açıklamasının uzunluk ve ihtiyaç sinyallerini puanlar."""

    normalized = problem.strip()
    word_count = len(normalized.split())
    if word_count < 5:
        score = 2
    elif word_count < 12:
        score = 4
    elif word_count < 25:
        score = 7
    else:
        score = 8
    if _contains_any(normalized, PROBLEM_SIGNALS):
        score += 1
    score, quality_issue = _apply_text_quality_guard(
        score,
        normalized,
        PROBLEM_SIGNALS,
    )
    score = _clamp(score)
    if quality_issue:
        reason = _quality_reason(quality_issue)
    else:
        reason = (
            "Belirli bir ihtiyaç veya güçlük, yeterli bağlamla tarif edilmiş."
            if score >= 7
            else "Problem ifadesi daha somut bir durum, sıklık ve sonuçla daraltılmalı."
        )
    return ScoreDetail("Problem netliği", score, reason)


def score_target_clarity(target_customer: str) -> ScoreDetail:
    """Genel ifadeleri düşürür, sınırlandırılmış segmentleri yükseltir."""

    normalized = target_customer.strip().casefold()
    if not normalized:
        return ScoreDetail(
            "Hedef kitle netliği",
            1,
            "Hedef müşteri tanımlanmamış.",
        )
    if any(phrase in normalized for phrase in GENERAL_AUDIENCE_PHRASES):
        return ScoreDetail(
            "Hedef kitle netliği",
            2,
            "Hedef kitle çok genel ifade edilmiş; erişilebilir bir alt segment seçilmeli.",
        )

    score = 4
    signal_count = sum(signal in normalized for signal in SEGMENT_SIGNALS)
    score += min(3, signal_count)
    if re.search(r"\b\d{1,2}\s*[-–]\s*\d{1,2}\b", normalized):
        score += 1
    if len(normalized.split()) >= 10:
        score += 1
    score, quality_issue = _apply_text_quality_guard(
        score,
        normalized,
        SEGMENT_SIGNALS,
    )
    score = _clamp(score)
    if quality_issue:
        reason = _quality_reason(quality_issue)
    else:
        reason = (
            "Segment; rol, yaş, konum veya ihtiyaç gibi erişilebilir özelliklerle sınırlandırılmış."
            if score >= 7
            else "Segment var ancak rol, davranış, konum veya ihtiyaç ölçütleriyle daraltılabilir."
        )
    return ScoreDetail("Hedef kitle netliği", score, reason)


def score_feasibility(context: IdeaContext) -> ScoreDetail:
    """Basit MVP sinyallerini ve uygulama karmaşıklığını birlikte değerlendirir."""

    combined = f"{context.idea} {context.problem}".casefold()
    complexity_count = sum(signal in combined for signal in COMPLEXITY_SIGNALS)
    score = 6 - min(4, complexity_count)
    if _contains_any(combined, SIMPLE_MVP_SIGNALS):
        score += 2
    if len(context.idea.split()) > 55:
        score -= 1
    score, quality_issue = _apply_text_quality_guard(
        score,
        context.idea,
        ALL_SCORING_SIGNALS,
    )
    if quality_issue is None:
        score, quality_issue = _apply_text_quality_guard(
            score,
            combined,
            ALL_SCORING_SIGNALS,
        )
    score = _clamp(score)
    if quality_issue:
        reason = _quality_reason(quality_issue)
    else:
        reason = (
            "Fikir, dar kapsamlı bir dijital veya manuel MVP ile erken test edilebilir."
            if score >= 7
            else "İzin, altyapı veya çok taraflı operasyon ihtiyacı MVP kapsamını zorlaştırabilir."
        )
    return ScoreDetail("Uygulanabilirlik", score, reason)


def score_differentiation(context: IdeaContext) -> ScoreDetail:
    """Alternatif farkındalığı ve ifade edilen odak avantajlarını puanlar."""

    combined = f"{context.idea} {context.alternatives}".casefold()
    score = 4
    if context.alternatives:
        score += 1
    signal_count = sum(signal in combined for signal in DIFFERENTIATION_SIGNALS)
    score += min(3, signal_count)
    score, quality_issue = _apply_text_quality_guard(
        score,
        combined,
        DIFFERENTIATION_SIGNALS,
    )
    score = _clamp(score)
    if quality_issue:
        reason = _quality_reason(quality_issue)
    else:
        reason = (
            "Belirgin bir odak veya avantaj işareti var; müşteri görüşmeleriyle kanıtlanmalı."
            if score >= 7
            else "Mevcut alternatiflere göre ölçülebilir fark henüz yeterince açık değil."
        )
    return ScoreDetail("Farklılaşma potansiyeli", score, reason)


def score_testability(context: IdeaContext) -> ScoreDetail:
    """Müşteriye erişim ve düşük maliyetli deney yapılabilirliğini puanlar."""

    combined = f"{context.idea} {context.target_customer}".casefold()
    target_score = score_target_clarity(context.target_customer).score
    score = 4
    if target_score >= 7:
        score += 2
    if _contains_any(combined, REACHABLE_SEGMENTS):
        score += 1
    if _contains_any(combined, SIMPLE_MVP_SIGNALS):
        score += 1
    if _contains_any(combined, COMPLEXITY_SIGNALS):
        score -= 2
    score, quality_issue = _apply_text_quality_guard(
        score,
        combined,
        ALL_SCORING_SIGNALS,
    )
    score = _clamp(score)
    if quality_issue:
        reason = _quality_reason(quality_issue)
    else:
        reason = (
            "Hedef kitleye erişim ve düşük maliyetli talep testi yapma olasılığı yüksek."
            if score >= 7
            else "Doğrulama için daha erişilebilir bir ilk segment ve daha küçük bir deney gerekli."
        )
    return ScoreDetail("Doğrulanabilirlik", score, reason)


def score_idea(context: IdeaContext) -> list[ScoreDetail]:
    """Beş ölçüt için tüm deterministik puanları üretir."""

    return [
        score_problem_clarity(context.problem),
        score_target_clarity(context.target_customer),
        score_feasibility(context),
        score_differentiation(context),
        score_testability(context),
    ]
