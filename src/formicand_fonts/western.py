"""Text, interface and fixed Latin faces with optional tabular figures."""

from pathlib import Path

from fontTools.ttLib.scaleUpem import scale_upem
from ttfautohint import ttfautohint

from . import STAMP, STYLES
from .circles import DINGBATS, install_circles
from .font import from_bytes, metadata, save, subset_font, to_bytes, western_sources
from .instances import instance
from .latin import redraw
from .terminal import add_symbols


def western_job(item):
    (face, weight), target = item
    target = Path(target)
    f = instance(face, weight)
    is_mono = face.startswith("Mono")
    code = face == "Mono Code"
    # Keep Greek, Cyrillic, Vietnamese marks, maths and box drawing; avoid
    # pulling the original fixed family's stylistic sets or emoji into the core.
    codes = {
        c
        for c in f.getBestCmap()
        if c <= 0x25FF
        or (is_mono and c in DINGBATS)
        or (code and (0x2600 <= c <= 0x27BF or 0x2B00 <= c <= 0x2BFF))
        or 0x27C0 <= c <= 0x292F
        or 0xA640 <= c <= 0xA69F
        or 0xA720 <= c <= 0xA7FF
        or 0xFB00 <= c <= 0xFB06
        or c in {0x2713, 0x2717, 0x27F5, 0x27F6, 0x27F7, 0xFFFD}
    }
    features = ["mark", "mkmk", "ccmp", "locl", "curs", "rlig"]
    if code:
        features.append("calt")
    if not is_mono:
        features += ["kern", "tnum", "pnum", "frac", "numr", "dnom", "sups", "subs"]
    subset_font(f, codes, features=features)
    if f["head"].unitsPerEm != 1000:
        scale_upem(f, 1000)
    redraw(f, "Mono" if is_mono else face, weight)
    f["post"].isFixedPitch = int(is_mono)
    metadata(f, face, weight, western_sources(face))
    # Hint only the Latin masters. Preserve the source marks/anchors and let
    # the platform render CJK contours without Latin hint instructions.
    hinted = ttfautohint(
        in_buffer=to_bytes(f),
        windows_compatibility=True,
        # Scale unclassified symbols without creating unsupported hint references
        # in fractions, accents and their shared components.
        fallback_scaling=True,
        hinting_range_max=36,
        increase_x_height=0,
        no_info=True,
        epoch=STAMP - 2082844800,
    )
    f = from_bytes(hinted)
    if not is_mono:
        install_circles(f, face, weight)
    # Hinting can repeat a point flag that has OVERLAP_SIMPLE set. Only point
    # zero may carry that bit. Re-encode the raw glyf flags for strict decoders.
    glyf = f["glyf"]
    for key in f.getGlyphOrder():
        g = glyf[key]
        if g.numberOfContours > 0:
            for i in range(1, len(g.flags)):
                if g.flags[i] & 0x40:
                    g.flags[0] |= 0x40
                    g.flags[i] &= ~0x40
    f["head"].modified = STAMP

    def write(family):
        name = "Formicand" + family.replace(" ", "") + "-" + STYLES[weight]
        save(f, target / "desktop" / "Latin" / (name + ".ttf"))
        save(f, target / "web" / ("terminal" if code else "core") / (name + ".woff2"))
        print(f"{name}   {len(f.getBestCmap())} characters", flush=True)

    write(face)
    if code:
        add_symbols(f, weight)
        write("Mono NF")
