"""Unmodified, licensed font assets available only to this package.

Application font registration is handled by Qt in the desktop GUI. This
module does not install OS fonts, fetch fonts, or alter automatic document
font selection. A document may explicitly name a bundled family, but
recipients must separately install it in their own document viewer.
"""
from pathlib import Path

FONT_ROOT = Path(__file__).parent / "assets" / "fonts"
FONT_FILES = {
    "Myanmar Para Mono": "MyanmarParaMono-Regular.ttf",
    "Noto Sans Myanmar": "NotoSansMyanmar-Regular.ttf",
    "Pyidaungsu": "Pyidaungsu-Regular.ttf",
}


def font_assets():
    """Return known packaged fonts that actually exist; never probe the network."""
    return {
        family: FONT_ROOT / filename
        for family, filename in FONT_FILES.items()
        if (FONT_ROOT / filename).is_file()
    }
