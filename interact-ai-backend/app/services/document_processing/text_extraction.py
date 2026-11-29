"""Extract structured text units from uploaded documents."""

from __future__ import annotations

from pathlib import Path

import fitz
from docx import Document

from app.services.document_processing.constants import ALLOWED_EXTENSIONS


def extract_pdf(file_path: str) -> list[dict]:
    """Extract text page by page from a PDF."""
    pages: list[dict] = []

    with fitz.open(file_path) as pdf:
        for page_number, page in enumerate(pdf, start=1):
            text = page.get_text("text") or ""
            pages.append(
                {
                    "page_number": page_number,
                    "paragraph_number": None,
                    "content": text,
                }
            )

    return pages


def extract_docx(file_path: str) -> list[dict]:
    """Extract paragraphs and table cell text from a DOCX file."""
    document = Document(file_path)
    units: list[dict] = []
    index = 0

    for paragraph in document.paragraphs:
        text = (paragraph.text or "").strip()
        if not text:
            continue

        index += 1
        units.append(
            {
                "page_number": None,
                "paragraph_number": index,
                "content": text,
            }
        )

    for table in document.tables:
        for row in table.rows:
            cells = [
                (cell.text or "").strip()
                for cell in row.cells
                if (cell.text or "").strip()
            ]
            if not cells:
                continue

            index += 1
            units.append(
                {
                    "page_number": None,
                    "paragraph_number": index,
                    "content": " | ".join(cells),
                }
            )

    return units


def extract_txt(file_path: str) -> list[dict]:
    """Extract text from a TXT file, split on blank lines when possible."""
    path = Path(file_path)

    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        text = path.read_text(encoding="cp1252")

    blocks = [block.strip() for block in text.split("\n\n") if block.strip()]
    if not blocks:
        blocks = [text.strip()] if text.strip() else []

    return [
        {
            "page_number": None,
            "paragraph_number": index,
            "content": block,
        }
        for index, block in enumerate(blocks, start=1)
    ]


def extract_text(file_path: str) -> list[dict]:
    """Select the extraction method based on file extension."""
    extension = Path(file_path).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Unsupported file format: {extension}")

    if extension == ".pdf":
        units = extract_pdf(file_path)
    elif extension == ".docx":
        units = extract_docx(file_path)
    else:
        units = extract_txt(file_path)

    if not any((unit.get("content") or "").strip() for unit in units):
        raise ValueError(
            "No extractable text found. Scanned/image-only PDFs are not supported yet."
        )

    return units
