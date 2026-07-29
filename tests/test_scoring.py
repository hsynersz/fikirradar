"""Deterministik puanlama kuralları için birim testleri."""

from src.models import IdeaContext
from src.scoring import score_idea, score_target_clarity


def test_specific_target_scores_higher_than_vague_target() -> None:
    """Sınırlandırılmış hedef kitle genel hedef kitleden yüksek puan almalıdır."""

    vague = score_target_clarity("Herkes")
    specific = score_target_clarity(
        "18-25 yaş arası İstanbul'daki üniversite öğrencileri"
    )

    assert specific.score > vague.score


def test_all_scores_stay_between_one_and_ten() -> None:
    """Tüm ölçütler kullanıcıya vaat edilen 1-10 aralığında kalmalıdır."""

    context = IdeaContext(
        idea="Yerel işletmeler için basit web tabanlı randevu uygulaması",
        target_customer="İstanbul'da çalışan 2-10 kişilik küçük kuaför işletmeleri",
        problem=(
            "İşletmeler telefonla gelen randevuları takip ederken zaman kaybediyor "
            "ve çakışan kayıtlar nedeniyle müşteri kaybı yaşıyor."
        ),
        alternatives="Kağıt ajanda ve genel takvim uygulamaları",
    )

    scores = score_idea(context)

    assert len(scores) == 5
    assert all(1 <= item.score <= 10 for item in scores)


def test_specific_idea_outscores_vague_idea_on_required_criteria() -> None:
    """Net fikir; problem, hedef kitle ve doğrulanabilirlikte daha yüksek olmalıdır."""

    vague = IdeaContext(
        idea="Herkes için güzel bir uygulama.",
        target_customer="Herkes.",
        problem="İnsanların sorunlarını çözmek.",
        alternatives="Bilmiyorum.",
    )
    specific = IdeaContext(
        idea=(
            "Üniversite öğrencilerine kampüs çevresindeki uygun fiyatlı günlük "
            "yemekleri gösteren bir web uygulaması."
        ),
        target_customer=(
            "18-25 yaş arasındaki, kampüs yakınında yaşayan ve sınırlı yemek "
            "bütçesi bulunan üniversite öğrencileri."
        ),
        problem=(
            "Öğrenciler kampüs çevresindeki güncel ve uygun fiyatlı yemek "
            "seçeneklerini tek bir yerden göremiyor."
        ),
        alternatives=(
            "Sosyal medya sayfaları, Google Maps ve restoranların kendi menüleri."
        ),
    )

    vague_scores = {item.criterion: item.score for item in score_idea(vague)}
    specific_scores = {item.criterion: item.score for item in score_idea(specific)}

    for criterion in (
        "Problem netliği",
        "Hedef kitle netliği",
        "Doğrulanabilirlik",
    ):
        assert specific_scores[criterion] > vague_scores[criterion]


def test_scoring_is_deterministic_and_explained() -> None:
    """Aynı bağlam her çağrıda aynı puan ve dolu gerekçeleri üretmelidir."""

    context = IdeaContext(
        idea="Öğrenciler için yerel kampanya web uygulaması",
        target_customer="18-25 yaş arası üniversite öğrencileri",
        problem="Öğrenciler güncel indirimleri tek yerde bulamıyor",
        alternatives="Sosyal medya sayfaları",
    )

    first = score_idea(context)
    second = score_idea(context)

    assert first == second
    assert all(item.reason.strip() for item in first)


def test_keyword_stuffing_and_repetition_cannot_manufacture_high_scores() -> None:
    """Bağlamsız sinyal listeleri ve tekrarlar güçlü fikir kanıtı sayılmamalıdır."""

    context = IdeaContext(
        idea=(
            "mobil web platform uygulama hizmet özel yerel hızlı otomatik "
            "odaklı yalnızca kişiselleştirilmiş"
        ),
        target_customer=(
            "18-25 yaş İstanbul üniversite öğrenci çalışan işletme kobi "
            "freelance ebeveyn mahalle sektör uzman şehir bölge"
        ),
        problem=(
            "zorlanıyor kaybediyor bulamıyor gecikiyor maliyet zaman hata ihtiyaç "
            "sorun sorun sorun sorun"
        ),
        alternatives=(
            "özel yerel yakın hızlı kişiselleştirilmiş yalnızca odaklı otomatik"
        ),
    )

    scores = score_idea(context)

    assert all(item.score <= 5 for item in scores)
    assert any(
        "tekrar" in item.reason.casefold()
        or "anahtar kelime" in item.reason.casefold()
        for item in scores
    )


def test_quality_guard_keeps_natural_context_scores_stable() -> None:
    """Doğal ve ayrıntılı bir bağlam yeni koruma nedeniyle puan kaybetmemelidir."""

    context = IdeaContext(
        idea="Yerel işletmeler için basit web tabanlı randevu uygulaması",
        target_customer="İstanbul'da çalışan 2-10 kişilik küçük kuaför işletmeleri",
        problem=(
            "İşletmeler telefonla gelen randevuları takip ederken zaman kaybediyor "
            "ve çakışan kayıtlar nedeniyle müşteri kaybı yaşıyor."
        ),
        alternatives="Kağıt ajanda ve genel takvim uygulamaları",
    )

    assert [item.score for item in score_idea(context)] == [8, 7, 8, 6, 8]
