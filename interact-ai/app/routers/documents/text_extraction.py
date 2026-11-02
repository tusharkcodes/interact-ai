
from pathlib import Path
import fitz
from docx import Document


def extract_pdf(file_path: str) -> list[dict]:
    """Extract text page by page from a PDF."""

    pages = []

    with fitz.open(file_path) as pdf:
        for page_number, page in enumerate(pdf, start=1):
            text = page.get_text("text")

            pages.append({
                "page_number": page_number,
                "content": text
            })

    return pages


def extract_docx(file_path: str) -> list[dict]:
    """Extract paragraphs from a DOCX document."""

    document = Document(file_path)

    paragraphs = []

    for index, paragraph in enumerate(document.paragraphs, start=1):
        text = paragraph.text.strip()

        if text:
            paragraphs.append({
                "paragraph_number": index,
                "content": text
            })

    return paragraphs


def extract_txt(file_path: str) -> list[dict]:
    """Extract text from a TXT file."""

    path = Path(file_path)

    # Try UTF-8 first, then fall back to a common alternative.
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        text = path.read_text(encoding="cp1252")

    return [{
        "paragraph_number": 1,
        "content": text
    }]


def extract_text(file_path: str) -> list[dict]:
    """Select the extraction method based on file extension."""

    extension = Path(file_path).suffix.lower()

    if extension == ".pdf":
        return extract_pdf(file_path)

    elif extension == ".docx":
        return extract_docx(file_path)

    elif extension == ".txt":
        return extract_txt(file_path)

    else:
        raise ValueError(
            f"Unsupported file format: {extension}"
        )
