# ui/homescreen.py - Welcome Screen with Documents Portal

**Purpose**: The home screen (HomeScreen QMainWindow) presented when the app launches. Features a documents portal in the top left corner, with main content area on the right.

**Class**: `HomeScreen(QMainWindow)` - Major layout change from vertical to horizontal split.

**New UI Structure**:
- **Horizontal split** (`QHBoxLayout`) replacing the previous vertical layout
- **Left panel** (stretch=1): Welcome message, "View CSV Data" button, "Generate Charts" button
- **Right panel** (stretch=0, fixed width): "Documents" portal sidebar

**Documents Portal** (new component):
- `QFrame` with styled panel appearance (#fafafa background, subtle border)
- Header: "Documents" title
- Status label: Shows "No CSV loaded" or "CSV loaded" depending on state
- Separator line
- "Recent" section with placeholder text
- Updated dynamically when navigating to main_window or charts_window

**Updated Components**:
- `self.label` - Welcome text (larger: 28px vs 24px)
- `main_layout` - Now `QHBoxLayout` instead of `QVBoxLayout`
- `left_panel` - New widget holding the buttons with QVBoxLayout
- `main_layout.addWidget(doc_frame, stretch=0)` - Documents portal on left
- `main_layout.addWidget(left_panel, stretch=1)` - Content area stretches to fill

**Signal Slots** (updated):
- `_on_csv_clicked()`:
  - Shows MainWindow
  - Calls `_update_doc_portal(hide=True)` to update the portal status
  - Closes current HomeScreen
  
- `_on_chart_clicked()`:
  - Shows ChartWindow
  - Calls `_update_doc_portal(hide=True)` to update the portal status
  - Closes current HomeScreen

- `_update_doc_portal(hide=False)`:
  - When `hide=True`: shows "No CSV loaded" / "-"
  - When `hide=False`: shows "CSV loaded" / "File visible in main window"

**Imports** (added `QFrame`):
- `from PySide6.QtWidgets import` now includes `QFrame`

**Window Size**: Increased from 600×400 to 800×500 to accommodate the split layout.

**Design Notes**:
- The documents portal provides quick visual feedback about the application state
- When no CSV is loaded, it shows "No CSV loaded" with a "-" under "Recent"
- When navigating to either the CSV viewer or charts window, the portal updates to indicate a file is active
- The layout gracefully resizes - the documents portal maintains its minimum width while the welcome area expands
- Maintains backward compatibility with existing button functionality