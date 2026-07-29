"""Streamlit uygulamasının form ve sonuç akışı için bütünleşme testleri."""

from streamlit.testing.v1 import AppTest


def _load_app() -> AppTest:
    """Uygulamayı test çalışma zamanında başlatıp istisnasız döndürür."""

    app = AppTest.from_file("app.py", default_timeout=30)
    app.run()
    assert len(app.exception) == 0
    return app


def _button(app: AppTest, label: str):
    """Erişilebilir etiketiyle tek Streamlit düğmesini bulur."""

    matches = [button for button in app.button if button.label == label]
    assert len(matches) == 1
    return matches[0]


def _text_area(app: AppTest, label: str):
    """Erişilebilir etiketiyle tek metin alanını bulur."""

    matches = [area for area in app.text_area if area.label == label]
    assert len(matches) == 1
    return matches[0]


def test_app_renders_required_form_and_sidebar_metrics() -> None:
    """Başlık, dört alan, üç düğme ve indeks sayaçları görünür olmalıdır."""

    app = _load_app()

    assert len(app.title) == 1
    assert "FikirRadar" in app.title[0].value
    assert len(app.text_area) == 4
    assert len(app.selectbox) == 1
    assert app.selectbox[0].label == "Detaylı örnek senaryo"
    assert {button.label for button in app.button} >= {
        "Belgeleri Yeniden İndeksle",
        "Fikri Analiz Et",
        "Örnek fikri forma doldur",
        "✦ AI Demoyu Çalıştır",
        "✦ Örnekle AI Komuta Merkezini Aç",
    }
    assert len(app.metric) == 2
    assert {metric.label for metric in app.metric} == {"Belge", "Parça"}


def test_empty_form_shows_three_turkish_errors() -> None:
    """Boş form gönderimi teknik hata yerine üç kullanıcı mesajı göstermelidir."""

    app = _load_app()

    _button(app, "Fikri Analiz Et").click().run()

    assert len(app.exception) == 0
    assert [error.value for error in app.error] == [
        "Girişim fikri alanı zorunludur.",
        "Hedef müşteri kitlesi alanı zorunludur.",
        "Çözülmek istenen problem alanı zorunludur.",
    ]


def test_example_button_and_analysis_produce_complete_result() -> None:
    """Örnek doldurma girdileri korumalı ve analiz sonuçlarını üretmelidir."""

    app = _load_app()

    _button(app, "Örnek fikri forma doldur").click().run()
    assert all(text_area.value.strip() for text_area in app.text_area)

    _button(app, "Fikri Analiz Et").click().run()

    assert len(app.exception) == 0
    assert len(app.error) == 0
    assert any(
        "Girişim Doğrulama Raporu" in header.value for header in app.header
    )
    assert {metric.label for metric in app.metric} >= {
        "Doğrulama skoru",
        "Metodolojik kaynak ilgisi",
        "Gerçek kaynak",
        "Hazır deney",
        "AI girdi netliği",
        "Kapsanan alan",
    }
    assert len(app.get("progress")) == 11
    assert len(app.checkbox) == 5
    assert len(app.dataframe) == 1
    assert len(app.expander) >= 1
    assert all(text_area.value.strip() for text_area in app.text_area)


def test_selected_ai_example_populates_rich_scenario_content() -> None:
    """Seçilen profesyonel örnek, varsayılan yerine dört alana da aktarılmalıdır."""

    app = _load_app()
    app.selectbox[0].select("NakitPilot AI · KOBİ nakit akışı").run()

    _button(app, "Örnek fikri forma doldur").click().run()

    idea = _text_area(app, "Girişim fikri *").value
    problem = _text_area(app, "Çözülmek istenen problem *").value
    alternatives = _text_area(app, "Mevcut alternatifler veya rakipler").value
    assert "yapay zekâ destekli" in idea
    assert len(problem.split()) >= 25
    assert "Excel" in alternatives


def test_turkish_emoji_and_html_like_input_is_handled_as_text() -> None:
    """Türkçe, emoji ve HTML benzeri giriş analiz akışını bozmamalıdır."""

    app = _load_app()
    values = (
        "<b>Öğrenciler için bütçe uygulaması 😊</b>",
        "İstanbul'daki 18-25 yaş üniversite öğrencileri",
        "Öğrenciler güncel ve uygun fiyatlı seçenekleri kolayca bulamıyor",
        "<script>alert('x')</script> ve sosyal medya",
    )
    for text_area, value in zip(app.text_area, values):
        text_area.input(value)

    _button(app, "Fikri Analiz Et").click().run()

    assert len(app.exception) == 0
    assert len(app.error) == 0
    assert any(
        "Girişim Doğrulama Raporu" in header.value for header in app.header
    )


def test_reindex_button_completes_without_exception() -> None:
    """Kenar çubuğundaki yeniden indeksleme temiz bir yeniden çalışma yapmalıdır."""

    app = _load_app()

    _button(app, "Belgeleri Yeniden İndeksle").click().run()

    assert len(app.exception) == 0
    assert any("İndeks yenilendi:" in success.value for success in app.success)


def test_completed_analysis_offers_export_and_report_identity() -> None:
    """Tamamlanan rapor indirilebilir olmalı ve kararlı rapor kodunu göstermelidir."""

    app = _load_app()
    _button(app, "Örnek fikri forma doldur").click().run()
    _button(app, "Fikri Analiz Et").click().run()
    app.run()

    downloads = app.get("download_button")
    captions = [caption.value for caption in app.caption]

    assert len(app.exception) == 0
    assert len(downloads) == 2
    assert {download.label for download in downloads} == {
        "Tam Rapor · Markdown",
        "Çalışma Alanı · JSON",
    }
    assert any("Rapor kodu: FR-" in caption for caption in captions)
    assert any("FikirRadar v2.1.0" in caption for caption in captions)


