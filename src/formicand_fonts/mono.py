"""Screen proportions for Formicand Mono. No changes to the half-em grid."""

from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.ttLib.tables.otTables import Anchor
from fontTools.ttLib.ttVisitor import TTVisitor

from .drawing import Drawing

# Work in the fixed master's 735/520 coordinates before the optical pass.
HEIGHT = 0.94
REDRAWN = "ılectrfOo/\\"


class _AnchorHeight(TTVisitor):
    def __init__(self):
        self.visited = set()


@_AnchorHeight.register(Anchor)
def visit(visitor, anchor):
    # The same mark anchor can be referenced by many base records.
    if id(anchor) not in visitor.visited:
        anchor.YCoordinate = round(anchor.YCoordinate * HEIGHT)
        visitor.visited.add(id(anchor))
    return False


def draw_letter(ch, weight):
    """Open exits and less rigid shoulders on common code letters."""
    d = Drawing()
    p = d.pen
    bold = weight == 600
    stem = 100 if bold else 78
    bar = 92 if bold else 72
    if ch == "ı":
        # The source builds i, í, ï, … by placing a mark on this stem.
        left = 255 - stem // 2
        right = left + stem
        d.polygon(
            [
                (85, 0),
                (85, bar),
                (left, bar),
                (left, 520 - bar),
                (99, 520 - bar),
                (99, 520),
                (right, 520),
                (right, bar),
                (412, bar),
                (412, 0),
            ],
            11,
        )
    elif ch == "l":
        x = 177 - (10 if bold else 0)
        p.moveTo((85, 735))
        p.lineTo((x + stem, 735))
        p.lineTo((x + stem, 185))
        p.qCurveTo((x + stem, bar - 5), (354, bar - 5))
        p.qCurveTo((386, bar - 5), (420, bar + 7))
        p.lineTo((432, 6))
        p.qCurveTo((396, -8), (345, -8))
        p.qCurveTo((x, -8), (x, 178))
        p.lineTo((x, 735 - bar))
        p.lineTo((85, 735 - bar))
        p.closePath()
    elif ch in "ec":
        # Curved shoulder, consistent overshoot with o. The diagonally cut
        # terminal leaves the opening visible at small text sizes.
        left = 51 if bold else 55
        inside = left + stem
        p.moveTo((425, 47))
        p.qCurveTo((363, -8), (257, -8))
        p.qCurveTo((left, -8), (left, 238))
        p.lineTo((left, 282))
        p.qCurveTo((left, 528), (252, 528))
        if ch == "c":
            p.qCurveTo((353, 528), (430, 469))
            p.lineTo((441 - bar * 0.75, 465 - bar * 0.77))
            p.qCurveTo((330, 528 - bar), (258, 528 - bar))
            p.qCurveTo((inside, 528 - bar), (inside, 283))
            p.lineTo((inside, 237))
        else:
            right = 500 - left
            p.qCurveTo((right, 528), (right, 292))
            p.lineTo((right, 232))
            p.lineTo((inside, 232))
        p.qCurveTo((inside, bar - 8), (263, bar - 8))
        p.qCurveTo((336, bar - 8), (387, 42 + 0.84 * bar))
        p.closePath()
        if ch == "e":
            mid = 226 + bar
            p.moveTo((inside, mid))
            p.lineTo((right - stem, mid))
            p.qCurveTo((right - stem, 532 - bar), (252, 532 - bar))
            p.qCurveTo((inside, 532 - bar), (inside, mid))
            p.closePath()
    elif ch == "t":
        x = 173 - (10 if bold else 0)
        p.moveTo((x, 520))
        p.lineTo((x, 680))
        p.lineTo((x + stem, 680))
        p.lineTo((x + stem, 520))
        p.lineTo((425, 520))
        p.lineTo((425, 520 - bar))
        p.lineTo((x + stem, 520 - bar))
        p.lineTo((x + stem, 178))
        p.qCurveTo((x + stem, bar - 4), (351, bar - 4))
        p.qCurveTo((390, bar - 4), (428, bar + 11))
        p.lineTo((441, 9))
        p.qCurveTo((404, -8), (339, -8))
        p.qCurveTo((x, -8), (x, 172))
        p.lineTo((x, 520 - bar))
        p.lineTo((58, 520 - bar))
        p.lineTo((58, 520))
        p.closePath()
    elif ch == "r":
        x = 99 - (7 if bold else 0)
        p.moveTo((x, 0))
        p.lineTo((x, 520))
        p.lineTo((x + stem - 7, 520))
        p.lineTo((x + stem, 406))
        p.qCurveTo((225, 528), (359, 528))
        p.qCurveTo((413, 528), (450, 511))
        p.lineTo((434, 505 - bar))
        p.qCurveTo((399, 524 - bar), (353, 524 - bar))
        p.qCurveTo((x + stem, 524 - bar), (x + stem, 240))
        p.lineTo((x + stem, 0))
        p.closePath()
    elif ch == "f":
        x = 171 - (6 if bold else 0)
        p.moveTo((x, 0))
        p.lineTo((x, 520 - bar))
        p.lineTo((57, 520 - bar))
        p.lineTo((57, 520))
        p.lineTo((x, 520))
        p.lineTo((x, 546))
        p.qCurveTo((x, 743), (353, 743))
        p.qCurveTo((412, 743), (455, 726))
        p.lineTo((440, 722 - bar))
        p.qCurveTo((402, 741 - bar), (359, 741 - bar))
        p.qCurveTo((x + stem, 741 - bar), (x + stem, 551))
        p.lineTo((x + stem, 520))
        p.lineTo((424, 520))
        p.lineTo((424, 520 - bar))
        p.lineTo((x + stem, 520 - bar))
        p.lineTo((x + stem, 0))
        p.closePath()
    elif ch in "Oo":
        height = 735 if ch == "O" else 520
        half = 198 if bold else 194
        flat = 115 if ch == "O" else 13
        d.oval(250, height / 2, half, height / 2 + 8, flat=flat)
        d.oval(
            250,
            height / 2,
            half - stem,
            height / 2 + 8 - bar,
            flat=flat,
            counter=True,
        )
    elif ch in "/\\":
        slant = 99 if bold else 78
        edge = 58 if bold else 68
        pts = [(edge, -100), (500 - edge - slant, 787), (500 - edge, 787), (edge + slant, -100)]
        d.polygon([(500 - x, y) for x, y in pts] if ch == "\\" else pts, 10)
    else:
        raise KeyError(ch)
    return d.finish()


