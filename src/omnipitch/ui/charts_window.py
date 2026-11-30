# ui/charts_window.py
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
    QFileDialog,
    QInputDialog,
)

from src.omnipitch.ui.graphs.graph_bar import plot_season_totals, plot_top_goals, detect_columns
from src.omnipitch.ui.graphs.graph_pie import plot_goal_distribution_pie, plot_season_summary_pie
from src.omnipitch.ui.widgets.chart_grid import ChartGridWindow
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas


class ChartWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("OmniPitch - Goal Charts")
        self.resize(800, 600)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        self.label = QLabel("Please load a CSV file to generate charts")
        self.label.setAlignment(Qt.AlignCenter)
        self.label.setStyleSheet(
            "font-size: 18px; color: #555; margin: 40px;"
        )
        layout.addWidget(self.label)

        self.load_btn = QPushButton("Load CSV File")
        self.load_btn.setStyleSheet(
            "font-size: 16px; padding: 10px; margin: 10px;"
        )
        self.load_btn.clicked.connect(self._on_load_clicked)
        layout.addWidget(self.load_btn)

        self.info_label = QLabel("")
        self.info_label.setAlignment(Qt.AlignCenter)
        self.info_label.setStyleSheet("font-size: 12px; color: #777; margin: 10px;")
        layout.addWidget(self.info_label)

    def _on_load_clicked(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Open CSV",
            "",
            "CSV files (*.csv);;All files (*)",
        )
        if not path:
            return

        import polars as pl

        try:
            df = pl.read_csv(path)
            col_map = detect_columns(df)
            if col_map is None:
                # Show manual column selection fallback
                col_map = self._select_columns_manual(df)
                if col_map is None:
                    QMessageBox.warning(
                        self,
                        "Column Detection",
                        "Could not auto-detect required columns.\n\n"
                        "Looking for: HomeTeam, AwayTeam, Home goals and Away goals.",
                    )
                    return

            # Show season totals
            fig1 = plot_season_totals(df, close=False)
            home_goals_col = col_map["home_goals"]
            away_goals_col = col_map["away_goals"]
            total_goals = sum(df[home_goals_col].to_list() + df[away_goals_col].to_list())

            # Collect all charts to display together in a grid window.
            charts = [
                ("Season Total Goals", fig1),
                ("Top Goal Values", plot_top_goals(df, close=False)),
                ("Goal Distribution", plot_goal_distribution_pie(df, close=False)),
                ("Season Summary", plot_season_summary_pie(df, close=False)),
            ]

            self._chart_window = ChartGridWindow(charts, self)
            self._chart_window.show()

            self.label.setText(f"Charts generated from: {Path(path).name}")
            self.info_label.setText(
                f"{len(df)} matches • {total_goals:,} total goals • {len(charts)} charts displayed"
            )

            # Add action buttons at the bottom right after charts are generated
            self._add_action_buttons(charts)

        except Exception as exc:
            QMessageBox.critical(self, "Error", f"Failed to generate charts:\n{exc}")

    def _add_action_buttons(self, charts: list) -> None:
        """Add Save as PNG and Select CSV buttons at the bottom right."""
        # Clear existing layout widgets except the label and info_label
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget and widget not in (self.label, self.info_label):
                widget.deleteLater()

        # Button container with stretch to push to bottom right
        button_container = QWidget()
        button_layout = QHBoxLayout(button_container)
        button_layout.setSpacing(12)

        # Save as PNG button
        self.save_btn = QPushButton("Save as PNG")
        self.save_btn.setStyleSheet(
            "font-size: 14px; padding: 8px 16px;"
        )
        self.save_btn.clicked.connect(lambda: self._save_charts_as_png(charts))
        button_layout.addWidget(self.save_btn)

        # Select different CSV button
        self.select_btn = QPushButton("Select Different CSV")
        self.select_btn.setStyleSheet(
            "font-size: 14px; padding: 8px 16px;"
        )
        self.select_btn.clicked.connect(self._on_select_new_csv)
        button_layout.addWidget(self.select_btn)

        layout.addWidget(button_container, stretch=0)

    def _save_charts_as_png(self, charts: list) -> None:
        """Save all charts as a single PNG image."""
        from PySide6.QtWidgets import QFileDialog

        path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Charts As PNG",
            "",
            "PNG files (*.png);;All files (*)",
        )
        if not path:
            return

        try:
            # Calculate total width and max height for the composite image
            total_width = sum(fig.bbox.width for fig, _ in charts)
            max_height = max(fig.bbox.height for fig, _ in charts)

            # Create a new figure to hold all charts side by side
            fig, axes = plt.subplots(1, len(charts), figsize=(total_width / 100, max_height / 100))
            if len(charts) == 1:
                axes = [axes]

            for i, (title, fig_obj) in enumerate(charts):
                ax = axes[i]
                fig_obj.sca(ax.figure.axes[0]) if fig_obj.axes else None
                # Copy the chart content
                for child in fig_obj.axes[0].get_children():
                    ax.add_child(child)
                ax.set_title(title)

            fig.tight_layout()
            fig.savefig(path, dpi=100, bbox_inches="tight")
            plt.close(fig)
            QMessageBox.information(self, "Success", f"Charts saved to {path}")
        except Exception as exc:
            QMessageBox.critical(self, "Error", f"Failed to save charts:\n{exc}")

    def _on_select_new_csv(self) -> None:
        """Allow the user to select a different CSV file."""
        self._on_load_clicked()

    def _select_columns_manual(self, df) -> dict | None:
        """Show a dialog allowing the user to manually select columns."""
        col_names = list(df.columns)

        required = ["home_team", "away_team", "home_goals", "away_goals"]
        labels = [
            "Home Team column:",
            "Away Team column:",
            "Home Goals column:",
            "Away Goals column:",
        ]

        selected: dict = {}
        available = col_names[:]
        for i, label in enumerate(labels):
            item, ok = QInputDialog.getItem(
                self,
                "Select Column",
                label,
                available,
                0,
                False,
            )
            if not ok or not item:
                return None
            selected[required[i]] = item
            available = [c for c in available if c != item]

        # Verify all four columns exist in the CSV
        col_lower = {c.lower(): c for c in df.columns}
        for key in ["home_team", "away_team", "home_goals", "away_goals"]:
            if selected[key].lower() not in col_lower:
                QMessageBox.warning(
                    self,
                    "Column Selection",
                    f"Column '{selected[key]}' not found in the CSV.",
                )
                return None

        return selected