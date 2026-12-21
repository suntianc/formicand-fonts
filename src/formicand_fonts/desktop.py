"""Build horizontal, installable Latin + regional CJK static families."""

from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable

from . import CACHE, STYLES
from .font import metadata, save, western_sources


def installable_job(item):
    (region, weight, face), target = item
    out = Path(target) / "desktop"
    name = f"Formicand{face}-{STYLES[weight]}.ttf"
    f = TTFont(out / "Latin" / name, recalcTimestamp=False)
    script = "UI" if face == "Sans" and region in {"SC", "TC", "HK"} else "Han"
    han = TTFont(CACHE / f"Formicand{script}{region}-{STYLES[weight]}.ttf", recalcTimestamp=False)
    grid = (
        TTFont(CACHE / f"FormicandGrid-{STYLES[weight]}.ttf", recalcTimestamp=False)
        if face == "Mono"
        else None
    )
    aligned = grid.getBestCmap() if grid else {}
    glyphs = f["glyf"]
    incoming = han["glyf"]
    codes = dict(f.getBestCmap())
    assert f["head"].unitsPerEm == han["head"].unitsPerEm == 1000
    for code, n in sorted(han.getBestCmap().items()):
        if code in codes:
            raise ValueError(f"Duplicate character: {code:x}")
        key = f"fc{code:05X}"
        # The locked region sources contain only simple quadratic glyphs.
        if code in aligned:
            n = aligned[code]
            g = grid["glyf"].glyphs[n]
            pair = grid["hmtx"][n]
        else:
            g = incoming.glyphs[n]
            pair = han["hmtx"][n]
            if face == "Mono" and pair[0] not in {0, 500, 1000}:
                raise ValueError(f"Grid entry missing: U+{code:04X}")
        if g.isComposite():
            raise ValueError(f"Unresolved component: {region} {n}")
        glyphs[key] = g
        f["hmtx"][key] = pair
        codes[code] = key
    f.setGlyphOrder(glyphs.glyphOrder)
    f["maxp"].numGlyphs = len(glyphs.glyphOrder)
    cmaps = []
    for form, pid, eid in [(4, 0, 3), (4, 3, 1), (12, 0, 4), (12, 3, 10)]:
        table = CmapSubtable.newSubtable(form)
        table.platformID, table.platEncID, table.language = pid, eid, 0
        table.cmap = {c: n for c, n in codes.items() if form == 12 or c < 0xFFFF}
        cmaps.append(table)
    f["cmap"].tables = cmaps
    metadata(
        f,
        f"{face} {region}",
        weight,
        list(dict.fromkeys([*western_sources(face), "NotoSans" + region])),
    )
    os = f["OS/2"]
    os.usWinAscent = max(os.usWinAscent, han["head"].yMax)
    os.usWinDescent = max(os.usWinDescent, -han["head"].yMin)
    save(f, out / region / f"Formicand{face}{region}-{STYLES[weight]}.ttf")
    print(region, face, weight, len(codes), flush=True)
