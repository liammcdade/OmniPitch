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
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


Chart = Tuple[str, Figure]  # (title, figure)


def make_responsive(
    canvas: FigureCanvas,
    base_font: float = 11.0,
    ref_size: tuple = (800, 600),
) -> None:
    """Make an embedded matplotlib figure rescale with its Qt widget.

    The figure is resized to fill the canvas (in inches at the figure dpi) and
    every text artist is scaled by ``canvas_size / ref_size`` with a minimum
    font size, so the chart stays readable as the window grows or shrinks.
    ``constrained_layout`` is enabled so titles, axis labels and legends never
    overlap the axes.
    """
    fig = canvas.figure
    try:
        fig.set_constrained_layout(True)
    except Exception:
        pass

    ref_w, ref_h = ref_size
    lock = False

    def apply() -> None:
        nonlocal lock
        if lock:
            return
        lock = True
        try:
            w = max(canvas.width(), 1)
            h = max(canvas.height(), 1)
        except RuntimeError:
            lock = False
            return

        scale = min(w / ref_w, h / ref_h)
        size = max(7.0, base_font * scale)

        # Resize the figure to match the canvas pixels so text stays crisp.
        try:
            dpi = max(fig.dpi, 1)
            fig.set_size_inches(w / dpi, h / dpi, forward=True)
        except Exception:
            pass

        for ax in fig.axes:
            artists = [ax.title, ax.xaxis.label, ax.yaxis.label]
            artists.extend(ax.get_xticklabels())
            artists.extend(ax.get_yticklabels())
            artists.extend(ax.texts)
            for artist in artists:
                try:
                    artist.set_fontsize(size)
                except Exception:
                    pass
        try:
            fig.canvas.draw_idle()
        except RuntimeError:
            pass
        lock = False

    apply()
    try:
        canvas.mpl_connect("resize_event", lambda _e: apply())
    except Exception:
        pass

    _orig_resize = canvas.resizeEvent

    def _qt_resize(event):
        try:
            _orig_resize(event)
        finally:
            apply()

    canvas.resizeEvent = _qt_resize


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
        container.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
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
            card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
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
            canvas.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            canvas.updateGeometry()
            make_responsive(canvas)
            card_layout.addWidget(canvas, stretch=1)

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
