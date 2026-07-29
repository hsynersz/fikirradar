"""Kullanıcı girdisi ve getirilen kaynaklarla kural tabanlı rapor üretimi."""

import re
from typing import Protocol

from .config import SOURCE_GAP_MESSAGE
from .models import AnalysisReport, IdeaContext, RetrievedChunk
from .scoring import score_idea


def _phrase(value: str) -> str:
    """Kullanıcı metnini cümle içinde kullanmak için son noktalamasını temizler."""

    return value.strip().rstrip(" .,:;!?")


def _source_excerpt(text: str, word_limit: int = 24) -> str:
    """Gerçek kaynak metninden kısa ve kesilmemiş bir dayanak ön izlemesi üretir."""

    words = text.lstrip("# ").split()
    excerpt = " ".join(words[:word_limit])
    return f"{excerpt}..." if len(words) > word_limit else excerpt


def _summary_fragment(value: str, char_limit: int) -> str:
    """Uzun veya çok cümleli girdiden tek, güvenli bir özet parçası çıkarır."""

    cleaned = " ".join(value.split()).strip()
    if not cleaned:
        return "Belirtilmedi"
    first_sentence = re.split(r"(?<=[.!?])\s+", cleaned, maxsplit=1)[0]
    fragment = re.sub(r"[.!?…]+", ",", first_sentence).rstrip(" ,:;")
    if len(fragment) <= char_limit:
        return fragment
    shortened = fragment[: char_limit + 1].rsplit(" ", maxsplit=1)[0]
    if not shortened:
        shortened = fragment[:char_limit]
    return f"{shortened.rstrip(' .,:;!?')}…"


def _as_sentence(fragment: str) -> str:
    """Özet parçasını çift noktalama üretmeden cümleye dönüştürür."""

    return fragment if fragment.endswith("…") else f"{fragment}."


def _source_reference(source: RetrievedChunk) -> str:
    """Kaynağı dosya, sayfa ve retrieval güveniyle izlenebilir kılar."""

    page_label = (
        f", sayfa {source.chunk.page_number}"
        if source.chunk.page_number is not None
        else ""
    )
    return (
        f"{source.chunk.source_name}{page_label} · "
        f"benzerlik {source.similarity:.1%}"
    )


def _source_grounding(source: RetrievedChunk) -> str:
    """Ana rapor bölümünde kullanılacak kısa ve dürüst yöntem dayanağını üretir."""

    reference = _source_reference(source)
    excerpt = _source_excerpt(source.chunk.text, word_limit=18)
    if not excerpt:
        return (
            f"İzlenebilir yöntem dayanağı: {reference}; getirilen parça boş olduğu "
            "için içerik dayanağı kullanılamadı."
        )
    return (
        f"İzlenebilir yöntem dayanağı: {reference} — “{excerpt}” "
        "Bu parça değer vaadini doğrulamaz; ilk pilot yöntemini tasarlarken "
        "kullanılan gerçek kaynak girdisidir."
    )


class AnalysisGenerator(Protocol):
    """İleride yerel LLM ile de uygulanabilecek analiz üretici arayüzü."""

    def generate(
        self,
        idea_context: IdeaContext,
        sources: list[RetrievedChunk],
    ) -> AnalysisReport:
        """Verilen fikir ve kaynaklardan yapılandırılmış rapor üretir."""


