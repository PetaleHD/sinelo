import sys
from pathlib import Path

import pytest

WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL))


@pytest.fixture(scope="session")
def dist():
    """Baut die Seite einmal nach dist/ und gibt den Ordner zurück."""
    import build
    ziel = WURZEL / "dist"
    build.baue(ziel)
    return ziel
