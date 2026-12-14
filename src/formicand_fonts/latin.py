"""Original control drawings on a 1000-unit grid shared with the Han faces."""

from copy import deepcopy
from unicodedata import normalize

from . import mono
from .drawing import Drawing

REDRAWN = "01247FIl.:=+_-[]"


def draw(char, face, weight, width):
    mono = face == "Mono"
    sans = face == "Sans"
    bold = weight == 600
    # Match each base's vertical stem and soften small inside joints independently.
    t = (
        (102 if bold else 78)
        if mono
        else ((127 if bold else 96) if sans else (119 if bold else 90))
    )
    h = round(t * 0.87)
    cap = 735 if mono else 728
    cx = width / 2
    r = 13 if mono else 21 if sans else 14
    d = Drawing()
    if char == "0":
        half = width / 2 - (52 if mono else 58) + (5 if bold else 0)
        d.oval(cx, cap / 2, half, cap / 2 + 9, flat=156 if mono else 79)
        d.oval(cx, cap / 2, half - t, cap / 2 + 9 - h, flat=148 if mono else 78, counter=True)
        if mono:
            d.oval(cx, cap / 2, 49 if bold else 43, 76 if bold else 67, flat=17)
    elif char == "1":
        x = cx + (14 if mono else 31)
        lft, rt = x - t / 2, x + t / 2
        foot = min(cx - 33, 167 if mono else 171)
        d.polygon(
            [
                (lft, h),
                (lft, cap - h - 12),
                (cx - foot + 2, cap - h - 104),
                (cx - foot + 2, cap - 98),
                (lft + 3, cap),
                (rt, cap),
                (rt, h),
                (cx + foot, h),
                (cx + foot, 0),
                (cx - foot, 0),
                (cx - foot, h),
            ],
            r * 0.65,
        )
    elif char == "2":
        half = min(202 if mono else 250, cx - 46)
        left, right = cx - half, cx + half
        mid = cap - 217
        # One S sweep from a flat terminal to the diagonal, with a small overshoot.
        p = d.pen
        p.moveTo((left, 0))
        p.lineTo((left, h))
        p.lineTo((right - t - 72, 325))
        p.qCurveTo((right - t, 399), (right - t, mid))
        p.qCurveTo((right - t, cap + 9 - h), (cx, cap + 9 - h))
        p.qCurveTo((left + t, cap + 9 - h), (left + t, mid - 3))
        p.lineTo((left + 4, mid - 3))
        p.qCurveTo((left + 4, cap + 9), (cx, cap + 9))
        p.qCurveTo((right, cap + 9), (right, mid))
        p.qCurveTo((right, mid - 122), (right - 105, mid - 217))
        p.lineTo((left + t + 24, h))
        p.lineTo((right - 9, h))
        p.qCurveTo((right, h), (right, h - 9))
        p.lineTo((right, 9))
        p.qCurveTo((right, 0), (right - 9, 0))
        p.closePath()
    elif char == "4":
        left, right = (32, 468) if mono else (cx - 276, cx + 276)
        x = right - (101 if mono else 139)
        d.polygon(
            [
                (left, 153),
                (left, 153 + h),
                (x - t * 0.95, cap),
                (x + 10, cap),
                (left + t + 1, 153 + h),
                (x - t / 2, 153 + h),
                (x - t / 2, 479),
                (x + t / 2, 479),
                (x + t / 2, 153 + h),
                (right, 153 + h),
                (right, 153),
                (x + t / 2, 153),
                (x + t / 2, 0),
                (x - t / 2, 0),
                (x - t / 2, 153),
            ],
            r * 0.48,
        )
    elif char == "7":
        u = min(cx - 42, 237)
        d.polygon(
            [
                (cx - u, cap - h),
                (cx - u, cap),
                (cx + u, cap),
                (cx + u, cap - h + 7),
                (cx - (47 if mono else 73) + t / 2, 0),
                (cx - (47 if mono else 73) - t / 2, 0),
                (cx + u - t - 6, cap - h),
            ],
            r * 0.67,
        )
    elif char == "F":
        lx = 72
        end = width - 35
        mid = cap * 0.439
        low = end - (44 if mono else 61)
        d.polygon(
            [
                (lx, 0),
                (lx, cap),
                (end, cap),
                (end, cap - h),
                (lx + t, cap - h),
                (lx + t, mid + h),
                (low, mid + h),
                (low, mid),
                (lx + t, mid),
                (lx + t, 0),
            ],
            r,
        )
    elif char == "I":
        a, b = cx - t / 2, cx + t / 2
        l, rgt = (75, 425) if mono else (45, width - 45)
        d.polygon(
            [
                (l, cap),
                (rgt, cap),
                (rgt, cap - h),
                (b, cap - h),
                (b, h),
                (rgt, h),
                (rgt, 0),
                (l, 0),
                (l, h),
                (a, h),
                (a, cap - h),
                (l, cap - h),
            ],
            r * 0.69,
        )
    elif char == "l":
        a = 72
        end = width - 31
        p = d.pen
        p.moveTo((a + 8, cap))
        p.lineTo((a + t - 10, cap))
        p.qCurveTo((a + t, cap), (a + t, cap - 10))
        p.lineTo((a + t, 169))
        p.qCurveTo((a + t, h), (a + t + 83, h))
        p.lineTo((end, h))
        p.lineTo((end, 0))
        p.lineTo((a + 152, 0))
        p.qCurveTo((a, 0), (a, 158))
        p.lineTo((a, cap - 8))
        p.qCurveTo((a, cap), (a + 8, cap))
        p.closePath()
    elif char in ".:":
        size = (63 if mono else 62) + (12 if bold else 0)
        centers = ([111, 421] if mono else [70, 473]) if char == ":" else [size - 7]
        for y in centers:
            d.oval(cx, y, size, size)
    elif char in "=+-_":
        half = min(cx - 46, 202 if mono else 232)
        mid = 344 if mono else 304
        thin = h * 0.93
        if char == "=":
            for y in (mid - 86, mid + 86):
                d.box(cx - half, y - thin / 2, cx + half, y + thin / 2, r * 0.6)
        elif char == "+":
            l, c2 = cx - thin / 2, cx + thin / 2
            a, b = mid - thin / 2, mid + thin / 2
            d.polygon(
                [
                    (cx - half, b),
                    (l, b),
                    (l, mid + half),
                    (c2, mid + half),
                    (c2, b),
                    (cx + half, b),
                    (cx + half, a),
                    (c2, a),
                    (c2, mid - half),
                    (l, mid - half),
                    (l, a),
                    (cx - half, a),
                ],
                r * 0.55,
            )
        elif char == "-":
            if mono:
                mid = 284
            half = min(161, cx - 36)
            d.box(cx - half, mid - thin / 2, cx + half, mid + thin / 2, r * 0.75)
        else:
            d.box(0, -163, width, -163 + thin * 0.93, 0)
    elif char in "[]":
        x = 145 if mono else 83
        bar_t = h * 0.91
        a, b = -158, 813
        end = 384 if mono else width - 29
        pts = [
            (x, b),
            (end, b),
            (end, b - bar_t),
            (x + bar_t, b - bar_t),
            (x + bar_t, a + bar_t),
            (end, a + bar_t),
            (end, a),
            (x, a),
        ]
        d.polygon([(width - u, v) for u, v in pts] if char == "]" else pts, r * 0.52)
    else:
        raise KeyError(char)
    return d.finish()


