"""MORPHIA butterfly logo asset helper (kept separate from brand font)."""
from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap

LOGO_PATH = Path(__file__).resolve().parent / "assets" / "logos" / "morphia_butterfly.png"


def get_brand_logo(width=170, height=125):
    """Load and smoothly scale the butterfly logo."""
    pixmap = QPixmap(str(LOGO_PATH))
    if pixmap.isNull():
        return QPixmap()
    return pixmap.scaled(
        width, height,
        Qt.AspectRatioMode.KeepAspectRatio,
        Qt.TransformationMode.SmoothTransformation,
    )
