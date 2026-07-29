"""Teknik hata mesajlarının Türkçeleştirilmesi testleri."""

import sqlite3

from src.errors import user_error_message


def test_locked_database_error_is_user_friendly() -> None:
    """SQLite kilidi traceback veya İngilizce teknik mesaj olarak gösterilmemelidir."""

    message = user_error_message(
        "İndeks yenileme işlemi",
        sqlite3.OperationalError("database is locked"),
    )

    assert "Veritabanı başka bir işlem tarafından kullanılıyor" in message
    assert "database is locked" not in message


def test_permission_error_is_user_friendly() -> None:
    """Dosya erişim hatası kullanıcıya izin sorunu olarak açıklanmalıdır."""

    message = user_error_message("Belge okuma", PermissionError("access denied"))

    assert "erişim izni bulunmuyor" in message
    assert "access denied" not in message

