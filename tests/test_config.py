"""Çalışma yollarının testte canlı veriden ayrıldığını doğrular."""

import os
from pathlib import Path

from src.config import BASE_DIR, DATABASE_PATH, DATA_DIR, DOCUMENTS_DIR


def test_pytest_uses_hermetic_environment_paths() -> None:
    """Test koleksiyonu proje içindeki canlı veritabanını kullanmamalıdır."""

    test_root = Path(os.environ["FIKIRRADAR_DATABASE_PATH"]).parent.parent

    assert DATABASE_PATH == Path(os.environ["FIKIRRADAR_DATABASE_PATH"])
    assert DATA_DIR == Path(os.environ["FIKIRRADAR_DATA_DIR"])
    assert DOCUMENTS_DIR == Path(os.environ["FIKIRRADAR_DOCUMENTS_DIR"])
    assert DATABASE_PATH.is_relative_to(test_root)
    assert DATABASE_PATH != BASE_DIR / "data" / "fikirradar.db"
