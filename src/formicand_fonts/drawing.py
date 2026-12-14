"""Small TrueType drawing vocabulary in font coordinates. One em = 1000."""

from math import hypot

from fontTools.pens.ttGlyphPen import TTGlyphPen


class Drawing:
    def __init__(self):
        self.pen = TTGlyphPen(None)

    def polygon(self, pts, radius=0, *, counter=False):
        """A closed run of line segments, with tangent quadratic corner cuts."""
        area = sum(x * v - y * u for (x, y), (u, v) in zip(pts, pts[1:] + pts[:1]))
        if (area > 0) != counter:
            pts = pts[::-1]
        p = self.pen
        for i, (x, y) in enumerate(pts):
            ax, ay = pts[i - 1]
            bx, by = pts[(i + 1) % len(pts)]
            ab, bc = hypot(ax - x, ay - y), hypot(bx - x, by - y)
            r = min(radius, ab * 0.46, bc * 0.46)
            start = (x + (ax - x) * r / ab, y + (ay - y) * r / ab)
            (p.moveTo if i == 0 else p.lineTo)(start)
            if r:
                p.qCurveTo((x, y), (x + (bx - x) * r / bc, y + (by - y) * r / bc))
        p.closePath()

    def box(self, x0, y0, x1, y1, r=0, *, counter=False):
        assert x0 < x1 and y0 < y1
        self.polygon([(x0, y0), (x0, y1), (x1, y1), (x1, y0)], r, counter=counter)

    def oval(self, cx, cy, rx, ry, *, flat=0, counter=False):
        """Optical oval with adjustable straight sides and eight quadratic arcs."""
        k = 0.414213562
        # Two successive off-curve controls per quadrant, with implied midpoint.
        p = self.pen
        side = -1 if counter else 1
        x = rx * side
        r = ry - flat
        top, bot = cy + flat, cy - flat
        p.moveTo((cx, top + r))
        p.qCurveTo((cx + k * x, top + r), (cx + x, top + r * k), (cx + x, top))
        if flat:
            p.lineTo((cx + x, bot))
        p.qCurveTo((cx + x, bot - k * r), (cx + k * x, bot - r), (cx, bot - r))
        p.qCurveTo((cx - k * x, bot - r), (cx - x, bot - k * r), (cx - x, bot))
        if flat:
            p.lineTo((cx - x, top))
        p.qCurveTo((cx - x, top + k * r), (cx - k * x, top + r), (cx, top + r))
        p.closePath()

    def finish(self):
        g = self.pen.glyph()
        g.recalcBounds(None)
        # Some optical joins are deliberately overlapping contours.
        if g.numberOfContours > 1:
            g.flags[0] |= 0x40
        return g