def refine_mono(font, weight):
    glyphs = font["glyf"]
    cmap = font.getBestCmap()
    metrics = font["hmtx"]
    # Joining rules, box drawing and block elements must reach the cell edges.
    fixed = {key for cp, key in cmap.items() if 0x2300 <= cp <= 0x259F or 0x2800 <= cp < 0x2900}
    # Solid circled digits are simple outlines. Apply the same height pass
    # as the components of ①–⑳ so ❿ and ⓫ stay the same size.
    fixed.difference_update(cmap[cp] for cp in (*range(0x24EB, 0x24F5), 0x24FF))
    # Keep ◯ round and slightly larger than ○ without crossing either cell edge.
    key = cmap[0x25EF]
    circle = glyphs[key]
    scale = 460 / (circle.xMax - circle.xMin)
    center = (circle.yMin + circle.yMax) / 2
    circle.coordinates = GlyphCoordinates(
        (round(250 + (x - 250) * scale), round(center * HEIGHT + (y - center) * scale))
        for x, y in circle.coordinates
    )
    circle.recalcBounds(glyphs)
    metrics[key] = (500, circle.xMin)
    fixed.add(key)
    # Keep the optical centre of each cell at x = 250. Leave wider letters
    # enough space even in runs of bold W, and keep letter advances unchanged.
    width, bearing = (1.045, 24) if weight == 600 else (1.065, 30)
    letters = {key for cp, key in cmap.items() if chr(cp).isalnum()}
    # Term adds fourteen mathematical symbols absent in Fixed. They have
    # neutral Unicode widths but upstream draws them on a two-column canvas.
    long_arrows = {cmap[c] for c in (0x27DD, 0x27DE, *range(0x27F5, 0x2800), 0x2B33) if c in cmap}
    for name in font.getGlyphOrder():
        g = glyphs[name]
        if name in fixed or not g.numberOfContours:
            continue
        if g.isComposite():
            for part in g.components:
                part.y = round(part.y * HEIGHT)
            continue
        advance = metrics[name][0]
        scale = 1
        center = 250
        if name in long_arrows and advance == 1000:
            center, scale, advance = 500, 0.52, 500
        elif name in letters and advance == 500:
            extent = max(250 - g.xMin, g.xMax - 250)
            if 0 < extent < 250 - bearing:
                scale = min(width, (250 - bearing) / extent)
        g.coordinates = GlyphCoordinates(
            (round(250 + (x - center) * scale), round(y * HEIGHT)) for x, y in g.coordinates
        )
        g.recalcBounds(glyphs)
        metrics[name] = (advance, g.xMin)

    # Components may occur after their parent glyph in the source order.
    for name in font.getGlyphOrder():
        g = glyphs[name]
        if g.isComposite():
            g.recalcBounds(glyphs)
            metrics[name] = (metrics[name][0], g.xMin)
    _AnchorHeight().visit(font["GPOS"].table)
    os2 = font["OS/2"]
    os2.sxHeight = round(520 * HEIGHT)
    os2.sCapHeight = round(735 * HEIGHT)
