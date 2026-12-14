"""A separate grid for Hangul and nonstandard-width CJK forms in Mono only."""

from copy import deepcopy
from unicodedata import east_asian_width

from fontTools.fontBuilder import FontBuilder
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates

from . import CACHE, STYLES
from .font import metadata, save


def grid_job(item):
    weight, target = item
    source = TTFont(CACHE / f"FormicandHanKR-{STYLES[weight]}.ttf", recalcTimestamp=False)
    glyphs = {".notdef": source["glyf"][".notdef"]}
    advances = {".notdef": source["hmtx"][".notdef"]}
    cmap = {}
    for cp, n in source.getBestCmap().items():
        original = source["hmtx"][n][0]
        if original in {0, 500, 1000}:
            continue
        if cp in {0x302E, 0x302F}:  # Korean combining tone dots
            width = 0
        elif east_asian_width(chr(cp)) == "H":
            width = 500
        else:
            width = 1000
        # Some half-width forms alias the same glyph as the full-width
        # jamo. Use independent outlines to avoid changing their full-width peer.
        k = f"fixed{cp:05X}"
        g = deepcopy(source["glyf"][n])
        scale = 500 / original if width == 500 else 1
        shift = -original if width == 0 else (width - original * scale) / 2
        if g.numberOfContours > 0:
            g.coordinates = GlyphCoordinates(
                (round(x * scale + shift), y) for x, y in g.coordinates
            )
            g.recalcBounds(None)
        cmap[cp] = k
        glyphs[k] = g
        advances[k] = (width, getattr(g, "xMin", 0))
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(list(glyphs))
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(advances)
    fb.setupHorizontalHeader(ascent=980, descent=-260)
    fb.setupNameTable({"familyName": "Formicand Grid", "styleName": STYLES[weight]})
    fb.setupOS2(
        sTypoAscender=980,
        sTypoDescender=-260,
        usWinAscent=1050,
        usWinDescent=300,
        sxHeight=520,
        sCapHeight=735,
    )
    fb.setupPost(isFixedPitch=1)
    metadata(fb.font, "Grid", weight, ["NotoSansKR"])
    stem = f"FormicandGrid-{STYLES[weight]}"
    save(fb.font, CACHE / (stem + ".ttf"))
    save(fb.font, target / "web" / "extra" / (stem + ".woff2"))
