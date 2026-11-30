from ui.homescreen import HomeScreen
import sys
from PySide6.QtWidgets import QApplication

app = QApplication(sys.argv)
w = HomeScreen()
w.show()

# Check if logo pixmap loaded correctly
from PySide6.QtGui import QPixmap
from pathlib import Path
base = Path(__file__).resolve().parent.parent if '__file__' in dir() else Path.cwd()
print("BASE_DIR:", base)
print("Logo path:", base / "Logo" / "Glossy OmniPitch CSV Analytics Logo.png")

pixmap = QPixmap(str(base / "Logo" / "Glossy OmniPitch CSV Analytics Logo.png"))
print("Pixmap null:", pixmap.isNull())
print("Pixmap size:", pixmap.size())

sys.exit(app.exec())
