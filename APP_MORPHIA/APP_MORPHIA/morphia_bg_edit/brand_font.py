"""MORPHIA brand typography (A3: Cormorant Garamond).

Place CormorantGaramond-Regular.ttf in assets/fonts/ to load it directly.
If it is not bundled/installed, the app falls back to the system font family.
"""
from pathlib import Path
from PySide6.QtGui import QFont, QFontDatabase

ROOT = Path(__file__).resolve().parent
FONT_PATH = ROOT / "assets" / "fonts" / "CormorantGaramond-Regular.ttf"

_FONT_FAMILY = "Cormorant Garamond"
_FONT_ID = -1

if FONT_PATH.exists():
    _FONT_ID = QFontDatabase.addApplicationFont(str(FONT_PATH))
    if _FONT_ID >= 0:
        _families = QFontDatabase.applicationFontFamilies(_FONT_ID)
        if _families:
            _FONT_FAMILY = _families[0]


def get_brand_font(size=30, weight=QFont.Weight.DemiBold):
    """Return the font used only for MORPHIA brand text."""
    font = QFont(_FONT_FAMILY)
    font.setPointSize(size)
    font.setWeight(weight)
    return font


def apply_brand_font(widget, size=30, weight=QFont.Weight.DemiBold):
    """Apply the MORPHIA brand font to a QLabel or other QWidget."""
    widget.setFont(get_brand_font(size, weight))
    return widget