def test_one_click_ai_demo_opens_complete_workspace() -> None:
    """Hero eylemi form göndermeden örnek analizi ve yedi AI aracını açmalıdır."""

    app = _load_app()

    _button(app, "✦ Örnekle AI Komuta Merkezini Aç").click().run()

    assert len(app.exception) == 0
    assert len(app.error) == 0
    assert any(
        "Girişim Doğrulama Raporu" in header.value for header in app.header
    )
    assert {
        action
        for action in (
            "AI · Fikri Keskinleştir",
            "AI · MVP Mimarı",
            "AI · Deney Pilotu",
            "AI · Risk Stres Testi",
            "AI · Kanıt Sentezi",
            "AI · Görüşme Tasarımcısı",
            "AI · Pitch Yazarı",
        )
        if action in {button.label for button in app.button}
    } == {
        "AI · Fikri Keskinleştir",
        "AI · MVP Mimarı",
        "AI · Deney Pilotu",
        "AI · Risk Stres Testi",
        "AI · Kanıt Sentezi",
        "AI · Görüşme Tasarımcısı",
        "AI · Pitch Yazarı",
    }


def test_ai_copilot_buttons_generate_contextual_output() -> None:
    """Yedi AI düğmesi görünür olmalı ve seçilen aksiyon gerçek çıktı üretmelidir."""

    app = _load_app()
    _button(app, "Örnek fikri forma doldur").click().run()
    _button(app, "Fikri Analiz Et").click().run()
    app.run()

    labels = {button.label for button in app.button}
    assert labels >= {
        "AI · Fikri Keskinleştir",
        "AI · MVP Mimarı",
        "AI · Deney Pilotu",
        "AI · Risk Stres Testi",
        "AI · Kanıt Sentezi",
        "AI · Görüşme Tasarımcısı",
        "AI · Pitch Yazarı",
        "✦ Tüm AI Paketini Üret",
    }

    _button(app, "AI · Kanıt Sentezi").click().run()

    assert len(app.exception) == 0
    assert any(
        "izlenebilir kaynak sinyali" in item.value
        for item in app.subheader
    )
    assert {download.label for download in app.get("download_button")} >= {
        "Seçili AI Çıktısını İndir",
        "Tam AI Paketini İndir",
    }


def test_run_all_ai_package_completes_every_tool_and_renders_bundle() -> None:
    """Toplu AI eylemi yedi aracı çalıştırmalı ve bütün paketi görünür kılmalıdır."""

    app = _load_app()
    _button(app, "Örnek fikri forma doldur").click().run()
    _button(app, "Fikri Analiz Et").click().run()
    app.run()

    _button(app, "✦ Tüm AI Paketini Üret").click().run()

    assert len(app.exception) == 0
    assert any(
        "Yedi uzman çıktı birlikte hazır" in item.value
        for item in app.subheader
    )
    bundle_labels = [
        item.label
        for item in app.expander
        if item.label[:2].isdigit() and " · " in item.label
    ]
    assert len(bundle_labels) == 7


def test_every_ai_button_runs_and_keeps_generated_state() -> None:
    """Yedi AI düğmesinin her biri tıklanmalı, çıktı üretmeli ve ilerlemeyi korumalıdır."""

    app = _load_app()
    _button(app, "✦ Örnekle AI Komuta Merkezini Aç").click().run()
    expected_outputs = {
        "AI · Fikri Keskinleştir": "Fikrin keskinleştirilmiş çerçevesi",
        "AI · MVP Mimarı": "İlk sürümde yalnızca kanıt üreten kapsam",
        "AI · Deney Pilotu": "varsayımını test edin",
        "AI · Risk Stres Testi": "Devam etmeme koşullarını",
        "AI · Kanıt Sentezi": "izlenebilir kaynak",
        "AI · Görüşme Tasarımcısı": "Tarafsız problem görüşmesi akışı",
        "AI · Pitch Yazarı": "60 saniyelik doğrulama odaklı anlatı",
    }

    for label, expected_title in expected_outputs.items():
        _button(app, label).click().run()
        assert len(app.exception) == 0
        assert any(
            expected_title in item.value
            for item in app.subheader
        ), label

    captions = [caption.value for caption in app.caption]
    assert captions.count("● ÇIKTI ÜRETİLDİ") == 7
    assert any("7/7 tamamlandı" in caption for caption in captions)


def test_new_analysis_action_clears_form_and_previous_report() -> None:
    """Yeni analiz eylemi eski kullanıcı girdilerini ve raporu temizlemelidir."""

    app = _load_app()
    _button(app, "Örnek fikri forma doldur").click().run()
    _button(app, "Fikri Analiz Et").click().run()
    assert any(
        "Girişim Doğrulama Raporu" in header.value for header in app.header
    )

    _button(app, "Yeni Analiz Başlat").click().run()

    assert len(app.exception) == 0
    assert all(not text_area.value for text_area in app.text_area)
    assert not any(
        "Girişim Doğrulama Raporu" in header.value for header in app.header
    )
    assert any(
        "Yeni analiz alanı hazır." in success.value for success in app.success
    )
