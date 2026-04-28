"""Background worker thread for OCR processing."""

from PyQt6.QtCore import QThread, pyqtSignal

from ocr_app.ocr_engine import OCREngine


class OCRWorker(QThread):
    """Worker thread that runs OCR in the background."""

    progress = pyqtSignal(int, int)  # current_page, total_pages
    finished = pyqtSignal(dict)  # result dict
    error = pyqtSignal(str)  # error message

    def __init__(
        self,
        engine: OCREngine,
        file_path: str,
        languages: str = "rus+eng",
        psm: int = 3,
        dpi: int = 300,
    ):
        super().__init__()
        self.engine = engine
        self.file_path = file_path
        self.languages = languages
        self.psm = psm
        self.dpi = dpi

    def run(self):
        try:
            result = self.engine.process_file(
                file_path=self.file_path,
                languages=self.languages,
                psm=self.psm,
                dpi=self.dpi,
                progress_callback=self._on_progress,
            )
            self.finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))

    def _on_progress(self, current: int, total: int):
        self.progress.emit(current, total)
