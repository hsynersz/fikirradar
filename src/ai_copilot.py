"""Yerel AI Copilot aksiyonları ve uygulanabilir MVP ürün planı."""

from dataclasses import dataclass
from math import isfinite
import re

from .ai_insights import LocalAIInsights
from .models import AnalysisReport, IdeaContext, RetrievedChunk, ScoreDetail


@dataclass(frozen=True)
class RoadmapStage:
    """MVP teslim yol haritasındaki tek zaman kutusu."""

    timebox: str
    title: str
    objective: str
    deliverable: str
    decision_gate: str


@dataclass(frozen=True)
class MVPBlueprint:
    """Fikri uygulanabilir ürün kapsamına dönüştüren yapılandırılmış plan."""

    archetype: str
    core_promise: str
    north_star_metric: str
    must_have: list[str]
    out_of_scope: list[str]
    acceptance_criteria: list[str]
    technical_plan: list[str]
    roadmap: list[RoadmapStage]
    launch_checklist: list[str]


@dataclass(frozen=True)
class CopilotAction:
    """Arayüzde gösterilen AI aksiyonunun tanımı."""

    action_id: str
    label: str
    description: str


@dataclass(frozen=True)
class CopilotResponse:
    """Bir AI aksiyon düğmesinin kullanıcıya sunduğu yapılandırılmış çıktı."""

    action_id: str
    eyebrow: str
    title: str
    summary: str
    bullets: list[str]
    next_action: str


COPILOT_ACTIONS = (
    CopilotAction(
        "sharpen",
        "AI · Fikri Keskinleştir",
        "Müşteri, problem ve farkı tek konumlandırma metninde birleştirir.",
    ),
    CopilotAction(
        "scope",
        "AI · MVP Mimarı",
        "İlk sürüm kapsamını ve bilinçli olarak dışarıda bırakılacakları seçer.",
    ),
    CopilotAction(
        "experiment",
        "AI · Deney Pilotu",
        "Deneyleri en zayıf varsayıma göre önceliklendirir.",
    ),
    CopilotAction(
        "stress_test",
        "AI · Risk Stres Testi",
        "Fikri durdurması veya yön değiştirtmesi gereken koşulları görünür kılar.",
    ),
    CopilotAction(
        "evidence",
        "AI · Kanıt Sentezi",
        "Yerel RAG eşleşmelerini kaynak, sayfa ve güven sinyaliyle özetler.",
    ),
    CopilotAction(
        "interview",
        "AI · Görüşme Tasarımcısı",
        "Tarafsız müşteri görüşmesi akışını ve kayıt planını hazırlar.",
    ),
    CopilotAction(
        "pitch",
        "AI · Pitch Yazarı",
        "Problemi, çözümü ve kanıt talebini kısa sunum metnine dönüştürür.",
    ),
)

ARCHETYPE_SIGNALS: dict[str, tuple[tuple[str, int], ...]] = {
    "Finans operasyon ürünü": (
        ("nakit", 4),
        ("banka ekstresi", 4),
        ("tahsilat*", 3),
        ("fatura*", 2),
        ("ödeme*", 2),
        ("finans*", 3),
        ("muhasebe*", 2),
    ),
    "Operasyon ve talep planlama ürünü": (
        ("restoran*", 4),
        ("mutfak*", 4),
        ("israf*", 4),
        ("menü*", 3),
        ("pos satış", 3),
        ("talep tahmin*", 4),
        ("satış tahmin*", 3),
        ("hazırlık miktar*", 3),
        ("stok plan*", 3),
    ),
    "İki taraflı keşif ve aktivasyon ürünü": (
        ("kampanya*", 3),
        ("kupon*", 3),
        ("pazar yeri", 4),
        ("iki taraflı", 5),
        ("alıcı ve satıcı", 4),
        ("hizmet veren", 3),
        ("teklif keşf*", 3),
        ("harita", 1),
    ),
    "Açıklanabilir AI karar destek ürünü": (
        ("yapay zekâ", 5),
        ("yapay zeka", 5),
        ("makine öğrenmesi", 5),
        ("karar destek", 4),
        ("sınıflandır*", 3),
        ("öneri sistemi", 3),
        ("açıklanabilir", 2),
        ("tahmin*", 1),
    ),
}

