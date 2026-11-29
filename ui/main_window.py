# src/omnipitch/ui/main_window.py
from __future__ import annotations

from PySide6.QtWidgets import (
    QFileDialog,
    QLabel,
    QMainWindow,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from core.models import DatasetSummary
from core.ingestion import summarize_csv


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("OmniPitch")
        self.resize(760, 520)

        self.open_button = QPushButton("Open CSV…")
        self.open_button.clicked.connect(self._on_open_clicked)

        self.summary_label = QLabel("No dataset loaded.")
        self.summary_label.setWordWrap(True)

        self.columns_view = QTextEdit()
        self.columns_view.setReadOnly(True)
        self.columns_view.setPlaceholderText("Columns will appear here.")

        central = QWidget(self)
        layout = QVBoxLayout(central)
        layout.addWidget(self.open_button)
        layout.addWidget(self.summary_label)
        layout.addWidget(self.columns_view, stretch=1)
        self.setCentralWidget(central)

    # ---- handlers -------------------------------------------------------
    def _on_open_clicked(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Open CSV",
            "",
            "CSV files (*.csv);;All files (*)",
        )
        if not path:
            return

        try:
            summary = summarize_csv(path)          # ← single core call
        except Exception as exc:                    # noqa: BLE001
            self._show_error(exc)
            return

        self._render_summary(summary)

    # ---- rendering ------------------------------------------------------
    def _render_summary(self, summary: DatasetSummary) -> None:
        self.summary_label.setText(
            f"{summary.path.name} — {summary.row_count:,} rows, "
            f"{len(summary.column_names)} columns"
        )
        self.columns_view.setPlainText("\n".join(summary.column_names))

    def _show_error(self, exc: Exception) -> None:
        self.summary_label.setText(f"⚠ Failed to read file: {exc}")
        self.columns_view.clear()