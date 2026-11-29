# src/omnipitch/ui/app.py
from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from .main_window import MainWindow


def run() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("OmniPitch")
    window = MainWindow()
    window.show()
    return app.exec()