def accents(font, weight):
    """Keep cap accents centred and prevent spacing collisions in compound glyphs."""
    glyf = font["glyf"]
    metrics = font["hmtx"]
    source_order = list(font.getGlyphOrder())
    mapping = font.getBestCmap()
    chars = {n: chr(cp) for cp, n in mapping.items()}
    shift = {}
    for ch in "Il1":
        n = mapping[ord(ch)]
        new_width = advance(ch, weight)
        old_width = metrics[n][0]
        offset = round((new_width - old_width) * 0.5) if ch == "I" else 0
        narrow = n + ".original"
        glyf[narrow] = deepcopy(glyf[n])
        metrics[narrow] = metrics[n]
        shift[n] = offset
        for key in source_order:
            g = glyf[key]
            if not g.isComposite() or n not in g.getComponentNames(glyf):
                continue
            letter = chars.get(key, "")
            if ch in "Il" and letter and (normalize("NFD", letter)[0] == ch or letter in "łĿŀƚ"):
                metrics[key] = (metrics[key][0] + new_width - old_width, metrics[key][1])
                for part in g.components:
                    if part.glyphName != n:
                        part.x += offset
                shift[key] = offset
            else:
                # Circled numerals, roman numerals and non-Latin letters have
                # independent composition and positioning. Keep those proportions.
                for part in g.components:
                    if part.glyphName == n:
                        part.glyphName = narrow
    font.setGlyphOrder(glyf.glyphOrder)
    font["maxp"].numGlyphs = len(glyf.glyphOrder)
    # GPOS anchors are often interned, so detach them before moving a base.
    for lookup in font["GPOS"].table.LookupList.Lookup:
        for sub in lookup.SubTable:
            if not hasattr(sub, "BaseCoverage"):
                continue
            for i, key in enumerate(sub.BaseCoverage.glyphs):
                if not shift.get(key):
                    continue
                records = sub.BaseArray.BaseRecord
                records[i] = deepcopy(records[i])
                for anchor in records[i].BaseAnchor:
                    if anchor:
                        anchor.XCoordinate += shift[key]
    return shift


def advance(ch, weight):
    return {
        "l": 338 if weight == 600 else 320,
        "I": 376 if weight == 600 else 354,
        "1": 461 if weight == 600 else 455,
    }[ch]


def redraw(font, face, weight):
    cmap = font.getBestCmap()
    metrics = font["hmtx"]
    edited = accents(font, weight) if face != "Mono" else {}
    alternates = mono.REDRAWN if face == "Mono" else ""
    for ch in dict.fromkeys(REDRAWN + alternates):
        name = cmap[ord(ch)]
        for key in (name, name + ".tf"):
            if key not in metrics.metrics:
                continue
            w = metrics[key][0]
            if face != "Mono" and name == key and ch in "Il1":
                w = advance(ch, weight)
            glyph = mono.draw_letter(ch, weight) if ch in alternates else draw(ch, face, weight, w)
            font["glyf"][key] = glyph
            metrics[key] = w, glyph.xMin
    if face == "Mono":
        mono.refine_mono(font, weight)
    for key in edited:
        g = font["glyf"][key]
        g.recalcBounds(font["glyf"])
        metrics[key] = metrics[key][0], g.xMin
