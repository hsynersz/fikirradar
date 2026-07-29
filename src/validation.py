"""Kullanıcı girişleri için Streamlit'ten bağımsız doğrulama kuralları."""

from .config import MAX_INPUT_CHARS
from .models import IdeaContext

REQUIRED_FIELDS = (
    ("idea", "Girişim fikri"),
    ("target_customer", "Hedef müşteri kitlesi"),
    ("problem", "Çözülmek istenen problem"),
)


def validate_context(context: IdeaContext) -> list[str]:
    """Zorunlu ve aşırı uzun alanlar için anlaşılır Türkçe hatalar üretir."""

    errors: list[str] = []
    for field_name, label in REQUIRED_FIELDS:
        value = getattr(context, field_name)
        if not value:
            errors.append(f"{label} alanı zorunludur.")
        elif len(value) > MAX_INPUT_CHARS:
            errors.append(
                f"{label} en fazla {MAX_INPUT_CHARS:,} karakter olabilir.".replace(
                    ",", "."
                )
            )
    if len(context.alternatives) > MAX_INPUT_CHARS:
        errors.append(
            "Mevcut alternatifler veya rakipler alanı en fazla "
            f"{MAX_INPUT_CHARS:,} karakter olabilir.".replace(",", ".")
        )
    return errors

