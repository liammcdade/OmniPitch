# src/omnipitch/ui/homescreen.py
from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QMessageBox,
)


class HomeScreen(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("OmniPitch - Sports Data Analysis")
        self.resize(600, 400)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        self.label = QLabel("Welcome to OmniPitch")
        self.label.setAlignment(Qt.AlignCenter)
        self.label.setStyleSheet(
            "font-size: 24px; font-weight: bold; color: #2c3e50; margin: 40px;"
        )
        layout.addWidget(self.label)

        self.csv_btn = QPushButton("View CSV Data")
        self.csv_btn.setStyleSheet(
            "font-size: 18px; padding: 12px; margin: 10px;"
        )
        self.csv_btn.clicked.connect(self._on_csv_clicked)
        layout.addWidget(self.csv_btn)

        self.chart_btn = QPushButton("Generate Charts")
        self.chart_btn.setStyleSheet(
            "font-size: 18px; padding: 12px; margin: 10px;"
        )
        self.chart_btn.clicked.connect(self._on_chart_clicked)
        layout.addWidget(self.chart_btn)

    def _on_csv_clicked(self) -> None:
        from ui.main_window import MainWindow as CSVWindow
        self.csv_window = CSVWindow()
        self.csv_window.show()
        self.close()

    def _on_chart_clicked(self) -> None:
        from ui.charts_window import ChartWindow as Chart
        self.chart_window = Chart()
        self.chart_window.show()
        self.close()


def main() -> None:
    app = QApplication(sys.argv)
    window = HomeScreen()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()