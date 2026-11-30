# ui/dialogs/graph_type_dialog.py - Graph Type Selector

**Purpose**: Simple dialog asking the user which graph type they want to create.

**Class**: `GraphTypeDialog(QDialog)`

**UI Components**:
- `QLabel` - Prompt text: "Choose a graph type:"
- `QListWidget` - Contains one item: "Bar Chart" (the only implemented type)
- `QDialogButtonBox` - OK and Cancel buttons

**Constructor**: `__init__(self, parent=None)`
- Sets window title: "Select Graph Type"
- Resizes to 360×300
- Creates QVBoxLayout
- Adds label, list widget (with "Bar Chart" pre-selected), and button box
- OK button calls `self.accept()`, Cancel calls `self.reject()`

**Method**: `selected_type() -> str | None`
- Returns the text of the current QListWidget item
- Returns `None` if no item is selected (should not happen since "Bar Chart" is pre-selected)

**Design Notes**:
- Only lists "Bar Chart" - other types (Pie, Line, Scatter) were removed per the project's "graph_type_dialog offers unimplemented types" cleanup item
- Minimal dialog - just a list selection with OK/Cancel
- Used by both `main_window.py` and `charts_window.py` for graph type selection
- The `selected_type()` result is checked against `"Bar Chart"` - if different, an error is shown

**Imports**:
- `from __future__ import annotations`
- `from PySide6.QtWidgets import QDialog, QVBoxLayout, QListWidget, QListWidgetItem, QDialogButtonBox, QLabel`