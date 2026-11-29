"""PySide6 desktop UI for OmniPitch.
Displays sports data analysis results.
Imports only from core module — no circular dependencies.
"""

import sys
from PySide6.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QLabel, QPushButton, QFileDialog, QTextEdit
from PySide6.QtCore import Qt


class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("OmniPitch - Sports Data Analysis")
        self.resize(800, 600)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        self.label = QLabel("Select a CSV file to analyze")
        self.label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.label)

        self.select_btn = QPushButton("Select CSV File")
        self.select_btn.clicked.connect(self.select_file)
        layout.addWidget(self.select_btn)

        self.results_area = QTextEdit()
        self.results_area.setReadOnly(True)
        layout.addWidget(self.results_area)

    def select_file(self):
        """Open file dialog and process selected CSV."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select CSV File",
            "",
            "CSV Files (*.csv);;All Files (*)"
        )
        if not file_path:
            return

        # Import core here to avoid top-level UI dependency
        from core.init import read_csv_file

        row_count, column_names = read_csv_file(file_path)

        self.label.setText(f"File: {file_path.split('/')[-1]}")
        self.results_area.setPlainText(
            f"Row count: {row_count}\n"
            f"Columns: {', '.join(column_names)}"
        )


def main():
    """Entry point for the application."""
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()