"""Form girdisi temizleme ve doğrulama testleri."""

import pytest

from src.config import MAX_INPUT_CHARS
from src.models import IdeaContext
from src.validation import validate_context


def test_raw_values_are_trimmed() -> None:
    """Baş ve son boşluklar analiz bağlamına taşınmamalıdır."""

    context = IdeaContext.from_raw("  fikir  ", "  müşteri  ", "  problem  ", "  ")

    assert context.idea == "fikir"
    assert context.target_customer == "müşteri"
    assert context.problem == "problem"
    assert context.alternatives == ""


def test_all_empty_required_fields_return_three_turkish_errors() -> None:
    """Tamamen boş form her zorunlu alanı ayrı ve anlaşılır biçimde bildirmelidir."""

    context = IdeaContext.from_raw("", " ", "\n", "")

    errors = validate_context(context)

    assert errors == [
        "Girişim fikri alanı zorunludur.",
        "Hedef müşteri kitlesi alanı zorunludur.",
        "Çözülmek istenen problem alanı zorunludur.",
    ]


@pytest.mark.parametrize(
    ("context", "expected_label"),
    [
        (IdeaContext("", "öğrenciler", "kampanya bulunamıyor"), "Girişim fikri"),
        (IdeaContext("kampanya platformu", "", "kampanya bulunamıyor"), "Hedef müşteri"),
        (IdeaContext("kampanya platformu", "öğrenciler", ""), "problem"),
    ],
)
def test_each_missing_required_field_is_reported(
    context: IdeaContext,
    expected_label: str,
) -> None:
    """Tek boş zorunlu alan yalnızca ilgili kullanıcı hatasını üretmelidir."""

    errors = validate_context(context)

    assert len(errors) == 1
    assert expected_label in errors[0]


def test_excessively_long_input_is_rejected() -> None:
    """Programatik çağrıda arayüz sınırını aşan metin kontrollü hata üretmelidir."""

    context = IdeaContext(
        idea="x" * (MAX_INPUT_CHARS + 1),
        target_customer="öğrenciler",
        problem="kampanya bulunamıyor",
    )

    errors = validate_context(context)

    assert len(errors) == 1
    assert f"{MAX_INPUT_CHARS:,}".replace(",", ".") in errors[0]


def test_very_short_but_nonempty_input_remains_operational() -> None:
    """Kısa giriş çökmemeli; içerik kalitesi puanlama katmanına bırakılmalıdır."""

    context = IdeaContext.from_raw("x", "y", "z", "")

    assert validate_context(context) == []
