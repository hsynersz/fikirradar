"""TXT, Markdown ve PDF belgelerinden güvenli metin çıkarma işlevleri."""

from pathlib import Path

from pypdf import PdfReader

from .config import MAX_DOCUMENT_BYTES, MAX_PDF_PAGES, SUPPORTED_EXTENSIONS
from .models import DocumentSection


def _file_within_size_limit(path: Path) -> tuple[bool, str | None]:
    """Dosyanın yerel indeks için belirlenen kaynak sınırında olup olmadığını denetler."""

    try:
        size = path.stat().st_size
    except OSError as exc:
        return False, f"{path.name} dosya boyutu okunamadığı için atlandı: {exc}"
    if size <= MAX_DOCUMENT_BYTES:
        return True, None
    limit_mb = MAX_DOCUMENT_BYTES / (1024 * 1024)
    return (
        False,
        f"{path.name} dosyası {limit_mb:g} MB sınırını aştığı için atlandı.",
    )


def _read_text_file(path: Path) -> str:
    """Yaygın Türkçe metin kodlamalarını sırayla deneyerek dosyayı okur."""

    last_error: UnicodeDecodeError | None = None
    for encoding in ("utf-8", "utf-8-sig", "cp1254"):
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError as exc:
            last_error = exc
    if last_error is not None:
        raise last_error
    return ""


def _load_pdf(path: Path) -> tuple[list[DocumentSection], list[str]]:
    """PDF sayfalarındaki metni sayfa numarasıyla birlikte çıkarır."""

    sections: list[DocumentSection] = []
    warnings: list[str] = []
    try:
        reader = PdfReader(path)
        page_count = len(reader.pages)
        if page_count > MAX_PDF_PAGES:
            warnings.append(
                f"{path.name} dosyası {page_count} sayfa içeriyor; kaynak tüketimini "
                f"sınırlamak için yalnızca ilk {MAX_PDF_PAGES} sayfa işlendi."
            )
        for page_number, page in enumerate(
            reader.pages[:MAX_PDF_PAGES],
            start=1,
        ):
            try:
                text = page.extract_text() or ""
            except Exception as exc:  # pypdf belgeye özgü birçok hata üretebilir.
                warnings.append(
                    f"{path.name} dosyasının {page_number}. sayfası okunamadı: {exc}"
                )
                continue
            if text.strip():
                sections.append(
                    DocumentSection(
                        source_name=path.name,
                        file_type=path.suffix.lower(),
                        page_number=page_number,
                        text=text,
                    )
                )
        if not sections:
            warnings.append(f"{path.name} dosyasından okunabilir metin çıkarılamadı.")
    except Exception as exc:
        warnings.append(f"{path.name} PDF dosyası atlandı: {exc}")
    return sections, warnings


def load_documents(directory: Path) -> tuple[list[DocumentSection], list[str]]:
    """Desteklenen belgeleri tarar; okunamayan dosyaları uyarıyla atlar."""

    sections: list[DocumentSection] = []
    warnings: list[str] = []
    directory.mkdir(parents=True, exist_ok=True)

    for path in sorted(directory.iterdir(), key=lambda item: item.name.casefold()):
        if not path.is_file() or path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue
        within_limit, size_warning = _file_within_size_limit(path)
        if not within_limit:
            if size_warning:
                warnings.append(size_warning)
            continue
        if path.suffix.lower() == ".pdf":
            pdf_sections, pdf_warnings = _load_pdf(path)
            sections.extend(pdf_sections)
            warnings.extend(pdf_warnings)
            continue
        try:
            text = _read_text_file(path)
            if text.strip():
                sections.append(
                    DocumentSection(
                        source_name=path.name,
                        file_type=path.suffix.lower(),
                        page_number=None,
                        text=text,
                    )
                )
            else:
                warnings.append(f"{path.name} boş olduğu için atlandı.")
        except (OSError, UnicodeError) as exc:
            warnings.append(f"{path.name} metin dosyası okunamadı: {exc}")

    if not sections:
        warnings.append("documents klasöründe indekslenebilir belge bulunamadı.")
    return sections, warnings
