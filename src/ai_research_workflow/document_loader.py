from __future__ import annotations

from pathlib import Path


class DocumentLoadError(RuntimeError):
    pass


def load_document(path: str | Path) -> str:
    file_path = Path(path)

    if not file_path.exists():
        raise DocumentLoadError(f"Input file does not exist: {file_path}")

    suffix = file_path.suffix.lower()

    if suffix in {".txt", ".md", ".markdown"}:
        return file_path.read_text(encoding="utf-8")

    if suffix == ".pdf":
        return _load_pdf(file_path)

    raise DocumentLoadError(
        f"Unsupported file type: {suffix}. Supported: .txt, .md, .markdown, .pdf"
    )


def _load_pdf(path: Path) -> str:
    try:
        from pypdf import PdfReader
    except Exception as exc:
        raise DocumentLoadError(
            "PDF support requires pypdf. Install with: pip install pypdf"
        ) from exc

    reader = PdfReader(str(path))
    pages: list[str] = []
    for i, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        pages.append(f"\n\n--- Page {i} ---\n{text}")
    return "\n".join(pages).strip()
