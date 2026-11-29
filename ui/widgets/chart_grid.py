# src/omnipitch/ui/widgets/chart_grid.py
from __future__ import annotations

import math
from typing import Sequence, Tuple

import matplotlib

# Ensure the QtAgg backend so figures can be embedded in PySide6 windows.
matplotlib.use("QtAgg", force=True)

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QGridLayout,
    QLabel,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


Chart = Tuple[str, Figure]  # (title, figure)


class ChartGridWindow(QWidget):
    """Display multiple matplotlib figures in a responsive grid that fills the window.

    Charts are laid out in roughly a square grid (columns = ceil(sqrt(n))),
    each in its own card with a title bar. A scroll area wraps the grid so the
    window stays usable even with many charts.
    """

    def __init__(self, charts: Sequence[Chart], parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("OmniPitch - Charts")
        self.resize(1200, 800)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        container = QWidget()
        container.setStyleSheet("QWidget { background: #fafafa; }")
        grid = QGridLayout(container)
        grid.setSpacing(16)
        grid.setContentsMargins(8, 8, 8, 8)

        n = len(charts)
        if n == 0:
            cols = 1
            rows = 1
        else:
            cols = math.ceil(math.sqrt(n))
            rows = math.ceil(n / cols)

        for i, (title, fig) in enumerate(charts):
            row = i // cols
            col = i % cols

            card = QWidget()
            card.setStyleSheet(
                "QWidget { background: white; border: 1px solid #ddd; "
                "border-radius: 8px; }"
            )
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(10, 10, 10, 10)
            card_layout.setSpacing(8)

            title_label = QLabel(title)
            title_label.setAlignment(Qt.AlignCenter)
            title_label.setStyleSheet(
                "font-size: 14px; font-weight: bold; color: #2c3e50; "
                "padding-bottom: 6px; border-bottom: 1px solid #eee;"
            )
            card_layout.addWidget(title_label)

            canvas = FigureCanvas(fig)
            canvas.setMinimumSize(400, 300)
            card_layout.addWidget(canvas)

            grid.addWidget(card, row, col)

        # Let all columns/rows stretch equally so charts fill the window.
        for c in range(cols):
            grid.setColumnStretch(c, 1)
        for r in range(rows):
            grid.setRowStretch(r, 1)

        if n == 0:
            empty = QLabel("No charts to display.")
            empty.setAlignment(Qt.AlignCenter)
            empty.setStyleSheet("font-size: 16px; color: #888; padding: 40px;")
            grid.addWidget(empty, 0, 0)

        scroll.setWidget(container)
        layout.addWidget(scroll)