class RuleBasedAnalysisGenerator:
    """Bulut servisi kullanmadan açıklanabilir şablonlarla analiz üretir."""

    def generate(
        self,
        idea_context: IdeaContext,
        sources: list[RetrievedChunk],
    ) -> AnalysisReport:
        """Kullanıcı girdisini ve kaynak varlığını deterministik biçimde işler."""

        scores = score_idea(idea_context)
        target_score = next(
            item for item in scores if item.criterion == "Hedef kitle netliği"
        )
        idea = _phrase(idea_context.idea)
        target = _phrase(idea_context.target_customer)
        problem = _phrase(idea_context.problem)
        alternatives = _phrase(
            idea_context.alternatives
            if idea_context.alternatives
            else "Kullanıcının bugün başvurduğu manuel yöntemler ve erteleme seçeneği"
        )

        if sources:
            unique_sources = list(
                dict.fromkeys(source.chunk.source_name for source in sources)
            )
            primary_source = sources[0]
            source_grounding = _source_grounding(primary_source)
            source_note = (
                f"Değerlendirme, kullanıcı girdileriyle birlikte {len(sources)} ilgili "
                f"metin parçasından yararlandı: {', '.join(unique_sources)}. "
                f"En güçlü eşleşme: {source_grounding}"
            )
            evidence_suffix = f" {source_grounding}"
        else:
            source_note = SOURCE_GAP_MESSAGE
            evidence_suffix = f" {SOURCE_GAP_MESSAGE}"

        idea_summary = _summary_fragment(idea, char_limit=220)
        target_summary = _summary_fragment(target, char_limit=140)
        summary = (
            f"{_as_sentence(idea_summary)} Hedeflenen ilk kullanıcı grubu: "
            f"{_as_sentence(target_summary)}"
        )
        problem_definition = (
            f"Doğrulanmak istenen temel problem şudur: {problem}. "
            "İlk saha çalışması, bu problemin ne sıklıkta yaşandığını ve mevcut "
            "çözümün gerçek maliyetini ölçmelidir."
        )
        target_analysis = (
            f"{target_score.reason} İlk araştırmada çalışılacak müşteri bağlamı: "
            f"{target}."
        )
        value_proposition = (
            f"Hedef müşteri bağlamı: {target}. Önerilen değer, "
            f"'{problem}' sorununu mevcut seçeneklere kıyasla daha "
            f"kolay veya odaklı biçimde çözmektir. Karşılaştırılacak mevcut seçenekler: "
            f"{alternatives}.{evidence_suffix}"
        )
        riskiest_assumption = (
            "En kritik varsayım, tanımlanan hedef grubun bu problemi "
            "yeterince sık ve önemli bulması; mevcut çözümünü değiştirmek için zaman, "
            "iletişim bilgisi veya ödeme niyeti göstermesidir."
        )
        risks = [
            (
                "Müşteri riski: Tanımlanan kitle problemi önemli bulsa bile "
                "davranışını değiştirecek kadar sık yaşamıyor olabilir."
            ),
            (
                "Uygulama/operasyon riski: Çözümün vaat ettiği faydayı ilk MVP'de "
                "manuel ve tutarlı biçimde sunmak beklenenden maliyetli olabilir."
            ),
            (
                f"Rekabet/farklılaşma riski: {alternatives} müşteriler için yeterince "
                "iyi olabilir; önerilen fark tercih sebebine dönüşmeyebilir."
            ),
        ]
        interview_questions = [
            (
                "Bu problemle en son ne zaman karşılaştınız ve o anda ne yaptınız? "
                f"Bağlam: {problem}."
            ),
            "Bu sorun son bir ay içinde kaç kez ortaya çıktı?",
            (
                f"Bugün bu ihtiyacı hangi araç, kişi veya yöntemle çözüyorsunuz "
                f"({alternatives})?"
            ),
            "Mevcut yöntemin en zor, yavaş veya maliyetli tarafı nedir?",
            (
                "Geçmişte bu sorunu çözmek için para, zaman veya ekip kaynağı "
                "ayırdığınız somut bir örnek var mı?"
            ),
        ]
        mvp_experiments = [
            (
                "Amaç: Problem sıklığını doğrulamak. Yöntem: Tanımlanan hedef müşteri "
                "profilinden 12 kişiyle tarafsız görüşme yap. Metrik: Son 30 günden "
                "somut problem örneği verebilen kişi sayısı. Başarı eşiği: En az 7 kişi."
            ),
            (
                "Amaç: Değer önerisine yönelik ilk talebi ölçmek. Yöntem: Tek mesajlı "
                "bir açılış sayfası ve bekleme listesi yayınla. Metrik: Nitelikli "
                "ziyaretçiden iletişim bırakmaya dönüşüm oranı. Başarı eşiği: "
                "100 nitelikli ziyarette en az %10."
            ),
            (
                "Amaç: Çekirdek sonucun tekrar kullanım değeri yaratıp yaratmadığını "
                "ölçmek. Yöntem: Sonucu 5 kullanıcıya kod yazmadan manuel olarak sun. "
                "Metrik: Tekrar kullanım veya ücretli pilot niyeti gösteren kişi sayısı. "
                "Başarı eşiği: En az 3 kişi."
            ),
        ]
        next_step = (
            "İlk adım: Önümüzdeki 48 saat içinde tanımlanan hedef müşteri profiline "
            "uyan 12 görüşme adayı belirleyin ve ilk üç görüşmeyi takvime koyun."
        )
        return AnalysisReport(
            summary=summary,
            problem_definition=problem_definition,
            target_analysis=target_analysis,
            value_proposition=value_proposition,
            riskiest_assumption=riskiest_assumption,
            risks=risks,
            interview_questions=interview_questions,
            mvp_experiments=mvp_experiments,
            next_step=next_step,
            scores=scores,
            source_note=source_note,
        )
