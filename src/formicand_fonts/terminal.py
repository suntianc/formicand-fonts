"""Add the locked Nerd Fonts symbol set to the already hinted Code master."""

from io import BytesIO
from zipfile import ZipFile

from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates

from . import SOURCES
from .font import finish_cmap, metadata, western_sources


def _fit_symbol(glyph, code, upem, ascent, descent):
    """Keep icon proportions. Only Powerline dividers fill the entire line box."""
    if glyph.isComposite():
        raise ValueError(f"Unexpected component in symbol U+{code:X}")
    if not glyph.numberOfContours:
        if code != 0xEC03:  # cod-blank intentionally reserves one empty cell
            raise ValueError(f"Empty symbol U+{code:X}")
        return
    glyph.removeHinting()
    if 0xE0B0 <= code <= 0xE0D7:
        # Preserve the source's edge bleed so solid segments meet at fractional sizes.
        sx, sy = 500 / upem, 1240 / (ascent - descent)
        dx, dy = 0, -260 - descent * sy
        if code in (0xE0B0, 0xE0B1, 0xE0B2, 0xE0B3, 0xE0D6, 0xE0D7):
            right = code in (0xE0B2, 0xE0B3, 0xE0D7)
            sx = 475 / (upem - glyph.xMin if right else glyph.xMax)
            dx = 500 - upem * sx if right else 0
    else:
        # A square icon fills one column. Tall icons can reach cap height.
        width = glyph.xMax - glyph.xMin
        height = glyph.yMax - glyph.yMin
        sx = sy = min(500 / width, 690 / height)
        dx = 250 - (glyph.xMax + glyph.xMin) * sx / 2
        dy = 345 - (glyph.yMax + glyph.yMin) * sy / 2
    glyph.coordinates = GlyphCoordinates(
        (round(x * sx + dx), round(y * sy + dy)) for x, y in glyph.coordinates
    )
    glyph.recalcBounds(None)


def add_symbols(font, weight):
    with ZipFile(SOURCES / "NerdFontsSymbolsOnly.zip") as archive:
        data = archive.read("SymbolsNerdFontMono-Regular.ttf")
    icons = TTFont(BytesIO(data), recalcTimestamp=False)
    upem = icons["head"].unitsPerEm
    hhea = icons["hhea"]
    codes = dict(font.getBestCmap())
    glyphs, metrics = font["glyf"], font["hmtx"]
    for code, source in sorted(icons.getBestCmap().items()):
        if code in codes:
            continue  # Keep the Code master's existing arrows, checks and prompt characters.
        glyph = icons["glyf"][source]
        _fit_symbol(glyph, code, upem, hhea.ascent, hhea.descent)
        key = f"nf{code:05X}"
        codes[code] = key
        glyphs[key] = glyph
        metrics[key] = (500, getattr(glyph, "xMin", 0))
    finish_cmap(font, codes)
    metadata(font, "Mono NF", weight, western_sources("Mono NF"))