EXPERIMENT_PRIORITY_TERMS: dict[str, tuple[tuple[str, int], ...]] = {
    "Problem netliği": (
        ("problem", 5),
        ("sıklık", 4),
        ("görüşme", 3),
        ("somut", 3),
        ("son 30 gün", 2),
    ),
    "Hedef kitle netliği": (
        ("hedef müşteri", 5),
        ("segment", 4),
        ("görüşme", 3),
        ("kişi", 2),
        ("nitelikli", 2),
    ),
    "Uygulanabilirlik": (
        ("manuel", 5),
        ("prototip", 4),
        ("çekirdek sonuç", 4),
        ("operasyon", 3),
        ("pilot", 3),
    ),
    "Farklılaşma potansiyeli": (
        ("değer önerisi", 5),
        ("alternatif", 4),
        ("talep", 3),
        ("açılış sayfası", 3),
        ("dönüşüm", 3),
    ),
    "Doğrulanabilirlik": (
        ("başarı eşiği", 3),
        ("metrik", 2),
        ("dönüşüm", 4),
        ("pilot", 3),
        ("deney", 2),
    ),
}

DEFAULT_RISKS = (
    "Müşteri riski: Hedef kullanıcının yakın dönemli somut problem davranışı doğrulanmamış olabilir.",
    "Uygulama/operasyon riski: Çekirdek sonuç manuel pilotta tutarlı biçimde sunulamayabilir.",
    "Rekabet/farklılaşma riski: Kullanıcı mevcut alternatifini değiştirmeye yeterli neden görmeyebilir.",
)


def _compact(value: str, limit: int) -> str:
    cleaned = " ".join(value.split())
    if len(cleaned) <= limit:
        return cleaned
    return f"{cleaned[:limit].rsplit(' ', maxsplit=1)[0]}…"


def _signal_present(text: str, signal: str) -> bool:
    """Tam sözcük/ifade veya açıkça işaretlenmiş kök sinyalini güvenle eşleştirir."""

    is_prefix = signal.endswith("*")
    normalized_signal = signal[:-1] if is_prefix else signal
    suffix = r"\w*" if is_prefix else ""
    return bool(
        re.search(
            rf"(?<!\w){re.escape(normalized_signal.casefold())}{suffix}(?!\w)",
            text,
        )
    )


def _idea_archetype(context: IdeaContext) -> str:
    """Bütün bağlamı puanlayıp geniş substring yanlışlarını önleyen ürün tipi seçer."""

    combined = " ".join(
        (
            context.idea,
            context.target_customer,
            context.problem,
            context.alternatives,
        )
    ).casefold()
    ranked: list[tuple[int, int, str]] = []
    for priority, (archetype, signals) in enumerate(ARCHETYPE_SIGNALS.items()):
        score = sum(
            weight
            for signal, weight in signals
            if _signal_present(combined, signal)
        )
        ranked.append((score, -priority, archetype))
    best_score, _, best_archetype = max(ranked)
    return best_archetype if best_score >= 3 else "Dikey iş akışı ürünü"


def _weakest_score(report: AnalysisReport) -> ScoreDetail:
    """Eksik skor kartında da Copilot'un kullanabileceği güvenli odak kriterini seçer."""

    return min(
        report.scores,
        key=lambda item: (item.score, item.criterion),
        default=ScoreDetail(
            "Doğrulanabilirlik",
            1,
            "Skor kartı bulunmadığı için saha doğrulaması varsayılan odaktır.",
        ),
    )


