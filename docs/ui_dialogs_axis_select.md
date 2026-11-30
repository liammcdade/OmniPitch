# ui/dialogs/axis_select_dialog.py - X/Y Axis and Aggregation Selector

**Purpose**: Dialog that lets the user pick X and Y axes from loaded CSV columns, choose aggregation function, and specify side labels for home/away mixing.

**Key Data Class**: `AxisSelection` (dataclass)
- `x_columns: list[str]` - Selected X column name(s)
- `y_columns: list[str]` - Selected Y column name(s)
- `x_label: str` - Label for X axis (e.g. "Team")
- `y_label: str` - Label for Y axis (e.g. "Goals")
- `agg: str` - Aggregation function: "sum" | "count" | "mean" | "min" | "max"
- `side_labels: list[str]` - [label for column 1, label for column 2] (e.g. ["Home", "Away"])

**Class**: `AxisSelectDialog(QDialog)`

**Constructor**: `__init__(self, columns: Sequence[str], parent=None)`
- Stores `self._columns = list(columns)` - the available column names from the CSV
- Sets window title: "Select X and Y Axes"
- Resizes to 560×520
- Creates main QVBoxLayout
- Adds info label showing available columns

**X Axis Configuration**:
- Two radio buttons: "Single column" (default) and "Two columns (mix two, e.g. Home Team + Away Team)"
- Button group (`QButtonGroup`) ensures mutual exclusivity
- Single mode: `QComboBox` with all column names, plus a line edit for custom X label
- Pair mode: Two `QComboBox`es for column 1 and column 2, plus line edits for X labels
- Visibility toggle: `_refresh_visibility()` shows/hides pair widgets based on which radio is selected
- Both radios' `toggled` signals connect to `_refresh_visibility()`

**Y Axis Configuration** (similar to X, but with additional aggregation selector):
- Two radio buttons: "Single column" (default) and "Two columns"
- Single mode: `QComboBox` with all column names
- Pair mode: Two `QComboBox`es
- Additional widgets:
  - `QComboBox` for aggregation: items ["Sum", "Count", "Mean", "Min", "Max"] (stored as `AGG_OPTIONS = ["Sum", "Count", "Mean", "Min", "Max"]`, user selection is lowercased)
  - `QLineEdit` for Y axis label
- Side labels section: Two `QLineEdit`s for "Side 1" and "Side 2" (default "Home" and "Away")

**Accept Workflow**: `_on_accept()`
1. Determines X columns based on which radio is selected:
   - Single: `[current text from single combo]`
   - Pair: `[current text from combo 1, current text from combo 2]`
2. Determines Y columns similarly
3. Gets X label from `QLineEdit` (default "X") or Y label (default "Y")
4. Gets aggregation from combo box, lowercased
5. Gets side labels from line edits (default "Side 1"/"Side 2")
6. **Validation**:
   - Checks that all selected columns exist in `self._columns`
   - If 2 X columns selected, validates they are different
   - If 2 Y columns selected, validates they are different
   - If validation fails, shows `QMessageBox.warning()` and returns (does NOT accept)
7. If validation passes, creates `AxisSelection` dataclass instance and calls `self.accept()`

**Method**: `selection() -> AxisSelection | None`
- Returns the stored `AxisSelection` instance (set during `_on_accept()`)
- Returns `None` if the dialog was rejected without acceptance

**Design Notes**:
- Central dialog used by both `main_window.py._on_generate_chart()` and `charts_window.py` (though charts_window uses its own detect_columns)
- Supports "mix two" home/away behaviour: when user selects 2 X columns + 2 Y columns, the `build_long_table()` function in `core/roles.py` will emit 2 rows per match (home + away)
- Aggregation options displayed as "Sum"/"Count"/etc. but stored internally as "sum"/"count"/etc. (lowercased)
- Visibility `_refresh_visibility()` dynamically shows/hides the appropriate widgets depending on single/pair mode for both X and Y axes
- Uses `@dataclass` for `AxisSelection` - simple data carrier with no methods

**Imports**:
- `from __future__ import annotations`
- `from dataclasses import dataclass`
- `from typing import Sequence`
- `from PySide6.QtCore import Qt`
- `from PySide6.QtWidgets import`:
  - `QDialog, QVBoxLayout, QHBoxLayout`
  - `QLabel, QComboBox, QLineEdit`
  - `QPushButton`
  - `QDialogButtonBox`
  - `QGroupBox, QRadioButton, QButtonGroup`
  - `QMessageBox`
  - `QWidget`

**Design Notes**:
- One of the more complex dialogs in the UI due to the multiple configuration options (single vs pair for X and Y, aggregation choice, side labels)
- Validation is thorough - prevents user from selecting invalid column combinations
- The `side_labels` are specifically used when the "mix two" home/away mode is active