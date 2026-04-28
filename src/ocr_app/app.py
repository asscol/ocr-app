"""Application entry point."""

import sys

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt

from ocr_app.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("OCR Распознавание")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("OCR App")

    app.setStyle("Fusion")

    app.setStyleSheet("""
        QMainWindow {
            background-color: #f5f5f5;
        }
        QGroupBox {
            font-weight: bold;
            border: 1px solid #ddd;
            border-radius: 8px;
            margin-top: 12px;
            padding-top: 16px;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 12px;
            padding: 0 6px;
        }
        QComboBox {
            padding: 4px 8px;
            border: 1px solid #ccc;
            border-radius: 4px;
            background: white;
        }
        QSpinBox {
            padding: 4px 8px;
            border: 1px solid #ccc;
            border-radius: 4px;
            background: white;
        }
        QTextEdit {
            border: 1px solid #ddd;
            border-radius: 6px;
            background: white;
            padding: 8px;
        }
        QTabWidget::pane {
            border: 1px solid #ddd;
            border-radius: 6px;
            background: white;
        }
        QTabBar::tab {
            padding: 6px 16px;
            margin-right: 2px;
            border: 1px solid #ddd;
            border-bottom: none;
            border-top-left-radius: 6px;
            border-top-right-radius: 6px;
            background: #f0f0f0;
        }
        QTabBar::tab:selected {
            background: white;
            font-weight: bold;
        }
        QStatusBar {
            background: #e9ecef;
            border-top: 1px solid #ddd;
            font-size: 12px;
        }
        QToolBar {
            background: #f8f9fa;
            border-bottom: 1px solid #ddd;
            spacing: 6px;
            padding: 4px;
        }
    """)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
