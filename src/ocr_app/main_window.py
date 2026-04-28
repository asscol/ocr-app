"""Main application window for the OCR desktop app."""

import os
import sys
from pathlib import Path

from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QPixmap, QImage, QAction, QIcon, QFont, QDragEnterEvent, QDropEvent
from PyQt6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTextEdit,
    QFileDialog,
    QComboBox,
    QProgressBar,
    QStatusBar,
    QMessageBox,
    QSplitter,
    QGroupBox,
    QSpinBox,
    QTabWidget,
    QMenuBar,
    QToolBar,
    QApplication,
)
from PIL import Image

from ocr_app.ocr_engine import OCREngine
from ocr_app.worker import OCRWorker
from ocr_app.export import export_to_txt, export_to_docx


LANGUAGE_MAP = {
    "Русский + English": "rus+eng",
    "Русский": "rus",
    "English": "eng",
    "English + Русский": "eng+rus",
}

PSM_MODES = {
    "Автоматическая сегментация (по умолчанию)": 3,
    "Одна колонка текста": 4,
    "Один блок текста": 6,
    "Одна строка": 7,
    "Одно слово": 8,
    "Страница с OSD": 1,
    "Полная автоматическая сегментация с OSD": 0,
}


class DropZoneLabel(QLabel):
    """Label widget that acts as a drop zone for files."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setMinimumSize(400, 300)
        self.setStyleSheet("""
            QLabel {
                border: 2px dashed #aaa;
                border-radius: 12px;
                background-color: #f8f9fa;
                color: #666;
                font-size: 14px;
                padding: 20px;
            }
            QLabel:hover {
                border-color: #4a90d9;
                background-color: #eef3f9;
            }
        """)
        self._set_default_text()

    def _set_default_text(self):
        self.setText(
            "📂 Перетащите файл сюда\n\n"
            "Поддерживаемые форматы:\n"
            "Изображения: PNG, JPG, TIFF, BMP, GIF, WebP\n"
            "Документы: PDF, DjVu"
        )


class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self):
        super().__init__()
        self.ocr_engine = OCREngine()
        self.current_file: str | None = None
        self.current_result: dict | None = None
        self.worker: OCRWorker | None = None

        self._setup_ui()
        self._setup_menu()
        self._setup_toolbar()
        self._setup_statusbar()
        self.setAcceptDrops(True)

    def _setup_ui(self):
        self.setWindowTitle("OCR Распознавание — Аналог FineReader")
        self.setMinimumSize(1100, 750)
        self.resize(1200, 800)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(8, 8, 8, 8)

        settings_group = QGroupBox("Настройки распознавания")
        settings_layout = QHBoxLayout(settings_group)

        settings_layout.addWidget(QLabel("Язык:"))
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(LANGUAGE_MAP.keys())
        self.lang_combo.setMinimumWidth(180)
        settings_layout.addWidget(self.lang_combo)

        settings_layout.addSpacing(20)
        settings_layout.addWidget(QLabel("Режим сегментации:"))
        self.psm_combo = QComboBox()
        self.psm_combo.addItems(PSM_MODES.keys())
        self.psm_combo.setMinimumWidth(280)
        settings_layout.addWidget(self.psm_combo)

        settings_layout.addSpacing(20)
        settings_layout.addWidget(QLabel("DPI:"))
        self.dpi_spin = QSpinBox()
        self.dpi_spin.setRange(72, 600)
        self.dpi_spin.setValue(300)
        self.dpi_spin.setSuffix(" dpi")
        settings_layout.addWidget(self.dpi_spin)

        settings_layout.addStretch()
        main_layout.addWidget(settings_group)

        splitter = QSplitter(Qt.Orientation.Horizontal)

        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)

        self.preview_label = DropZoneLabel()
        self.preview_label.setScaledContents(False)
        left_layout.addWidget(self.preview_label)

        btn_layout = QHBoxLayout()
        self.btn_open = QPushButton("📂 Открыть файл")
        self.btn_open.setMinimumHeight(40)
        self.btn_open.setStyleSheet("""
            QPushButton {
                background-color: #4a90d9;
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 14px;
                font-weight: bold;
                padding: 8px 20px;
            }
            QPushButton:hover { background-color: #357abd; }
            QPushButton:pressed { background-color: #2a5f9e; }
        """)
        self.btn_open.clicked.connect(self._open_file)
        btn_layout.addWidget(self.btn_open)

        self.btn_recognize = QPushButton("🔍 Распознать")
        self.btn_recognize.setMinimumHeight(40)
        self.btn_recognize.setEnabled(False)
        self.btn_recognize.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 14px;
                font-weight: bold;
                padding: 8px 20px;
            }
            QPushButton:hover { background-color: #218838; }
            QPushButton:pressed { background-color: #1e7e34; }
            QPushButton:disabled { background-color: #ccc; color: #888; }
        """)
        self.btn_recognize.clicked.connect(self._start_ocr)
        btn_layout.addWidget(self.btn_recognize)
        left_layout.addLayout(btn_layout)

        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setMinimumHeight(24)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 1px solid #ccc;
                border-radius: 5px;
                text-align: center;
                font-size: 12px;
            }
            QProgressBar::chunk {
                background-color: #4a90d9;
                border-radius: 4px;
            }
        """)
        left_layout.addWidget(self.progress_bar)

        splitter.addWidget(left_panel)

        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)

        self.result_tabs = QTabWidget()

        self.text_edit = QTextEdit()
        self.text_edit.setFont(QFont("Consolas", 11))
        self.text_edit.setPlaceholderText("Результат распознавания появится здесь...")
        self.result_tabs.addTab(self.text_edit, "Полный текст")

        self.pages_tab = QTabWidget()
        self.result_tabs.addTab(self.pages_tab, "По страницам")

        right_layout.addWidget(self.result_tabs)

        export_layout = QHBoxLayout()
        self.btn_export_txt = QPushButton("💾 Сохранить TXT")
        self.btn_export_txt.setEnabled(False)
        self.btn_export_txt.setMinimumHeight(36)
        self.btn_export_txt.clicked.connect(self._export_txt)
        self.btn_export_txt.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 13px;
                padding: 6px 16px;
            }
            QPushButton:hover { background-color: #5a6268; }
            QPushButton:disabled { background-color: #ddd; color: #999; }
        """)
        export_layout.addWidget(self.btn_export_txt)

        self.btn_export_docx = QPushButton("📄 Сохранить DOCX")
        self.btn_export_docx.setEnabled(False)
        self.btn_export_docx.setMinimumHeight(36)
        self.btn_export_docx.clicked.connect(self._export_docx)
        self.btn_export_docx.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 13px;
                padding: 6px 16px;
            }
            QPushButton:hover { background-color: #5a6268; }
            QPushButton:disabled { background-color: #ddd; color: #999; }
        """)
        export_layout.addWidget(self.btn_export_docx)

        self.btn_copy = QPushButton("📋 Копировать")
        self.btn_copy.setEnabled(False)
        self.btn_copy.setMinimumHeight(36)
        self.btn_copy.clicked.connect(self._copy_text)
        self.btn_copy.setStyleSheet("""
            QPushButton {
                background-color: #17a2b8;
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 13px;
                padding: 6px 16px;
            }
            QPushButton:hover { background-color: #138496; }
            QPushButton:disabled { background-color: #ddd; color: #999; }
        """)
        export_layout.addWidget(self.btn_copy)

        export_layout.addStretch()
        right_layout.addLayout(export_layout)

        splitter.addWidget(right_panel)
        splitter.setSizes([500, 600])

        main_layout.addWidget(splitter)

    def _setup_menu(self):
        menubar = self.menuBar()

        file_menu = menubar.addMenu("Файл")

        open_action = QAction("Открыть...", self)
        open_action.setShortcut("Ctrl+O")
        open_action.triggered.connect(self._open_file)
        file_menu.addAction(open_action)

        file_menu.addSeparator()

        export_txt_action = QAction("Экспорт в TXT...", self)
        export_txt_action.setShortcut("Ctrl+S")
        export_txt_action.triggered.connect(self._export_txt)
        file_menu.addAction(export_txt_action)

        export_docx_action = QAction("Экспорт в DOCX...", self)
        export_docx_action.setShortcut("Ctrl+Shift+S")
        export_docx_action.triggered.connect(self._export_docx)
        file_menu.addAction(export_docx_action)

        file_menu.addSeparator()

        exit_action = QAction("Выход", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        ocr_menu = menubar.addMenu("Распознавание")

        recognize_action = QAction("Распознать", self)
        recognize_action.setShortcut("Ctrl+R")
        recognize_action.triggered.connect(self._start_ocr)
        ocr_menu.addAction(recognize_action)

        help_menu = menubar.addMenu("Справка")
        about_action = QAction("О программе", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

    def _setup_toolbar(self):
        toolbar = QToolBar("Главная")
        toolbar.setMovable(False)
        toolbar.setIconSize(QSize(24, 24))
        self.addToolBar(toolbar)

        open_btn = QPushButton("📂 Открыть")
        open_btn.clicked.connect(self._open_file)
        toolbar.addWidget(open_btn)

        recognize_btn = QPushButton("🔍 Распознать")
        recognize_btn.clicked.connect(self._start_ocr)
        toolbar.addWidget(recognize_btn)

        toolbar.addSeparator()

        copy_btn = QPushButton("📋 Копировать")
        copy_btn.clicked.connect(self._copy_text)
        toolbar.addWidget(copy_btn)

    def _setup_statusbar(self):
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Готово. Откройте файл для распознавания.")

    def _get_file_filter(self) -> str:
        return (
            "Все поддерживаемые (*.png *.jpg *.jpeg *.tiff *.tif *.bmp *.gif *.webp *.pdf *.djvu *.djv);;"
            "Изображения (*.png *.jpg *.jpeg *.tiff *.tif *.bmp *.gif *.webp);;"
            "PDF документы (*.pdf);;"
            "DjVu документы (*.djvu *.djv);;"
            "Все файлы (*.*)"
        )

    def _open_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Открыть файл", "", self._get_file_filter()
        )
        if file_path:
            self._load_file(file_path)

    def _load_file(self, file_path: str):
        self.current_file = file_path
        self.current_result = None
        filename = Path(file_path).name
        self.setWindowTitle(f"OCR Распознавание — {filename}")
        self.status_bar.showMessage(f"Загружен: {filename}")
        self.btn_recognize.setEnabled(True)

        preview = self.ocr_engine.get_image_preview(file_path)
        if preview:
            self._show_preview(preview)
        else:
            self.preview_label.setText(f"📄 Файл загружен:\n{filename}\n\nНажмите 'Распознать' для OCR")

    def _show_preview(self, pil_image: Image.Image):
        if pil_image.mode != "RGB":
            pil_image = pil_image.convert("RGB")

        data = pil_image.tobytes("raw", "RGB")
        qimage = QImage(
            data,
            pil_image.width,
            pil_image.height,
            pil_image.width * 3,
            QImage.Format.Format_RGB888,
        )
        pixmap = QPixmap.fromImage(qimage)

        label_size = self.preview_label.size()
        scaled = pixmap.scaled(
            label_size,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self.preview_label.setPixmap(scaled)

    def _start_ocr(self):
        if not self.current_file:
            QMessageBox.warning(self, "Ошибка", "Сначала откройте файл!")
            return

        if self.worker and self.worker.isRunning():
            QMessageBox.warning(self, "Подождите", "Распознавание уже идёт...")
            return

        lang_key = self.lang_combo.currentText()
        languages = LANGUAGE_MAP.get(lang_key, "rus+eng")

        psm_key = self.psm_combo.currentText()
        psm = PSM_MODES.get(psm_key, 3)

        dpi = self.dpi_spin.value()

        self.btn_recognize.setEnabled(False)
        self.btn_open.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)
        self.status_bar.showMessage("Распознавание текста...")

        self.worker = OCRWorker(
            engine=self.ocr_engine,
            file_path=self.current_file,
            languages=languages,
            psm=psm,
            dpi=dpi,
        )
        self.worker.progress.connect(self._on_progress)
        self.worker.finished.connect(self._on_finished)
        self.worker.error.connect(self._on_error)
        self.worker.start()

    def _on_progress(self, current: int, total: int):
        self.progress_bar.setRange(0, total)
        self.progress_bar.setValue(current)
        self.status_bar.showMessage(f"Распознавание: страница {current} из {total}...")

    def _on_finished(self, result: dict):
        self.current_result = result
        self.progress_bar.setVisible(False)
        self.btn_recognize.setEnabled(True)
        self.btn_open.setEnabled(True)
        self.btn_export_txt.setEnabled(True)
        self.btn_export_docx.setEnabled(True)
        self.btn_copy.setEnabled(True)

        self.text_edit.setPlainText(result["full_text"])

        self.pages_tab.clear()
        for i, page_text in enumerate(result["pages"], 1):
            page_edit = QTextEdit()
            page_edit.setFont(QFont("Consolas", 11))
            page_edit.setPlainText(page_text)
            self.pages_tab.addTab(page_edit, f"Стр. {i}")

        page_count = result["page_count"]
        char_count = len(result["full_text"])
        self.status_bar.showMessage(
            f"Распознавание завершено: {page_count} стр., {char_count} символов"
        )

    def _on_error(self, error_msg: str):
        self.progress_bar.setVisible(False)
        self.btn_recognize.setEnabled(True)
        self.btn_open.setEnabled(True)
        self.status_bar.showMessage("Ошибка распознавания")
        QMessageBox.critical(self, "Ошибка OCR", f"Произошла ошибка:\n{error_msg}")

    def _export_txt(self):
        if not self.current_result:
            QMessageBox.warning(self, "Нет данных", "Сначала выполните распознавание!")
            return

        default_name = ""
        if self.current_file:
            default_name = Path(self.current_file).stem + ".txt"

        file_path, _ = QFileDialog.getSaveFileName(
            self, "Сохранить как TXT", default_name, "Текстовые файлы (*.txt)"
        )
        if file_path:
            try:
                export_to_txt(self.current_result["full_text"], file_path)
                self.status_bar.showMessage(f"Сохранено: {file_path}")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить:\n{e}")

    def _export_docx(self):
        if not self.current_result:
            QMessageBox.warning(self, "Нет данных", "Сначала выполните распознавание!")
            return

        default_name = ""
        if self.current_file:
            default_name = Path(self.current_file).stem + ".docx"

        file_path, _ = QFileDialog.getSaveFileName(
            self, "Сохранить как DOCX", default_name, "Word документы (*.docx)"
        )
        if file_path:
            try:
                source_name = Path(self.current_file).name if self.current_file else ""
                export_to_docx(
                    text=self.current_result["full_text"],
                    output_path=file_path,
                    pages=self.current_result.get("pages"),
                    source_filename=source_name,
                )
                self.status_bar.showMessage(f"Сохранено: {file_path}")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить:\n{e}")

    def _copy_text(self):
        if not self.current_result:
            QMessageBox.warning(self, "Нет данных", "Сначала выполните распознавание!")
            return

        clipboard = QApplication.clipboard()
        if clipboard:
            clipboard.setText(self.current_result["full_text"])
            self.status_bar.showMessage("Текст скопирован в буфер обмена")

    def _show_about(self):
        QMessageBox.about(
            self,
            "О программе",
            "<h2>OCR Распознавание</h2>"
            "<p>Версия 1.0.0</p>"
            "<p>Приложение для распознавания текста из изображений, "
            "PDF и DjVu файлов на русском и английском языках.</p>"
            "<p>Использует движок Tesseract OCR.</p>"
            "<p><b>Поддерживаемые форматы:</b></p>"
            "<ul>"
            "<li>Изображения: PNG, JPG, TIFF, BMP, GIF, WebP</li>"
            "<li>Документы: PDF, DjVu</li>"
            "</ul>"
            "<p><b>Горячие клавиши:</b></p>"
            "<ul>"
            "<li>Ctrl+O — Открыть файл</li>"
            "<li>Ctrl+R — Распознать</li>"
            "<li>Ctrl+S — Экспорт в TXT</li>"
            "<li>Ctrl+Shift+S — Экспорт в DOCX</li>"
            "<li>Ctrl+Q — Выход</li>"
            "</ul>",
        )

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent):
        urls = event.mimeData().urls()
        if urls:
            file_path = urls[0].toLocalFile()
            ext = Path(file_path).suffix.lower()
            if ext in self.ocr_engine.supported_extensions:
                self._load_file(file_path)
            else:
                QMessageBox.warning(
                    self,
                    "Неподдерживаемый формат",
                    f"Формат {ext} не поддерживается.\n"
                    f"Поддерживаемые: {', '.join(sorted(self.ocr_engine.supported_extensions))}",
                )