def _rank_experiments(
    report: AnalysisReport,
    weakest: ScoreDetail,
    context: IdeaContext,
) -> list[str]:
    """Deneyleri en zayıf kritere katkısına göre kararlı biçimde sıralar."""

    if not report.mvp_experiments:
        return [
            (
                f"Amaç: {weakest.criterion} varsayımını doğrulamak. "
                f"Yöntem: {_compact(context.target_customer, 120)} profilinden beş kişiyle "
                "tek davranış odaklı mini pilot çalıştırın. "
                "Metrik: Önceden tanımlanan çekirdek davranışı tamamlayan kişi sayısı. "
                "Başarı eşiği: Beş kişinin en az üçü."
            )
        ]
    signals = EXPERIMENT_PRIORITY_TERMS.get(
        weakest.criterion,
        EXPERIMENT_PRIORITY_TERMS["Doğrulanabilirlik"],
    )
    ranked = []
    for index, experiment in enumerate(report.mvp_experiments):
        normalized = experiment.casefold()
        relevance = sum(
            weight
            for signal, weight in signals
            if _signal_present(normalized, signal)
        )
        ranked.append((-relevance, experiment.casefold(), index, experiment))
    return [item[-1] for item in sorted(ranked)]


def _risk(report: AnalysisReport, index: int) -> str:
    """Eksik veya boş risk satırını güvenli varsayılanla tamamlar."""

    if index < len(report.risks) and report.risks[index].strip():
        return report.risks[index].strip()
    return DEFAULT_RISKS[index]


def _source_sort_key(source: RetrievedChunk) -> tuple[float, str, int, int, str]:
    similarity = source.similarity if isfinite(source.similarity) else float("-inf")
    page_number = source.chunk.page_number
    return (
        -similarity,
        source.chunk.source_name.casefold(),
        page_number if page_number is not None else -1,
        source.chunk.chunk_index,
        source.chunk.text,
    )


def _strongest_sources(
    sources: list[RetrievedChunk],
) -> list[RetrievedChunk]:
    """Her belge/sayfa kimliği için en güçlü parçayı kararlı sırada tutar."""

    selected: list[RetrievedChunk] = []
    seen: set[tuple[str, int | None]] = set()
    for source in sorted(sources, key=_source_sort_key):
        identity = (source.chunk.source_name, source.chunk.page_number)
        if identity in seen:
            continue
        seen.add(identity)
        selected.append(source)
    return selected


def _product_specific_scope(
    archetype: str,
) -> tuple[str, list[str]]:
    if archetype == "Finans operasyon ürünü":
        return (
            "Haftalık önceden fark edilen kritik nakit açığı sayısı",
            [
                "CSV/Excel hareketlerini güvenli biçimde içe alma ve doğrulama",
                "30 günlük nakit riskini nedenleri ve güven düzeyiyle sıralama",
                "Tahsilat/ödeme önceliklerinden haftalık aksiyon listesi üretme",
            ],
        )
    if archetype == "Operasyon ve talep planlama ürünü":
        return (
            "Pilot ürünlerde haftalık israf maliyeti azalışı",
            [
                "POS satış ve israf verisini basit dosyayla içe alma",
                "Ürün bazında ertesi gün talep aralığı ve gerekçe gösterme",
                "Gerçekleşen satış/israfı kaydedip tahmin hatasını izleme",
            ],
        )
    if archetype == "İki taraflı keşif ve aktivasyon ürünü":
        return (
            "Haftalık doğrulanmış başarılı kullanım/aktivasyon sayısı",
            [
                "Doğrulanmış teklif veya fırsat oluşturma akışı",
                "Hedef kullanıcının filtreleme, keşif ve seçim akışı",
                "Gerçek kullanım sonucunu ölçen tek kullanımlık doğrulama olayı",
            ],
        )
    if archetype == "Açıklanabilir AI karar destek ürünü":
        return (
            "AI önerisinin doğru aksiyona dönüştüğü haftalık kullanıcı sayısı",
            [
                "Tek veri kaynağını kontrollü biçimde içe alma",
                "Bir çekirdek AI önerisini gerekçe ve güven sinyaliyle gösterme",
                "Kullanıcının öneriyi kabul/ret nedenini geri bildirmesi",
            ],
        )
    return (
        "Çekirdek sonucu tamamlayan haftalık aktif kullanıcı oranı",
        [
            "Tek ve ölçülebilir çekirdek kullanıcı işi",
            "Sonucun tamamlandığını kaydeden olay/geri bildirim",
            "Pilot kullanıcı için basit durum ve takip ekranı",
        ],
    )


