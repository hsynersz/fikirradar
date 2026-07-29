"""Teknik istisnaları kullanıcı dostu Türkçe mesajlara dönüştürür."""

import sqlite3


def user_error_message(operation: str, error: Exception) -> str:
    """Yaygın dosya ve veritabanı hatalarını teknik ayrıntı sızdırmadan açıklar."""

    normalized = str(error).casefold()
    if isinstance(error, sqlite3.OperationalError) and "locked" in normalized:
        return (
            f"{operation} tamamlanamadı: Veritabanı başka bir işlem tarafından "
            "kullanılıyor. Diğer FikirRadar süreçlerini kapatıp yeniden deneyin."
        )
    if isinstance(error, PermissionError):
        return (
            f"{operation} tamamlanamadı: İlgili dosya veya klasör için erişim izni "
            "bulunmuyor."
        )
    if isinstance(error, UnicodeError):
        return (
            f"{operation} tamamlanamadı: Bir belgenin metin kodlaması okunamadı."
        )
    return (
        f"{operation} tamamlanamadı. Belgeleri ve proje dosyalarını kontrol edip "
        "yeniden deneyin."
    )

