# src/omnipitch/ui/dialogs/graph_type_dialog.py
from __future__ import annotations

from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QListWidget,
    QListWidgetItem,
    QDialogButtonBox,
    QLabel,
)


class GraphTypeDialog(QDialog):
    """Ask the user which graph type they want to create."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Select Graph Type")
        self.resize(360, 300)

        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Choose a graph type:"))

        self._list = QListWidget()
        self._list.addItem(QListWidgetItem("Bar Chart"))
        self._list.addItem(QListWidgetItem("Pie Chart"))
        self._list.addItem(QListWidgetItem("Line Chart"))
        self._list.addItem(QListWidgetItem("Scatter Chart"))
        self._list.setCurrentRow(0)
        layout.addWidget(self._list)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def selected_type(self) -> str | None:
        item = self._list.currentItem()
        return item.text() if item is not None else None