def build_mvp_blueprint(
    context: IdeaContext,
    report: AnalysisReport,
    insights: LocalAIInsights,
) -> MVPBlueprint:
    """Analizi ürün kapsamı, teknik plan ve kabul kapılarına dönüştürür."""

    archetype = _idea_archetype(context)
    north_star, product_scope = _product_specific_scope(archetype)
    core_promise = (
        "İlk hedef kullanıcıya tek vaat: "
        f"“{_compact(context.problem, 145)}” sorununu tek ölçülebilir "
        "iş akışında azaltmak."
    )
    weakest = _weakest_score(report)
    evidence_gate = max(50, insights.evidence_strength)
    must_have = [
        *product_scope,
        "Temel olaylar, başarı metriği ve kullanıcı geri bildirimi için ölçüm katmanı",
    ]
    out_of_scope = [
        "İlk pilot kanıtlanmadan çoklu rol, gelişmiş yetki ve kurumsal yönetim",
        "Çekirdek iş akışı doğrulanmadan tam otomasyon ve pahalı entegrasyonlar",
        "Tek segmentte tekrar kullanım görülmeden geniş pazar ve özellik kataloğu",
        "Açıklama ve insan onayı olmadan otonom kritik karar verme",
    ]
    acceptance_criteria = [
        "Hedef profile uyan 5 pilot kullanıcının en az 4'ü çekirdek işi yardım almadan tamamlar.",
        "İlk değer anına ulaşma süresi pilot oturumlarının en az %80'inde 5 dakikanın altındadır.",
        "En az 3 pilot kullanıcı yedi gün içinde tekrar kullanım veya ücretli pilot niyeti gösterir.",
        f"Yerel metodolojik kaynak ilgisi en az %{evidence_gate} olur ve her kritik AI önerisi gerekçesini gösterir.",
        f"“{weakest.criterion}” skoru saha kanıtıyla en az bir puan yükseltilir veya fikir yön değiştirir.",
    ]
    technical_plan = [
        "Arayüz · Streamlit ürün paneli; hızlı pilot, responsive çalışma alanı ve indirilebilir çıktılar",
        "Uygulama katmanı · Saf Python servisleri; UI'dan ayrılmış analiz, AI ve rapor modülleri",
        "Yerel AI · scikit-learn TF-IDF/cosine similarity ve açıklanabilir karar kuralları",
        "Veri · SQLite belge indeksi; kullanıcı girdileri yalnızca oturum belleğinde",
        "Üretim geçidi · Pilot kanıtından sonra FastAPI, PostgreSQL, kimlik doğrulama ve gözlemlenebilirlik",
    ]
    roadmap = [
        RoadmapStage(
            "Hafta 1",
            "Kanıt ve kapsam",
            "En riskli müşteri/problem varsayımını saha verisiyle daraltmak.",
            "12 görüşme adayı, 5 görüşme, tek başarı metriği ve kapsam dışı listesi.",
            "En az 3 güçlü geçmiş davranış kanıtı yoksa segmenti değiştir.",
        ),
        RoadmapStage(
            "Hafta 2",
            "Concierge prototip",
            "Çekirdek sonucu kod yazmadan veya yarı manuel sunmak.",
            "Tıklanabilir akış, manuel operasyon kartı ve 5 kullanılabilirlik oturumu.",
            "4/5 kullanıcı çekirdek işi tamamlayamıyorsa akışı yeniden tasarla.",
        ),
        RoadmapStage(
            "Hafta 3",
            "Çalışan MVP",
            "Yalnızca must-have kapsamını ölçüm katmanıyla çalıştırmak.",
            "Tek uçtan uca akış, olay kaydı, hata durumu ve geri bildirim kanalı.",
            "Kritik akış ve veri kaybı hataları kapanmadan pilot açma.",
        ),
        RoadmapStage(
            "Hafta 4",
            "Pilot ve karar",
            "Gerçek davranış, tekrar kullanım ve ödeme sinyalini ölçmek.",
            "5 pilot kullanıcı, metrik panosu, öğrenme özeti ve devam/yön değiştir kararı.",
            "3/5 tekrar kullanım veya ücretli niyet yoksa özellik değil varsayım değiştir.",
        ),
    ]
    launch_checklist = [
        "Zorunlu alan, boş durum, hata ve yeniden deneme akışları doğrulandı",
        "Her AI çıktısında yöntem, metodolojik kaynak sınırı veya gerekçe görünür",
        "Başarı metriği ve olay isimleri pilot başlamadan sabitlendi",
        "Kullanıcı girdisi uzak servise gönderilmiyor ve geçmiş varsayılan olarak tutulmuyor",
        "Pilot sahibi, destek kanalı ve devam/yön değiştirme tarihi belirlendi",
    ]
    return MVPBlueprint(
        archetype=archetype,
        core_promise=core_promise,
        north_star_metric=north_star,
        must_have=must_have,
        out_of_scope=out_of_scope,
        acceptance_criteria=acceptance_criteria,
        technical_plan=technical_plan,
        roadmap=roadmap,
        launch_checklist=launch_checklist,
    )


