# src/omnipitch/ui/main_window.py
from __future__ import annotations

import glob as glob_module
from pathlib import Path
import os

import polars as pl

import matplotlib
matplotlib.use("QtAgg")
import matplotlib.pyplot as plt

from PySide6.QtCore import QAbstractTableModel, QTimer, Qt
from PySide6.QtWidgets import (
    QFileDialog,
    QLabel,
    QMainWindow,
    QPushButton,
    QProgressBar,
    QTableView,
    QVBoxLayout,
    QWidget,
    QMessageBox,
    QInputDialog,
)

from core.roles import build_long_table, aggregate

from ui.dialogs.graph_type_dialog import GraphTypeDialog
from ui.dialogs.axis_select_dialog import AxisSelectDialog
from ui.graphs.graph_generic import plot_bar


class PandasModel(QAbstractTableModel):
    def __init__(self, dataframe=None, parent=None):
        super().__init__(parent)
        self._dataframe = dataframe
        self._headers: list[str] = []
        if dataframe is not None:
            self._headers = list(dataframe.columns)

    def rowCount(self, parent=None):
        if self._dataframe is None:
            return 0
        return len(self._dataframe)

    def columnCount(self, parent=None):
        if self._dataframe is None:
            return 0
        return len(self._dataframe.columns)

    def data(self, index, role=Qt.DisplayRole):
        if self._dataframe is None or not index.isValid():
            return None
        if role == Qt.DisplayRole or role == Qt.EditRole:
            return str(self._dataframe[index.row(), index.column()])
        return None

    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if role != Qt.DisplayRole:
            return None
        if orientation == Qt.Horizontal and section < len(self._headers):
            return self._headers[section]
        if orientation == Qt.Vertical:
            return section
        return None

    def setDataframe(self, dataframe):
        self._dataframe = dataframe
        self._headers = list(dataframe.columns) if dataframe is not None else []
        self.layoutChanged.emit()


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("OmniPitch")
        self.resize(760, 520)

        self.showMaximized()

        self._files = glob_module.glob(os.path.join(Path(__file__).parent.parent, "**", "*.py"), recursive=True)
        self._total_files = len(self._files)
        self._loaded_files = 0

        self.loading_label = QLabel("Welcome to OpenPitch")
        self.loading_label.setAlignment(Qt.AlignCenter)
        self.loading_label.setStyleSheet(
            "font-size: 24px; font-weight: bold; color: #2c3e50; margin: 40px;"
        )

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, self._total_files)
        self.progress_bar.setValue(0)
        self.progress_bar.setStyleSheet(
            "QProgressBar { border: 2px solid #bdc3c7; border-radius: 5px; text-align: center; }"
            "QProgressBar::chunk { background-color: #3498db; width: 10px; }"
        )

        self.status_label = QLabel(f"0 of {self._total_files} files loaded")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("font-size: 14px; color: #555; margin: 10px;")

        self.summary_label = QLabel("")
        self.summary_label.setAlignment(Qt.AlignCenter)
        self.summary_label.setStyleSheet("font-size: 14px; color: #555; margin: 10px;")

        self.open_button = QPushButton("Open CSV…")
        self.open_button.clicked.connect(self._on_open_clicked)

        self.chart_button = QPushButton("Bar Chart")
        self.chart_button.clicked.connect(self._on_chart_clicked)

        self.table_view = QTableView()
        self.table_view.setAlternatingRowColors(True)
        self.model = PandasModel()
        self.table_view.setModel(self.model)

        central = QWidget(self)
        layout = QVBoxLayout(central)
        layout.addWidget(self.loading_label, stretch=0)
        layout.addWidget(self.progress_bar, stretch=0)
        layout.addWidget(self.status_label, stretch=0)
        layout.addWidget(self.open_button, stretch=0)
        layout.addWidget(self.table_view, stretch=1)
        self.setCentralWidget(central)

        self._dataframe = None
        self._loading_timer = QTimer()
        self._loading_timer.timeout.connect(self._simulate_loading)
        self._loading_timer.start(500)
        self._simulate_loading()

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
            df = pl.read_csv(path)
            # Store the full loaded dataframe so charts can use it directly.
            self._dataframe = df
            self.model.setDataframe(df)
            self._render_summary(df)
        except Exception as exc:  # noqa: BLE001
            self._show_error(exc)
            return

    def _on_chart_clicked(self) -> None:
        if self._dataframe is None:
            self._show_error(Exception("No CSV loaded. Please open a CSV file first."))
            return

        # 1. Choose a graph type.
        type_dlg = GraphTypeDialog(self)
        if not type_dlg.exec():
            return
        graph_type = type_dlg.selected_type()
        if graph_type is None or graph_type != "Bar Chart":
            self._show_error(Exception(f"{graph_type} is not implemented yet."))
            return

        # 2. Pick the X and Y axes (can mix two columns, e.g. home/away).
        axis_dlg = AxisSelectDialog(list(self._dataframe.columns), self)
        if not axis_dlg.exec():
            return
        sel = axis_dlg.selection()
        if sel is None:
            return

        # 3. Build the long (melted) table and aggregate Y by X.
        try:
            long = build_long_table(
                self._dataframe,
                sel.x_columns,
                sel.y_columns,
                x_label=sel.x_label,
                y_label=sel.y_label,
                side_labels=sel.side_labels,
            )
            grouped = aggregate(long, sel.x_label, sel.y_label, sel.agg)
        except Exception as exc:  # noqa: BLE001
            self._show_error(Exception(f"Failed to prepare chart data: {exc}"))
            return

        if grouped.is_empty():
            self._show_error(Exception("No data to chart after grouping."))
            return

        # 4. Draw the bar chart.
        try:
            fig = plot_bar(
                grouped[sel.x_label].to_list(),
                grouped[sel.y_label].to_list(),
                x_label=sel.x_label,
                y_label=sel.y_label,
                title=f"{sel.y_label} ({sel.agg}) by {sel.x_label}",
            )
        except Exception as exc:  # noqa: BLE001
            self._show_error(Exception(f"Failed to draw chart: {exc}"))
            return

        import matplotlib.pyplot as plt

        plt.show()


    # ---- CSV View -----------------------------------------------------
    def _show_csv_view(self) -> None:
        df = self._dataframe if self._dataframe is not None else self.model._dataframe
        if df is None:
            self._show_error(Exception("No data to display."))
            return

        # Show CSV in a new window or message
        rows = len(df)
        cols = len(df.columns)
        header = ", ".join(df.columns[:10]) + (f", ... ({cols - 10} more cols)" if cols > 10 else "")
        QMessageBox.information(self, "CSV View", f"Rows: {rows}\nColumns: {cols}\nColumns: {header}")

    # ---- Generate Chart -----------------------------------------------
    def _on_generate_chart(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Select CSV for chart", "", "CSV files (*.csv);;All files (*)"
        )
        if not path:
            return

        try:
            df = pl.read_csv(path)
        except Exception as exc:
            QMessageBox.critical(self, "Error", f"Failed to read file:\n{exc}")
            return

        col_map = self._detect_columns(df)
        if col_map is None:
            # Show manual column selection fallback
            col_map = self._select_columns_manual(df)
            if col_map is None:
                QMessageBox.warning(
                    self,
                    "Column Detection",
                    "Could not auto-detect the required columns.\n\n"
                    "Looking for: HomeTeam, AwayTeam, Home goals (e.g. FTHG) "
                    "and Away goals (e.g. FTAG).",
                )
                return

        try:
            data = df.select([
                pl.col(col_map["home_team"]).alias("home"),
                pl.col(col_map["away_team"]).alias("away"),
                pl.col(col_map["home_goals"]).cast(pl.Int64, strict=False).alias("hg"),
                pl.col(col_map["away_goals"]).cast(pl.Int64, strict=False).alias("ag"),
            ]).drop_nulls()
        except Exception as exc:
            QMessageBox.critical(self, "Error", f"Failed to parse goals:\n{exc}")
            return

        if len(data) == 0:
            QMessageBox.warning(self, "Empty Data", "No valid rows after parsing goals.")
            return

        home_goals  = data["hg"].to_list()
        away_goals  = data["ag"].to_list()
        home_teams  = data["home"].to_list()
        away_teams  = data["away"].to_list()

        # ---------- SEASON TOTALS ----------
        total_home = sum(home_goals)
        total_away = sum(away_goals)
        total      = total_home + total_away
        n_matches  = len(data)

        # ---------- TOP 5 MOST LIKELY GOAL VALUES ----------
        from collections import Counter
        home_counts = Counter(home_goals)
        away_counts = Counter(away_goals)
        top_home = sorted(home_counts.items(), key=lambda x: (-x[1], x[0]))[:5]
        top_away = sorted(away_counts.items(), key=lambda x: (-x[1], x[0]))[:5]


        # ---------- FIGURE: 1 row × 3 panels ----------
        fig, axes = plt.subplots(
            1, 3, figsize=(17, 6.5),
            gridspec_kw={"width_ratios": [0.8, 1.1, 1.1]},
        )

        # --- Panel 1: season total home vs away ---
        ax = axes[0]
        bars = ax.bar(
            ["Home", "Away"], [total_home, total_away],
            color=["#3498db", "#e74c3c"], edgecolor=["#2980b9", "#c0392b"],
        )
        ax.set_title("Season Total Goals", fontsize=12, fontweight="bold")
        ax.set_ylabel("Goals scored")
        for bar, val in zip(bars, [total_home, total_away]):
            pct = 100 * val / total if total else 0
            ax.text(bar.get_x() + bar.get_width() / 2, val,
                    f"{val:,}\n({pct:.1f}%)",
                    ha="center", va="bottom", fontsize=11, fontweight="bold")
        ax.set_ylim(0, max(total_home, total_away) * 1.25)
        ax.grid(axis="y", alpha=0.3)

        # --- Panel 2: top 5 most likely home goals ---
        ax = axes[1]
        labels_h = [f"{g} goal{'s' if g != 1 else ''}" for g, _ in top_home]
        vals_h   = [c for _, c in top_home]
        bars_h   = ax.bar(labels_h, vals_h, color="#3498db", edgecolor="#2980b9")
        ax.set_title("Top 5 Most Likely — Home Goals", fontsize=12, fontweight="bold")
        ax.set_xlabel("Goals scored by the home team")
        ax.set_ylabel("Matches")
        ax.grid(axis="y", alpha=0.3)
        for bar, (gval, cnt) in zip(bars_h, top_home):
            pct = 100 * cnt / n_matches if n_matches else 0
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height(),
                    f"{cnt} ({pct:.1f}%)",
                    ha="center", va="bottom", fontsize=9, fontweight="bold")
        ax.set_ylim(0, max(vals_h) * 1.35)

        # --- Panel 3: top 5 most likely away goals ---
        ax = axes[2]
        labels_a = [f"{g} goal{'s' if g != 1 else ''}" for g, _ in top_away]
        vals_a   = [c for _, c in top_away]
        bars_a   = ax.bar(labels_a, vals_a, color="#e74c3c", edgecolor="#c0392b")
        ax.set_title("Top 5 Most Likely — Away Goals", fontsize=12, fontweight="bold")
        ax.set_xlabel("Goals scored by the away team")
        ax.set_ylabel("Matches")
        ax.grid(axis="y", alpha=0.3)
        for bar, (gval, cnt) in zip(bars_a, top_away):
            pct = 100 * cnt / n_matches if n_matches else 0
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height(),
                    f"{cnt} ({pct:.1f}%)",
                    ha="center", va="bottom", fontsize=9, fontweight="bold")
        ax.set_ylim(0, max(vals_a) * 1.35)

        plt.tight_layout()
        plt.show()

    def _detect_columns(self, df) -> dict | None:
        """Auto-detect HomeTeam, AwayTeam, Home Goals, Away Goals columns.

        Returns a dict mapping role -> actual column name, or None if any
        of the four required roles cannot be matched. Each role needs only
        one matching term from its list; all four roles must be present.
        """
        col_names = {c.lower(): c for c in df.columns}

        key_terms = {
            "home_team": ["home", "hometeam", "home_team", "home team"],
            "away_team": ["away", "awayteam", "away_team", "away team"],
            "home_goals": [
                "goals", "hg", "home_goals", "fulltime_home", "ft_home",
                "homegoal", "home_goal", "hgoal", "home goals", "fthg",
            ],
            "away_goals": [
                "goals", "ag", "away_goals", "fulltime_away", "ft_away",
                "awaygoal", "away_goal", "agoal", "away goals", "ftag",
            ],
        }

        detected: dict = {}
        for key, terms in key_terms.items():
            for term in terms:
                if term in col_names:
                    detected[key] = col_names[term]
                    break
            else:
                continue  # no term matched for this role

        if len(detected) < 4:
            return None
        return detected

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

    # ---- fake loading ---------------------------------------------------
    def _simulate_loading(self) -> None:
        if self._loaded_files < self._total_files:
            self._loaded_files += 1
            self.progress_bar.setValue(self._loaded_files)
            self.status_label.setText(
                f"{self._loaded_files} of {self._total_files} files loaded"
            )
        else:
            self._loading_timer.stop()
            self.loading_label.setText("Ready")
            self.progress_bar.setVisible(False)
            self.status_label.setText("All files loaded")

    # ---- rendering ------------------------------------------------------
    def _render_summary(self, df) -> None:
        row_count = len(df)
        col_count = len(df.columns)
        self.summary_label.setText(
            f"{row_count:,} rows, {col_count} columns"
        )

    def _show_error(self, exc: Exception) -> None:
        self.summary_label.setText(f"⚠ Failed to read file: {exc}")
        self.model.setDataframe(None)
        self.table_view.clearSelection()


def main() -> int:
    """Standalone entry point: show the CSV + chart main window."""
    import sys

    from PySide6.QtWidgets import QApplication

    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    return app.exec()
