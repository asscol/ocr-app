"""Export module - save OCR results to various formats."""

from pathlib import Path

from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH


def export_to_txt(text: str, output_path: str) -> None:
    """Export recognized text to a plain text file."""
    Path(output_path).write_text(text, encoding="utf-8")


def export_to_docx(
    text: str,
    output_path: str,
    pages: list[str] | None = None,
    source_filename: str = "",
) -> None:
    """Export recognized text to a DOCX file.

    Args:
        text: Full recognized text.
        output_path: Path to save the DOCX file.
        pages: Optional list of per-page texts for page-separated output.
        source_filename: Original file name for the document header.
    """
    doc = Document()

    style = doc.styles["Normal"]
    font = style.font
    font.name = "Times New Roman"
    font.size = Pt(12)

    if source_filename:
        heading = doc.add_heading(f"OCR: {source_filename}", level=1)
        heading.alignment = WD_ALIGN_PARAGRAPH.CENTER

    if pages and len(pages) > 1:
        for i, page_text in enumerate(pages, 1):
            doc.add_heading(f"Страница {i}", level=2)
            for paragraph_text in page_text.split("\n"):
                if paragraph_text.strip():
                    doc.add_paragraph(paragraph_text)
            if i < len(pages):
                doc.add_page_break()
    else:
        for paragraph_text in text.split("\n"):
            if paragraph_text.strip():
                doc.add_paragraph(paragraph_text)

    doc.save(output_path)
