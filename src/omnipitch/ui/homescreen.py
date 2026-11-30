# ui/homescreen.py
from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QMessageBox,
    QFrame,
)

BASE_DIR = Path(__file__).resolve().parent.parent


class HomeScreen(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("OmniPitch - Sports Data Analysis")
        self.resize(800, 500)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)

        # --- Documents Portal (top left sidebar) ---
        doc_frame = QFrame()
        doc_frame.setFrameStyle(QFrame.StyledPanel | QFrame.Raised)
        doc_frame.setStyleSheet(
            "QFrame { background: #fafafa; border: 1px solid #ddd; "
            "border-radius: 6px; margin: 8px; }"
        )
        doc_layout = QVBoxLayout(doc_frame)

        doc_title = QLabel("Documents")
        doc_title.setAlignment(Qt.AlignCenter)
        doc_title.setStyleSheet(
            "font-size: 18px; font-weight: bold; color: #2c3e50; "
            "margin-bottom: 12px; padding-bottom: 6px; "
            "border-bottom: 1px solid #eee;"
        )
        doc_layout.addWidget(doc_title)

        self.doc_label = QLabel("No CSV loaded")
        self.doc_label.setAlignment(Qt.AlignCenter)
        self.doc_label.setStyleSheet(
            "font-size: 13px; color: #555; margin: 12px; padding: 8px; "
            "background: #fff; border: 1px solid #eee; border-radius: 4px;"
        )
        self.doc_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        doc_layout.addWidget(self.doc_label)

        sep = QFrame()
        sep.setFrameStyle(QFrame.HLine | QFrame.Sunken)
        sep.setStyleSheet("margin: 6px 4px;")
        doc_layout.addWidget(sep)

        recent_title = QLabel("Recent")
        recent_title.setStyleSheet(
            "font-size: 12px; color: #777; margin: 4px 8px;"
        )
        doc_layout.addWidget(recent_title)

        self.recent_files = QLabel("-")
        self.recent_files.setStyleSheet(
            "font-size: 11px; color: #888; margin: 2px 8px; line-height: 1.5;"
        )
        doc_layout.addWidget(self.recent_files)

        main_layout.addWidget(doc_frame, stretch=0)

        # --- Welcome area (center) ---
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)

        self.label = QLabel("Welcome to OmniPitch")
        self.label.setAlignment(Qt.AlignCenter)
        self.label.setStyleSheet(
            "font-size: 28px; font-weight: bold; color: #2c3e50; margin: 40px;"
        )
        left_layout.addWidget(self.label)

        logo_pixmap = QPixmap(str(BASE_DIR / "Logo" / "Glossy OmniPitch CSV Analytics Logo.png"))
        if not logo_pixmap.isNull():
            logo_label = QLabel()
            logo_label.setPixmap(logo_pixmap)
            logo_label.setAlignment(Qt.AlignCenter)
            logo_label.setStyleSheet("margin: 10px;")
            logo_label.setScaledContents(False)
            left_layout.addWidget(logo_label, stretch=1)

        self.csv_btn = QPushButton("View CSV Data")
        self.csv_btn.setStyleSheet(
            "font-size: 18px; padding: 12px; margin: 10px;"
        )
        self.csv_btn.clicked.connect(self._on_csv_clicked)
        left_layout.addWidget(self.csv_btn)

        self.chart_btn = QPushButton("Generate Charts")
        self.chart_btn.setStyleSheet(
            "font-size: 18px; padding: 12px; margin: 10px;"
        )
        self.chart_btn.clicked.connect(self._on_chart_clicked)
        left_layout.addWidget(self.chart_btn)

        main_layout.addWidget(left_panel, stretch=1)

    def _on_csv_clicked(self) -> None:
        from src.omnipitch.ui.main_window import MainWindow as CSVWindow
        self.csv_window = CSVWindow()
        self.csv_window.show()
        self._update_doc_portal(hide=True)
        self.close()

    def _on_chart_clicked(self) -> None:
        from src.omnipitch.ui.charts_window import ChartWindow as Chart
        self.chart_window = Chart()
        self.chart_window.show()
        self._update_doc_portal(hide=True)
        self.close()

    def _update_doc_portal(self, hide: bool = False) -> None:
        """Update documents portal state."""
        if hide:
            self.doc_label.setText("No CSV loaded")
            self.recent_files.setText("-")
        else:
            self.doc_label.setText("CSV loaded")
            self.recent_files.setText("File visible in main window")


def main() -> None:
    app = QApplication(sys.argv)
    window = HomeScreen()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()