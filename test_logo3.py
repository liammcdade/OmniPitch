from PySide6.QtGui import QPixmap
p = QPixmap("Logo/Glossy OmniPitch CSV Analytics Logo.png")
f = open("logo_result.txt", "w")
f.write("Null: " + str(p.isNull()) + " Size: " + str(p.size()))
f.close()
