"""Inline circles shared by the web bases and the regional desktop families."""

from fontTools.pens.filterPen import DecomposingFilterPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen

from .instances import instance

DINGBATS = range(0x2776, 0x2794)  # ❶–❿, ➀–➉, ➊–➓
CIRCLES = (
    *range(0x2295, 0x229A),  # ⊕ through ⊙
    *range(0x2460, 0x2474),  # ① through ⑳
    *range(0x24B6, 0x2500),  # Latin letters, zero, negative and double circles
    0x25EF,  # ◯
    *DINGBATS,
)


def _fit_ligatures(font, new_ring):
    # Inter also uses ◯ as a component in unencoded ligatures like ! + U+20DD.
    # Flatten those before replacing the ring so their centres move with it.
    cmap = font.getBestCmap()
    ring = cmap[0x25EF]
    replaced = {cmap[cp] for cp in CIRCLES if cp in cmap}
    glyf = font["glyf"]
    old = glyf[ring]
    scale = (new_ring.xMax - new_ring.xMin) / (old.xMax - old.xMin)
    dx = new_ring.xMin - old.xMin * scale
    dy = new_ring.yMin - old.yMin * scale
    outlines = font.getGlyphSet()
    for key in font.getGlyphOrder():
        g = glyf[key]
        if key in replaced or not g.isComposite() or ring not in g.getComponentNames(glyf):
            continue
        pen = TTGlyphPen(None)
        scaled = TransformPen(pen, (scale, 0, 0, scale, dx, dy))
        outlines[key].draw(DecomposingFilterPen(scaled, outlines))
        fitted = glyf[key] = pen.glyph()
        fitted.recalcBounds(glyf)
        font["hmtx"][key] = (1000, fitted.xMin)


def install_circles(font, face, weight):
    # The five locked Noto CJK masters share these horizontal outlines. Use
    # the same weight as the surrounding Han, even in the standalone Latin TTF.
    source = instance("SC", weight, compact=face == "Sans")
    src = source.getBestCmap()
    cmap = font.getBestCmap()
    glyf = font["glyf"]
    _fit_ligatures(font, source["glyf"][src[0x25EF]])
    for cp in CIRCLES:
        # Keep existing glyph IDs for Inter's ccmp substitutions (e.g. 1 + ⃝).
        key = cmap.get(cp, f"fc{cp:05X}")
        name = src[cp]
        g = source["glyf"][name]
        if g.numberOfContours <= 0 or source["hmtx"][name][0] != 1000:
            raise ValueError(f"Expected a simple, full-width circle at U+{cp:04X}")
        g.removeHinting()
        glyf[key] = g
        font["hmtx"][key] = source["hmtx"][name]
        for table in font["cmap"].tables:
            if table.isUnicode():
                table.cmap[cp] = key
    font.setGlyphOrder(glyf.glyphOrder)
    font["maxp"].numGlyphs = len(glyf.glyphOrder)
    font["OS/2"].recalcUnicodeRanges(font)
