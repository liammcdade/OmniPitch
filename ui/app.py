# src/omnipitch/ui/app.py
from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from .homescreen import main


def run() -> int:
    return main()