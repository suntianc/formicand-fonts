"""Build horizontal, installable Latin + regional CJK static families."""

from pathlib import Path

from fontTools.ttLib import TTFont

from . import CACHE, STYLES
from .font import finish_cmap, metadata, save, western_sources


def installable_job(item):
    (region, weight, face), target = item
    out = Path(target) / "desktop"
    stem = "Formicand" + face.replace(" ", "")
    name = f"{stem}-{STYLES[weight]}.ttf"
    f = TTFont(out / "Latin" / name, recalcTimestamp=False)
    script = "UI" if face == "Sans" and region in {"SC", "TC", "HK"} else "Han"
    han = TTFont(CACHE / f"Formicand{script}{region}-{STYLES[weight]}.ttf", recalcTimestamp=False)
    grid = (
        TTFont(CACHE / f"FormicandGrid-{STYLES[weight]}.ttf", recalcTimestamp=False)
        if face.startswith("Mono")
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
            if grid and pair[0] not in {0, 500, 1000}:
                raise ValueError(f"Grid entry missing: U+{code:04X}")
        if g.isComposite():
            raise ValueError(f"Unresolved component: {region} {n}")
        glyphs[key] = g
        f["hmtx"][key] = pair
        codes[code] = key
    finish_cmap(f, codes)
    metadata(
        f,
        f"{face} {region}",
        weight,
        list(dict.fromkeys([*western_sources(face), "NotoSans" + region])),
    )
    os = f["OS/2"]
    os.usWinAscent = max(os.usWinAscent, han["head"].yMax)
    os.usWinDescent = max(os.usWinDescent, -han["head"].yMin)
    save(f, out / region / f"{stem}{region}-{STYLES[weight]}.ttf")
    print(region, face, weight, len(codes), flush=True)
