"""Horizontal Chinese masters. Draw simple silhouettes without a radical swap."""

from array import array

from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates

from .drawing import Drawing

REDRAWN = "一二三十工上下土口日目田回中"


def han_glyph(char, weight, *, compact=False):
    """Proportion and corner tension for straight-stroke forms at 14–16 px."""
    d = Drawing()
    v, h = (76, 69) if weight == 400 else (102, 92)
    if compact:
        v += 7
        h += 6
    r = (21 if compact else 17) + (3 if weight == 600 else 0)

    def bar(x0, x1, y):
        d.box(x0, y - h / 2, x1, y + h / 2, r)

    def stem(x, y0, y1):
        d.box(x - v / 2, y0, x + v / 2, y1, r)

    def frame(left, right, bottom, top, foot):
        # Squared feet distinguish the CJK frame from a mathematical box.
        d.polygon(
            [
                (left, bottom - foot),
                (left, top),
                (right, top),
                (right, bottom - foot + 3),
                (right - v, bottom - foot + 3),
                (right - v, bottom),
                (left + v, bottom),
                (left + v, bottom - foot),
            ],
            r,
        )
        d.box(left + v, bottom + h, right - v, top - h, 12, counter=True)

    if char == "一":
        bar(59, 941, 386)
    elif char == "二":
        bar(149, 851, 682)
        bar(67, 933, 85)
    elif char == "三":
        bar(125, 875, 703)
        bar(189, 811, 379)
        bar(77, 923, 37)
    elif char == "十":
        bar(67, 933, 427)
        stem(500, -60, 821)
    elif char == "工":
        bar(112, 888, 682)
        stem(500, 58, 681)
        bar(64, 936, 43)
    elif char == "上":
        stem(461, 18, 812)
        bar(462, 862, 474)
        bar(67, 933, 14)
    elif char == "下":
        bar(67, 933, 716)
        stem(464, -59, 716)
        d.polygon([(530, 460), (574, 513), (835, 337), (789, 276)], r)
    elif char == "土":
        stem(500, 16, 820)
        bar(121, 879, 481)
        bar(69, 931, 12)
    elif char == "中":
        frame(108, 892, 254, 652, 54)
        stem(500, -62, 824)
    elif char == "回":
        frame(93, 907, 13, 786, 74)
        d.box(299, 195, 701, 594, 24)
        d.box(299 + v, 195 + h, 701 - v, 594 - h, 11, counter=True)
    else:
        left, bottom, top, foot = {
            "口": (132, 39, 726, 75),
            "日": (176, 10, 765, 61),
            "目": (177, 6, 781, 61),
            "田": (110, 3, 761, 62),
        }[char]
        frame(left, 1000 - left, bottom, top, foot)
        count = {"口": 1, "日": 2, "目": 3, "田": 2}[char]
        for i in range(1, count):
            bar(
                left + v * 0.55,
                1000 - left - v * 0.55,
                bottom + h / 2 + (top - bottom - h) * i / count,
            )
        if char == "田":
            stem(500, bottom + h / 2, top - h / 2)
    return d.finish()


def soften(g, radius):
    """Replace exposed right angles with short tangent arcs, leave curves intact.

    A square bend needs 46 units on both sides. This excludes small counters
    and the tips of diagonal strokes. Set the overlap flag on the first point
    only, since expansion can change the contour's first point.
    """
    if g.numberOfContours < 1:
        return
    old = g.coordinates
    flags = g.flags
    ends = []
    pts = GlyphCoordinates()
    tags = array("B")
    start = 0
    for end in g.endPtsOfContours:
        for i in range(start, end + 1):
            x, y = old[i]
            a, b = (end if i == start else i - 1), (start if i == end else i + 1)
            if flags[i] & flags[a] & flags[b] & 1:
                ax, ay = old[a]
                bx, by = old[b]
                if (
                    ((ax == x and by == y) or (ay == y and bx == x))
                    and abs(x - ax) + abs(y - ay) >= 46
                    and abs(bx - x) + abs(by - y) >= 46
                    and (x - ax) * (by - y) - (y - ay) * (bx - x) < 0
                ):
                    pts.append(
                        (x + radius * ((ax > x) - (ax < x)), y + radius * ((ay > y) - (ay < y)))
                    )
                    pts.append((x, y))
                    pts.append(
                        (x + radius * ((bx > x) - (bx < x)), y + radius * ((by > y) - (by < y)))
                    )
                    tags.extend([1, 0, 1])
                    continue
            pts.append((x, y))
            tags.append(flags[i] & 1)
        ends.append(len(pts) - 1)
        start = end + 1
    tags[0] |= flags[0] & 0x40
    g.coordinates = pts
    g.flags = tags
    g.endPtsOfContours = ends
