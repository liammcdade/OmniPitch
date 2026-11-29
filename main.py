# OmniPitch application entry point (repo-root layout).
# Runs ui.app:run(), which launches the HomeScreen.
from ui.app import run

if __name__ == "__main__":
    raise SystemExit(run())