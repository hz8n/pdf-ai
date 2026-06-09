import os
from dataclasses import dataclass

import fitz


MAX_FILE_SIZE_MB = 25


class PDFReadError(Exception):
    """Raised when a PDF cannot be opened or does not contain usable text."""


@dataclass
class PDFInfo:
    file_name: str
    page_count: int
    character_count: int
    text: str


def read_pdf(path):
    """Read a PDF and return basic metadata plus extracted text."""
    if not path:
        raise PDFReadError("No PDF selected. Please upload a PDF first.")

    if not path.lower().endswith(".pdf"):
        raise PDFReadError("Unsupported file. Please select a PDF file.")

    if not os.path.exists(path):
        raise PDFReadError("The selected file does not exist.")

    size_mb = os.path.getsize(path) / (1024 * 1024)
    if size_mb > MAX_FILE_SIZE_MB:
        raise PDFReadError(
            f"The selected file is too large ({size_mb:.1f} MB). "
            f"Please choose a PDF under {MAX_FILE_SIZE_MB} MB."
        )

    try:
        document = fitz.open(path)
    except Exception as exc:
        raise PDFReadError(f"Could not open this PDF: {exc}") from exc

    try:
        if document.page_count == 0:
            raise PDFReadError("This PDF has no pages.")

        page_text = []
        for page in document:
            text = page.get_text("text").strip()
            if text:
                page_text.append(text)

        extracted_text = "\n\n".join(page_text).strip()
        if not extracted_text:
            raise PDFReadError("The selected PDF does not contain extractable text.")

        return PDFInfo(
            file_name=os.path.basename(path),
            page_count=document.page_count,
            character_count=len(extracted_text),
            text=extracted_text,
        )
    finally:
        document.close()
