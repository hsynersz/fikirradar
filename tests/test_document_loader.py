"""Gerçek demo koleksiyonunda belge türü desteği için bütünleşme testi."""

from pathlib import Path

from pypdf import PdfWriter

from src.config import DOCUMENTS_DIR
from src import document_loader
from src.document_loader import load_documents


def test_demo_collection_loads_markdown_and_pdf_pages() -> None:
    """Koleksiyon hem Markdown dosyalarını hem sayfalı PDF metnini okumalıdır."""

    sections, warnings = load_documents(DOCUMENTS_DIR)

    assert not warnings
    assert any(section.file_type == ".md" for section in sections)
    pdf_sections = [section for section in sections if section.file_type == ".pdf"]
    assert pdf_sections
    assert pdf_sections[0].page_number == 1
    assert "Microsoft" in pdf_sections[0].text


def test_txt_document_is_loaded_without_fake_page_number(tmp_path: Path) -> None:
    """UTF-8 TXT belgesinin adı, türü ve sayfasız metaverisi korunmalıdır."""

    (tmp_path / "ornek.txt").write_text(
        "Türkçe müşteri problemi ve çözüm notu.", encoding="utf-8"
    )

    sections, warnings = load_documents(tmp_path)

    assert warnings == []
    assert len(sections) == 1
    assert sections[0].source_name == "ornek.txt"
    assert sections[0].file_type == ".txt"
    assert sections[0].page_number is None
    assert "müşteri" in sections[0].text


def test_markdown_document_is_loaded(tmp_path: Path) -> None:
    """Markdown başlık ve Türkçe karakterleri bozulmadan okunmalıdır."""

    (tmp_path / "rehber.md").write_text(
        "# Değer Önerisi\n\nMüşterinin elde edeceği sonucu açıklar.",
        encoding="utf-8",
    )

    sections, warnings = load_documents(tmp_path)

    assert warnings == []
    assert len(sections) == 1
    assert sections[0].source_name == "rehber.md"
    assert sections[0].page_number is None
    assert "Değer Önerisi" in sections[0].text


def test_broken_pdf_is_skipped_with_turkish_warning(tmp_path: Path) -> None:
    """Bozuk PDF bütün yükleme işlemini çökertmeden uyarıyla atlanmalıdır."""

    (tmp_path / "bozuk.pdf").write_bytes(b"bu bir pdf degildir")

    sections, warnings = load_documents(tmp_path)

    assert sections == []
    assert any("bozuk.pdf PDF dosyası atlandı" in warning for warning in warnings)


def test_textless_pdf_is_skipped_with_warning(tmp_path: Path) -> None:
    """Metin katmanı olmayan PDF için sahte içerik veya sayfa üretilmemelidir."""

    writer = PdfWriter()
    writer.add_blank_page(width=300, height=300)
    with (tmp_path / "bos.pdf").open("wb") as stream:
        writer.write(stream)

    sections, warnings = load_documents(tmp_path)

    assert sections == []
    assert any("okunabilir metin çıkarılamadı" in warning for warning in warnings)


def test_empty_text_file_is_not_indexable(tmp_path: Path) -> None:
    """Boş metin belgesi veri hattına bölüm olarak girmemelidir."""

    (tmp_path / "bos.txt").write_text(" \n\t", encoding="utf-8")

    sections, warnings = load_documents(tmp_path)

    assert sections == []
    assert any("bos.txt boş olduğu için atlandı" in warning for warning in warnings)


def test_missing_documents_directory_is_created(tmp_path: Path) -> None:
    """İlk klonda eksik documents klasörü güvenli biçimde oluşturulmalıdır."""

    missing_directory = tmp_path / "documents"

    sections, warnings = load_documents(missing_directory)

    assert missing_directory.is_dir()
    assert sections == []
    assert any("indekslenebilir belge bulunamadı" in warning for warning in warnings)


def test_oversized_document_is_skipped_with_turkish_warning(
    tmp_path: Path,
    monkeypatch,
) -> None:
    """Dosya boyutu sınırı aşıldığında içerik okunmadan güvenli uyarı verilmelidir."""

    monkeypatch.setattr(document_loader, "MAX_DOCUMENT_BYTES", 16)
    (tmp_path / "buyuk.txt").write_text("x" * 17, encoding="utf-8")

    sections, warnings = load_documents(tmp_path)

    assert sections == []
    assert any(
        "buyuk.txt dosyası" in warning and "sınırını aştığı" in warning
        for warning in warnings
    )


def test_pdf_page_count_is_bounded_with_warning(
    tmp_path: Path,
    monkeypatch,
) -> None:
    """Çok sayfalı PDF yalnızca yapılandırılan sayfa sınırına kadar işlenmelidir."""

    monkeypatch.setattr(document_loader, "MAX_PDF_PAGES", 1)
    writer = PdfWriter()
    writer.add_blank_page(width=300, height=300)
    writer.add_blank_page(width=300, height=300)
    pdf_path = tmp_path / "uzun.pdf"
    with pdf_path.open("wb") as stream:
        writer.write(stream)

    sections, warnings = load_documents(tmp_path)

    assert sections == []
    assert any(
        "yalnızca ilk 1 sayfa işlendi" in warning for warning in warnings
    )
