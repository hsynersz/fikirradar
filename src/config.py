"""Uygulama genelinde kullanılan sabitler ve dosya yolları."""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _configured_path(environment_name: str, default: Path) -> Path:
    """Ortam değişkenindeki yolu proje köküne göre güvenli biçimde çözer."""

    configured = os.environ.get(environment_name, "").strip()
    if not configured:
        return default
    path = Path(configured).expanduser()
    return path if path.is_absolute() else BASE_DIR / path


DOCUMENTS_DIR = _configured_path(
    "FIKIRRADAR_DOCUMENTS_DIR",
    BASE_DIR / "documents",
)
DATA_DIR = _configured_path("FIKIRRADAR_DATA_DIR", BASE_DIR / "data")
DATABASE_PATH = _configured_path(
    "FIKIRRADAR_DATABASE_PATH",
    DATA_DIR / "fikirradar.db",
)

SUPPORTED_EXTENSIONS = {".txt", ".md", ".pdf"}
CHUNK_SIZE = 850
CHUNK_OVERLAP = 120
MAX_DOCUMENT_BYTES = 8 * 1024 * 1024
MAX_PDF_PAGES = 200
MAX_TOTAL_CHUNKS = 5_000
TOP_K = 5
MIN_SIMILARITY = 0.04
SOURCE_PREVIEW_LENGTH = 360
MAX_INPUT_CHARS = 5_000

TURKISH_STOP_WORDS = frozenset(
    {
        "acaba",
        "ama",
        "ancak",
        "bir",
        "bu",
        "da",
        "de",
        "daha",
        "gibi",
        "hangi",
        "hem",
        "için",
        "ile",
        "ise",
        "mı",
        "mi",
        "mu",
        "mü",
        "nasıl",
        "ne",
        "nedir",
        "neden",
        "olarak",
        "olan",
        "şu",
        "ve",
        "veya",
        "yapılır",
    }
)

APP_TITLE = "FikirRadar | Girişim Fikri Doğrulama Asistanı"
APP_VERSION = "2.1.0"
APP_DESCRIPTION = (
    "Fikrinizi geliştirmeye başlamadan önce problem, müşteri ve "
    "varsayımlarınızı test edin."
)
SOURCE_GAP_MESSAGE = (
    "Yüklenen kaynaklarda bu değerlendirmeyi destekleyecek yeterli bilgi bulunamadı."
)
