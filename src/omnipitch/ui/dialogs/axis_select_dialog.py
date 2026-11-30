# src/omnipitch/ui/dialogs/axis_select_dialog.py
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QComboBox,
    QLineEdit,
    QPushButton,
    QDialogButtonBox,
    QGroupBox,
    QRadioButton,
    QButtonGroup,
    QMessageBox,
    QWidget,
)


@dataclass
class AxisSelection:
    """Result of the axis-selection dialog."""

    x_columns: list[str]
    y_columns: list[str]
    x_label: str
    y_label: str
    agg: str  # "sum" | "count" | "mean" | "min" | "max"
    side_labels: list[str]  # [label for column 1, label for column 2]


def _field_row(label_text: str, widget: QWidget) -> QWidget:
    """A label + widget row that can be shown/hidden as a unit."""
    container = QWidget()
    row = QHBoxLayout(container)
    row.setContentsMargins(0, 0, 0, 0)
    row.addWidget(QLabel(label_text))
    row.addWidget(widget)
    return container


class AxisSelectDialog(QDialog):
    """Let the user pick X and Y axes from the loaded CSV columns.

    Each axis can be a single column or a pair of columns (e.g. Home Team +
    Away Team, or Home Goals + Away Goals) which is the "mix 2" home/away
    behaviour requested.
    """

    AGG_OPTIONS = ["Sum", "Count", "Mean", "Min", "Max"]

    def __init__(self, columns: Sequence[str], parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Select X and Y Axes")
        self.resize(560, 520)
        self._columns = list(columns)

        layout = QVBoxLayout(self)

        info = QLabel("Available columns: " + ", ".join(self._columns))
        info.setWordWrap(True)
        info.setStyleSheet("color: #555; font-size: 12px;")
        layout.addWidget(info)

        # ---- X axis ----
        x_group = QGroupBox("X Axis")
        x_layout = QVBoxLayout()
        self.x_mode_single = QRadioButton("Single column")
        self.x_mode_pair = QRadioButton("Two columns (mix two, e.g. Home Team + Away Team)")
        self.x_mode_single.setChecked(True)
        x_mode_group = QButtonGroup(self)
        x_mode_group.addButton(self.x_mode_single)
        x_mode_group.addButton(self.x_mode_pair)
        x_layout.addWidget(self.x_mode_single)
        x_layout.addWidget(self.x_mode_pair)

        self.x_row_single = _field_row("X column:", QComboBox())
        self.x_row_single.findChild(QComboBox).addItems(self._columns)
        self.x_row_pair1 = _field_row("X column 1:", QComboBox())
        self.x_row_pair1.findChild(QComboBox).addItems(self._columns)
        self.x_row_pair2 = _field_row("X column 2:", QComboBox())
        self.x_row_pair2.findChild(QComboBox).addItems(self._columns)
        self.x_label_edit = QLineEdit("X")

        x_layout.addWidget(self.x_row_single)
        x_layout.addWidget(self.x_row_pair1)
        x_layout.addWidget(self.x_row_pair2)
        x_layout.addWidget(_field_row("X axis label:", self.x_label_edit))
        x_group.setLayout(x_layout)
        layout.addWidget(x_group)

        # ---- Y axis ----
        y_group = QGroupBox("Y Axis")
        y_layout = QVBoxLayout()
        self.y_mode_single = QRadioButton("Single column")
        self.y_mode_pair = QRadioButton("Two columns (mix two, e.g. Home Goals + Away Goals)")
        self.y_mode_single.setChecked(True)
        y_mode_group = QButtonGroup(self)
        y_mode_group.addButton(self.y_mode_single)
        y_mode_group.addButton(self.y_mode_pair)
        y_layout.addWidget(self.y_mode_single)
        y_layout.addWidget(self.y_mode_pair)

        self.y_row_single = _field_row("Y column:", QComboBox())
        self.y_row_single.findChild(QComboBox).addItems(self._columns)
        self.y_row_pair1 = _field_row("Y column 1:", QComboBox())
        self.y_row_pair1.findChild(QComboBox).addItems(self._columns)
        self.y_row_pair2 = _field_row("Y column 2:", QComboBox())
        self.y_row_pair2.findChild(QComboBox).addItems(self._columns)
        self.y_label_edit = QLineEdit("Y")
        self.agg_combo = QComboBox()
        self.agg_combo.addItems(self.AGG_OPTIONS)

        y_layout.addWidget(self.y_row_single)
        y_layout.addWidget(self.y_row_pair1)
        y_layout.addWidget(self.y_row_pair2)
        y_layout.addWidget(_field_row("Y axis label:", self.y_label_edit))
        y_layout.addWidget(_field_row("Aggregate Y by X:", self.agg_combo))
        y_group.setLayout(y_layout)
        layout.addWidget(y_group)

        # ---- Side labels ----
        side_group = QGroupBox("Side labels (used when mixing two columns)")
        side_layout = QHBoxLayout()
        self.side1_edit = QLineEdit("Home")
        self.side2_edit = QLineEdit("Away")
        side_layout.addWidget(QLabel("Side 1:"))
        side_layout.addWidget(self.side1_edit)
        side_layout.addWidget(QLabel("Side 2:"))
        side_layout.addWidget(self.side2_edit)
        side_group.setLayout(side_layout)
        layout.addWidget(side_group)

        self._refresh_visibility()
        self.x_mode_single.toggled.connect(self._refresh_visibility)
        self.x_mode_pair.toggled.connect(self._refresh_visibility)
        self.y_mode_single.toggled.connect(self._refresh_visibility)
        self.y_mode_pair.toggled.connect(self._refresh_visibility)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._on_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        self._selection: AxisSelection | None = None

    # ---- visibility ----
    def _refresh_visibility(self) -> None:
        x_pair = self.x_mode_pair.isChecked()
        self.x_row_single.setVisible(not x_pair)
        self.x_row_pair1.setVisible(x_pair)
        self.x_row_pair2.setVisible(x_pair)

        y_pair = self.y_mode_pair.isChecked()
        self.y_row_single.setVisible(not y_pair)
        self.y_row_pair1.setVisible(y_pair)
        self.y_row_pair2.setVisible(y_pair)

    # ---- accept + validation ----
    def _combo(self, row_widget: QWidget) -> QComboBox:
        return row_widget.findChild(QComboBox)

    def _on_accept(self) -> None:
        x_cols: list[str] = []
        if self.x_mode_single.isChecked():
            x_cols = [self._combo(self.x_row_single).currentText()]
        else:
            x_cols = [
                self._combo(self.x_row_pair1).currentText(),
                self._combo(self.x_row_pair2).currentText(),
            ]

        y_cols: list[str] = []
        if self.y_mode_single.isChecked():
            y_cols = [self._combo(self.y_row_single).currentText()]
        else:
            y_cols = [
                self._combo(self.y_row_pair1).currentText(),
                self._combo(self.y_row_pair2).currentText(),
            ]

        x_label = self.x_label_edit.text().strip() or "X"
        y_label = self.y_label_edit.text().strip() or "Y"
        agg = self.agg_combo.currentText().lower()
        side_labels = [
            self.side1_edit.text().strip() or "Side 1",
            self.side2_edit.text().strip() or "Side 2",
        ]

        # Validation
        missing = [c for c in x_cols + y_cols if c not in self._columns]
        if missing:
            QMessageBox.warning(
                self, "Invalid column",
                f"The following columns were not found in the CSV: {', '.join(missing)}",
            )
            return
        if len(x_cols) == 2 and x_cols[0] == x_cols[1]:
            QMessageBox.warning(
                self, "Invalid selection",
                "X column 1 and X column 2 must be different columns.",
            )
            return
        if len(y_cols) == 2 and y_cols[0] == y_cols[1]:
            QMessageBox.warning(
                self, "Invalid selection",
                "Y column 1 and Y column 2 must be different columns.",
            )
            return

        self._selection = AxisSelection(
            x_columns=x_cols,
            y_columns=y_cols,
            x_label=x_label,
            y_label=y_label,
            agg=agg,
            side_labels=side_labels,
        )
        self.accept()

    def selection(self) -> AxisSelection | None:
        return self._selection