def run_copilot_action(
    action_id: str,
    context: IdeaContext,
    report: AnalysisReport,
    insights: LocalAIInsights,
    blueprint: MVPBlueprint,
    sources: list[RetrievedChunk] | None = None,
) -> CopilotResponse:
    """Seçilen AI düğmesi için bağlama özel ve deterministik çıktı üretir."""

    weakest = _weakest_score(report)
    alternative = (
        _compact(context.alternatives, 180)
        if context.alternatives
        else "manuel yöntem, erteleme veya hiçbir şey yapmama"
    )

    if action_id == "sharpen":
        return CopilotResponse(
            action_id,
            "AI KONUMLANDIRMA",
            "Fikrin keskinleştirilmiş çerçevesi",
            blueprint.core_promise,
            [
                f"İlk müşteri · {_compact(context.target_customer, 200)}",
                f"Doğrulanacak iş · {_compact(context.problem, 220)}",
                f"Yerine geçilecek davranış · {alternative}",
                f"Başarı sinyali · {blueprint.north_star_metric}",
            ],
            (
                insights.coach_suggestions[0]
                if insights.coach_suggestions
                else "Müşteri, problem ve ölçülebilir farkı tek saha varsayımında netleştirin."
            ),
        )
    if action_id == "scope":
        return CopilotResponse(
            action_id,
            "AI ÜRÜN MİMARI",
            "İlk sürümde yalnızca kanıt üreten kapsam",
            (
                f"{blueprint.archetype}. İlk sürüm dört must-have yetenekle sınırlandırıldı; "
                "geri kalan özellikler pilot davranışı görülene kadar bilinçli olarak ertelendi."
            ),
            [
                *(f"MUST · {item}" for item in blueprint.must_have),
                *(f"ŞİMDİ DEĞİL · {item}" for item in blueprint.out_of_scope[:2]),
            ],
            blueprint.roadmap[0].decision_gate,
        )
    if action_id == "experiment":
        ranked_experiments = _rank_experiments(report, weakest, context)
        return CopilotResponse(
            action_id,
            "AI DENEY PİLOTU",
            f"Önce “{weakest.criterion}” varsayımını test edin",
            (
                f"Bu kriter {weakest.score}/10 ile en zayıf halka. Deney sırası özellik "
                "geliştirme kolaylığına değil, yanlış çıkarsa fikri en çok değiştirecek kanıta göre belirlendi."
            ),
            [
                f"P{index} · {experiment}"
                for index, experiment in enumerate(ranked_experiments, start=1)
            ],
            (
                insights.action_plan[-1]
                if insights.action_plan
                else "Deney başlamadan başarı eşiğini yazın ve sonuçta devam/yön değiştirme kararı verin."
            ),
        )
    if action_id == "stress_test":
        return CopilotResponse(
            action_id,
            "AI RİSK STRES TESTİ",
            "Devam etmeme koşullarını geliştirmeden önce belirleyin",
            (
                "Başarısızlık ölçütleri önceden yazıldığında ekip, zayıf sinyalleri "
                "başarı gibi yorumlamak yerine yön değiştirme kararını zamanında verebilir."
            ),
            [
                f"STOP 01 · {_risk(report, 0)} Eşik: 5 görüşmenin 3'ünde yakın dönemli somut olay yok.",
                f"STOP 02 · {_risk(report, 1)} Eşik: Manuel pilotta çekirdek sonuç tutarlı sunulamıyor.",
                f"STOP 03 · {_risk(report, 2)} Eşik: 5 pilotun 3'ü mevcut alternatifi değiştirmiyor.",
            ],
            "Her STOP koşulu için kanıt sahibi ve karar tarihi atayın; koşul gerçekleşirse kapsamı büyütmeyin.",
        )
    if action_id == "evidence":
        source_list = _strongest_sources(sources or [])
        if not source_list:
            return CopilotResponse(
                action_id,
                "AI KANIT SENTEZİ",
                "Bu fikir için yeterli yerel metodolojik kaynak eşleşmesi bulunamadı",
                (
                    "AI motoru kaynak uydurmadı. Mevcut belge koleksiyonunda benzerlik "
                    "eşiğini geçen bir parça olmadığı için bu çıktı yalnızca eksik kanıtı gösterir."
                ),
                [
                    "KAYNAK DURUMU · Eşik üstü metodolojik eşleşme yok",
                    "GÜVENLİK KAPISI · Kaynaksız yorum güvenilir bilgi olarak sunulmadı",
                    "İYİLEŞTİRME · Problem, müşteri ve mevcut davranış bağlamını daha somut yazın",
                ],
                "İlgili bir belge ekleyip indeksi yenileyin veya fikri daha somut terimlerle yeniden analiz edin.",
            )

        evidence_bullets: list[str] = []
        for source in source_list:
            page_label = (
                f" · Sayfa {source.chunk.page_number}"
                if source.chunk.page_number is not None
                else ""
            )
            evidence_bullets.append(
                f"KAYNAK · {source.chunk.source_name}{page_label} · "
                f"Benzerlik %{source.similarity * 100:.1f} · "
                f"{_compact(source.chunk.text, 150)}"
            )
            if len(evidence_bullets) == 4:
                break
        return CopilotResponse(
            action_id,
            "AI KANIT SENTEZİ",
            f"{len(evidence_bullets)} izlenebilir kaynak sinyali",
            (
                f"Yerel RAG motoru metodolojik kaynak ilgisini %{insights.evidence_strength} "
                f"olarak hesapladı; bu değer pazar talebini kanıtlamaz. Ortak kavramlar: "
                f"{', '.join(insights.key_terms) or 'belirgin ortak kavram yok'}."
            ),
            evidence_bullets,
            (
                "Bu kaynağın hangi varsayımı metodolojik olarak desteklediğini görüşme bulgularınızla karşılaştırın."
                if len(evidence_bullets) == 1
                else "En güçlü iki kaynağın hangi varsayımı metodolojik olarak desteklediğini görüşme bulgularınızla karşılaştırın."
            ),
        )
    if action_id == "interview":
        interview_questions = report.interview_questions or [
            f"“{_compact(context.problem, 150)}” durumuyla en son ne zaman karşılaştınız ve ne yaptınız?",
            "Bu durum son bir ayda kaç kez yaşandı ve her seferinde nasıl çözüldü?",
            f"Bugün bu ihtiyacı {_compact(alternative, 120)} ile çözmenin en zor tarafı nedir?",
        ]
        return CopilotResponse(
            action_id,
            "AI GÖRÜŞME TASARIMCISI",
            "Tarafsız problem görüşmesi akışı",
            (
                f"İlk görüşme profili: {_compact(context.target_customer, 190)}. "
                "Sorular çözümü satmak yerine geçmiş davranışı, sıklığı, maliyeti ve mevcut alternatifi araştırır."
            ),
            [
                *(f"SORU {index:02d} · {question}" for index, question in enumerate(interview_questions, start=1)),
                "KAYIT ŞABLONU · Son olay / sıklık / mevcut çözüm / kayıp / karar yetkisi / doğrudan alıntı",
            ],
            "Beş görüşme planlayın; aynı soruları aynı sırayla sorun ve yalnızca gözlenen davranış kanıtlarını işaretleyin.",
        )
    if action_id == "pitch":
        return CopilotResponse(
            action_id,
            "AI PITCH YAZARI",
            "60 saniyelik doğrulama odaklı anlatı",
            (
                f"{_compact(context.target_customer, 145)} bugün "
                f"{_compact(context.problem, 170)}. Önerilen ürün, "
                f"{_compact(context.idea, 180)} İlk hedefimiz ürünün büyüklüğünü değil, "
                f"“{blueprint.north_star_metric}” sinyalini gerçek pilot davranışıyla kanıtlamak."
            ),
            [
                f"Problem · {_compact(context.problem, 190)}",
                f"Alternatif · {alternative}",
                f"Çözüm · {_compact(context.idea, 190)}",
                f"Kanıt talebi · {report.riskiest_assumption}",
            ],
            "Bu metni satış sunumu olarak değil, beş pilot kullanıcıdan davranış kanıtı istemek için kullanın.",
        )
    raise ValueError(f"Bilinmeyen AI Copilot aksiyonu: {action_id}")


