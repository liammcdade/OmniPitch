from PySide6.QtGui import QPixmap
import sys
p = QPixmap("Logo/Glossy OmniPitch CSV Analytics Logo.png")
sys.stdout.write("Null: " + str(p.isNull()) + " Size: " + str(p.size()))
