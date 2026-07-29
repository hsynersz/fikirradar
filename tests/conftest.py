"""Test paketini canlı proje verilerinden tamamen ayıran pytest yapılandırması."""

from __future__ import annotations

import os
from pathlib import Path
import shutil
import tempfile

import pytest


PROJECT_ROOT = Path(__file__).resolve().parent.parent
LIVE_DATABASE = PROJECT_ROOT / "data" / "fikirradar.db"
TEST_ROOT = Path(tempfile.mkdtemp(prefix="fikirradar-tests-")).resolve()
TEST_DOCUMENTS = TEST_ROOT / "documents"
TEST_DATABASE = TEST_ROOT / "data" / "fikirradar.db"
_ENVIRONMENT_NAMES = (
    "FIKIRRADAR_DOCUMENTS_DIR",
    "FIKIRRADAR_DATA_DIR",
    "FIKIRRADAR_DATABASE_PATH",
)
_PREVIOUS_ENVIRONMENT = {
    name: os.environ.get(name) for name in _ENVIRONMENT_NAMES
}

shutil.copytree(PROJECT_ROOT / "documents", TEST_DOCUMENTS)
os.environ["FIKIRRADAR_DOCUMENTS_DIR"] = str(TEST_DOCUMENTS)
os.environ["FIKIRRADAR_DATA_DIR"] = str(TEST_DATABASE.parent)
os.environ["FIKIRRADAR_DATABASE_PATH"] = str(TEST_DATABASE)


def _file_signature(path: Path) -> tuple[int, int] | None:
    """Dosyanın içerik değişimini salt-okunur boyut ve mtime imzasıyla izler."""

    if not path.exists():
        return None
    stat = path.stat()
    return stat.st_size, stat.st_mtime_ns


_LIVE_DATABASE_SIGNATURE = _file_signature(LIVE_DATABASE)


@pytest.fixture(scope="session", autouse=True)
def _protect_live_database() -> None:
    """Testlerin canlı SQLite dosyasına dokunmadığını oturum sonunda kanıtlar."""

    yield
    assert _file_signature(LIVE_DATABASE) == _LIVE_DATABASE_SIGNATURE


def pytest_sessionfinish() -> None:
    """Geçici test çalışma alanını kaldırıp önceki ortamı geri yükler."""

    shutil.rmtree(TEST_ROOT, ignore_errors=True)
    for name, previous in _PREVIOUS_ENVIRONMENT.items():
        if previous is None:
            os.environ.pop(name, None)
        else:
            os.environ[name] = previous
