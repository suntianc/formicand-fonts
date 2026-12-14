"""Keep native script shaping, marks and variable axes for the optional packs."""

from fontTools.ttLib import TTFont

from . import SOURCES
from .font import save


def companion_job(item):
    name, target = item
    source = SOURCES / ("NotoSans" + name + ".ttf")
    f = TTFont(source, recalcTimestamp=False)
    save(f, target / "web" / "extra" / (source.stem + ".woff2"))
