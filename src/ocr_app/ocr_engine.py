"""OCR Engine - handles text recognition for images, PDFs, and DjVu files."""

import os
import subprocess
import tempfile
from pathlib import Path
from typing import Optional

import pytesseract
from PIL import Image
from pdf2image import convert_from_path


class OCREngine:
    """Core OCR engine wrapping Tesseract for multi-format document recognition."""

    SUPPORTED_IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".tiff", ".tif", ".bmp", ".gif", ".webp"}
    SUPPORTED_PDF_EXTS = {".pdf"}
    SUPPORTED_DJVU_EXTS = {".djvu", ".djv"}

    def __init__(self, tesseract_cmd: Optional[str] = None):
        if tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

    @property
    def supported_extensions(self) -> set[str]:
        return self.SUPPORTED_IMAGE_EXTS | self.SUPPORTED_PDF_EXTS | self.SUPPORTED_DJVU_EXTS

    def get_available_languages(self) -> list[str]:
        """Return list of installed Tesseract language packs."""
        try:
            langs = pytesseract.get_languages(config="")
            return [lang for lang in langs if lang != "osd"]
        except Exception:
            return ["eng", "rus"]

    def process_file(
        self,
        file_path: str,
        languages: str = "rus+eng",
        psm: int = 3,
        dpi: int = 300,
        progress_callback=None,
    ) -> dict:
        """Process a file and return OCR results.

        Args:
            file_path: Path to the file to process.
            languages: Tesseract language string (e.g., "rus+eng").
            psm: Page segmentation mode.
            dpi: DPI for PDF/DjVu rasterization.
            progress_callback: Optional callable(current_page, total_pages).

        Returns:
            Dict with keys: pages (list of page texts), full_text, page_count.
        """
        ext = Path(file_path).suffix.lower()

        if ext in self.SUPPORTED_IMAGE_EXTS:
            return self._process_image(file_path, languages, psm)
        elif ext in self.SUPPORTED_PDF_EXTS:
            return self._process_pdf(file_path, languages, psm, dpi, progress_callback)
        elif ext in self.SUPPORTED_DJVU_EXTS:
            return self._process_djvu(file_path, languages, psm, dpi, progress_callback)
        else:
            raise ValueError(f"Unsupported file format: {ext}")

    def _process_image(self, file_path: str, languages: str, psm: int) -> dict:
        """OCR a single image file."""
        image = Image.open(file_path)
        if image.mode != "RGB":
            image = image.convert("RGB")

        config = f"--psm {psm}"
        text = pytesseract.image_to_string(image, lang=languages, config=config)

        return {
            "pages": [text.strip()],
            "full_text": text.strip(),
            "page_count": 1,
        }

    def _process_pdf(
        self, file_path: str, languages: str, psm: int, dpi: int, progress_callback=None
    ) -> dict:
        """OCR a PDF file by converting each page to an image."""
        images = convert_from_path(file_path, dpi=dpi)
        pages = []
        config = f"--psm {psm}"

        for i, image in enumerate(images):
            if progress_callback:
                progress_callback(i + 1, len(images))
            text = pytesseract.image_to_string(image, lang=languages, config=config)
            pages.append(text.strip())

        full_text = "\n\n--- Страница ---\n\n".join(pages)
        return {
            "pages": pages,
            "full_text": full_text,
            "page_count": len(pages),
        }

    def _process_djvu(
        self, file_path: str, languages: str, psm: int, dpi: int, progress_callback=None
    ) -> dict:
        """OCR a DjVu file by extracting pages as images via ddjvu."""
        page_count = self._get_djvu_page_count(file_path)
        pages = []
        config = f"--psm {psm}"

        with tempfile.TemporaryDirectory() as tmp_dir:
            for page_num in range(1, page_count + 1):
                if progress_callback:
                    progress_callback(page_num, page_count)

                tiff_path = os.path.join(tmp_dir, f"page_{page_num}.tiff")
                cmd = [
                    "ddjvu",
                    "-format=tiff",
                    f"-page={page_num}",
                    f"-size={dpi}x{dpi}" if False else "",
                    f"-quality={dpi}",
                    file_path,
                    tiff_path,
                ]
                cmd = [c for c in cmd if c]

                try:
                    subprocess.run(
                        ["ddjvu", "-format=tiff", f"-page={page_num}",
                         f"-mode=black", file_path, tiff_path],
                        check=True,
                        capture_output=True,
                        timeout=60,
                    )
                except subprocess.CalledProcessError:
                    subprocess.run(
                        ["ddjvu", "-format=tiff", f"-page={page_num}",
                         file_path, tiff_path],
                        check=True,
                        capture_output=True,
                        timeout=60,
                    )

                if os.path.exists(tiff_path):
                    image = Image.open(tiff_path)
                    if image.mode != "RGB":
                        image = image.convert("RGB")
                    text = pytesseract.image_to_string(image, lang=languages, config=config)
                    pages.append(text.strip())
                else:
                    pages.append(f"[Ошибка: не удалось извлечь страницу {page_num}]")

        full_text = "\n\n--- Страница ---\n\n".join(pages)
        return {
            "pages": pages,
            "full_text": full_text,
            "page_count": page_count,
        }

    def _get_djvu_page_count(self, file_path: str) -> int:
        """Get the number of pages in a DjVu file."""
        try:
            result = subprocess.run(
                ["djvused", file_path, "-e", "n"],
                capture_output=True,
                text=True,
                check=True,
                timeout=30,
            )
            return int(result.stdout.strip())
        except (subprocess.CalledProcessError, ValueError):
            return 1

    def get_image_preview(self, file_path: str, max_size: tuple[int, int] = (800, 600)) -> Optional[Image.Image]:
        """Generate a preview image for the file."""
        ext = Path(file_path).suffix.lower()

        try:
            if ext in self.SUPPORTED_IMAGE_EXTS:
                img = Image.open(file_path)
            elif ext in self.SUPPORTED_PDF_EXTS:
                images = convert_from_path(file_path, first_page=1, last_page=1, dpi=150)
                img = images[0] if images else None
            elif ext in self.SUPPORTED_DJVU_EXTS:
                with tempfile.NamedTemporaryFile(suffix=".tiff", delete=False) as tmp:
                    tmp_path = tmp.name
                try:
                    subprocess.run(
                        ["ddjvu", "-format=tiff", "-page=1", file_path, tmp_path],
                        check=True, capture_output=True, timeout=30,
                    )
                    img = Image.open(tmp_path)
                finally:
                    if os.path.exists(tmp_path):
                        os.unlink(tmp_path)
            else:
                return None

            if img:
                img.thumbnail(max_size, Image.Resampling.LANCZOS)
                if img.mode != "RGB":
                    img = img.convert("RGB")
                return img
        except Exception:
            return None
        return None
