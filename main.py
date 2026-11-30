# OmniPitch application entry point (src layout).
# Runs omnipitch.ui.app:run(), which launches the HomeScreen.
import sys
from pathlib import Path

src_path = Path(__file__).parent / "src"
if str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

from omnipitch.ui.app import run

if __name__ == "__main__":
    raise SystemExit(run())
