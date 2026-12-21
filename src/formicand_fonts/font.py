"""Consistent sfnt metadata, screen metrics and portable web output."""

import io
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont, newTable

from . import ROOT, STAMP, STYLES, VERSION, WEST


def subset_font(font, unicodes, *, features=None):
    options = subset.Options()
    options.hinting = False
    options.notdef_outline = True
    options.glyph_names = True
    options.recalc_timestamp = False
    options.name_IDs = ["*"]
    if features is not None:
        options.layout_features = features
    sub = subset.Subsetter(options=options)
    sub.populate(unicodes=unicodes)
    sub.subset(font)
    return font


def to_bytes(f):
    buf = io.BytesIO()
    f.save(buf)
    return buf.getvalue()


def from_bytes(data):
    return TTFont(io.BytesIO(data), recalcTimestamp=False)


def save(font, dest: Path):
    dest.parent.mkdir(exist_ok=True, parents=True)
    font.flavor = "woff2" if dest.suffix == ".woff2" else None
    font.recalcTimestamp = False
    font.save(dest)


def western_sources(face):
    return ["Iosevka"] if face == "Mono" else ["Inter", "NotoSansSC"]


def metadata(f, family, weight, sources):
    """Assign family, unique PostScript name and typographic style on Windows and macOS."""
    desc = "Formicand " + family
    style = STYLES[weight]
    legacy_family = desc if weight == 400 else f"{desc} {style}"
    ps_name = f"{desc.replace(' ', '')}-{style}"
    names = f["name"]
    names.names = [n for n in names.names if n.nameID >= 256]
    rights = []
    for source in sources:
        rights.append(
            (ROOT / "licenses" / f"{source}-OFL.txt").read_text(encoding="utf8").splitlines()[0]
        )
    if "Inter" in sources:
        rights.append("Copyright 2016 The Inter Project Authors (https://github.com/rsms/inter)")
    rights.append("Formicand Fonts contributors. Modified outlines and metrics.")
    # The SC and TC core/extra split changed along with the three base faces.
    changed = family.split()[0] in WEST or family.endswith((" SC", " TC"))
    version, revision = (VERSION, 0.102) if changed else ("0.1.0", 0.100)
    fields = {
        0: "\n".join(dict.fromkeys(rights)),
        1: legacy_family,
        2: "Regular",
        3: f"{version};FMCN;{ps_name}",
        4: f"{desc} {style}",
        5: f"Version {revision:.3f}; Formicand {version}",
        6: ps_name,
        8: "Formicand Fonts",
        9: "Formicand Fonts contributors; upstream credits in accompanying licenses",
        10: f"Horizontal screen type. Derived from {', '.join(sources)}.",
        13: "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
        14: "https://openfontlicense.org/",
        16: desc,
        17: style,
    }
    for key, value in fields.items():
        names.setName(value, key, 3, 1, 0x409)
    for key in ("DSIG", "STAT", "TTFA"):
        if key in f:
            del f[key]
    head = f["head"]
    head.fontRevision = revision
    head.created = head.modified = STAMP
    head.macStyle = 0
    hhea = f["hhea"]
    os = f["OS/2"]
    os.achVendID = "FMCN"
    os.usWeightClass = weight
    os.fsSelection = 0x40 | (0x80 if os.version >= 4 else 0)
    os.fsType = 0
    # Shared visual center at 0.36 em. Keep tall accent stacks in Win metrics.
    hhea.ascent, hhea.descent, hhea.lineGap = 980, -260, 0
    os.sTypoAscender, os.sTypoDescender, os.sTypoLineGap = 980, -260, 0
    os.usWinAscent = max(1050, head.yMax)
    os.usWinDescent = max(300, -head.yMin)
    os.recalcUnicodeRanges(f)
    os.recalcCodePageRanges(f)
    if "gasp" not in f:
        f["gasp"] = newTable("gasp")
        f["gasp"].gaspRange = {65535: 10}
    f.recalcTimestamp = False