def copilot_response_markdown(response: CopilotResponse) -> str:
    """Tek bir AI çıktısını indirilebilir, düzenlenebilir Markdown metnine çevirir."""

    bullet_lines = "\n".join(f"- {item}" for item in response.bullets)
    return (
        f"# {response.title}\n\n"
        f"**{response.eyebrow}**\n\n"
        f"{response.summary}\n\n"
        f"{bullet_lines}\n\n"
        f"## Sonraki aksiyon\n\n{response.next_action}\n"
    )


def build_copilot_package(
    context: IdeaContext,
    report: AnalysisReport,
    insights: LocalAIInsights,
    blueprint: MVPBlueprint,
    sources: list[RetrievedChunk] | None = None,
) -> str:
    """Tüm AI araçlarının çıktılarını tek bir uygulanabilir çalışma paketinde birleştirir."""

    sections = []
    for action in COPILOT_ACTIONS:
        response = run_copilot_action(
            action.action_id,
            context,
            report,
            insights,
            blueprint,
            sources=sources,
        )
        sections.append(copilot_response_markdown(response))
    return (
        "# FikirRadar · Tam AI Çalışma Paketi\n\n"
        "> Yerel TF-IDF, cosine similarity ve açıklanabilir karar kurallarıyla üretildi. "
        "Üretken bulut modeli veya uzak API kullanılmadı.\n\n"
        + "\n\n---\n\n".join(sections)
    )
