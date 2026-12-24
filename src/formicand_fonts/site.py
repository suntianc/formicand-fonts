"""Self-contained offline specimen. Glyph paths come from the final installable files."""

import base64
import json
from collections import defaultdict
from shutil import copyfile

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

from . import CACHE, ROOT, SOURCES, STYLES, TERMINAL, VERSION, WEST
from .font import subset_font, to_bytes

GLYPHS = "F0O1lI247a口日目田回中"
SPECIMEN = ROOT / "specimen"
TERMINAL_NAMES = {face.replace(" ", ""): face for face in TERMINAL}


def drawing(font, ch):
    glyphs = font.getGlyphSet()
    key = font.getBestCmap()[ord(ch)]
    pen = SVGPathPen(glyphs, ntos=lambda x: f"{x:g}")
    glyphs[key].draw(pen)
    g = font["glyf"][key]
    coords, ends, flags = g.getCoordinates(font["glyf"])
    contour = []
    start = 0
    for end in ends:
        contour.append(
            [[x, y, flags[i] & 1] for i, (x, y) in enumerate(coords[start : end + 1], start)]
        )
        start = end + 1
    return {
        "path": pen.getCommands(),
        "contours": contour,
        "width": font["hmtx"][key][0],
        "box": [g.xMin, g.yMin, g.xMax, g.yMax],
    }


def shape_data(target):
    data = {}
    for face in WEST:
        for weight, stem in STYLES.items():
            f = TTFont(target / "desktop" / "SC" / f"Formicand{face}SC-{stem}.ttf", lazy=True)
            data[face + str(weight)] = {ch: drawing(f, ch) for ch in GLYPHS}
            f.close()
    return data


def short_version(folder, text):
    """Keep common SC/TC character sets intact. Trim large extended ranges to this proof."""
    requested = {ord(ch) for ch in text if ord(ch) >= 0x1100}
    requested.update(map(ord, "雪直骨令回中口目日一田二三十"))
    assets = {}
    coverage = defaultdict(set)
    for path in sorted(folder.rglob("*.woff2")):
        if path.stem == "InterVariable" or path.parent.name == "terminal":
            continue
        f = TTFont(path, recalcTimestamp=False)
        chars = set(f.getBestCmap())
        if path.parent.name == "extra" and path.name.startswith("Formicand"):
            chars &= requested
            if not chars:
                assets[path] = None
                continue
            # Select the same code points from the built TrueType master.
            # This avoids reconstructing all outlines of a compressed WOFF2.
            master = CACHE / (path.stem + ".ttf")
            if master.is_file():
                f = TTFont(master, recalcTimestamp=False)
                f.flavor = "woff2"
            subset_font(f, chars, features=["ccmp", "locl", "mark", "mkmk"])
            f.flavorData = None
            assets[path] = to_bytes(f)
        part = next((v for v in WEST if path.name.startswith("Formicand" + v + "-")), "shared")
        coverage[part].update(chars)
    # A bit per code point. Mark obvious system fallbacks while typing in the smaller file.
    encoded = {}
    for key, values in coverage.items():
        mask = bytearray(max(values) // 8 + 1)
        for cp in values:
            mask[cp // 8] |= 1 << (cp % 8)
        encoded[key] = base64.b64encode(mask).decode()
    return assets, encoded


def css_for(folder, embedded, overrides=None):
    rules = []
    for file in sorted(folder.rglob("*.woff2")):
        if overrides and file in overrides and overrides[file] is None:
            continue
        stem = file.stem
        ranges = ""
        w = "400" if stem.endswith("-Regular") else "600"
        if stem.startswith("FormicandHan"):
            name = f"FC {stem[12:14]} {file.parent.name}"
        elif stem.startswith("FormicandUI"):
            name = f"FC UI {stem[11:13]} {file.parent.name}"
        elif stem.startswith("FormicandGrid"):
            name = "FC Grid"
            ranges = "unicode-range:U+1100-11FF,U+302E-302F,U+3131-318E,U+31B4-31B7,U+31BB,U+A960-A97C,U+AC00-D7FB,U+FFA0-FFDC;"
        elif file.parent.name == "terminal":
            name = "Formicand " + TERMINAL_NAMES[stem[9:].split("-")[0]]
        elif stem.startswith("Formicand"):
            name = "Formicand " + stem[9:].split("-")[0]
        elif stem.startswith("NotoSans"):
            name = "Native " + stem[8:]
            w = "100 900"
        elif stem == "InterVariable":
            name, w = "Reference", "100 900"
        else:
            raise ValueError(file)
        url = "web/" + file.relative_to(folder).as_posix()
        if embedded:
            data = overrides[file] if overrides and file in overrides else file.read_bytes()
            url = "data:font/woff2;base64," + base64.b64encode(data).decode()
        rules.append(
            f'@font-face{{font-family:"{name}";src:url("{url}") format("woff2");font-weight:{w};font-style:normal;font-display:swap;{ranges}}}'
        )
    return "\n".join(rules)


def specimen(target, *, standalone=True):
    reference = target / "web" / "reference" / "InterVariable.woff2"
    reference.parent.mkdir(exist_ok=True, parents=True)
    copyfile(SOURCES / reference.name, reference)
    (target / "fonts.css").write_text(css_for(target / "web", False) + "\n", encoding="utf8")

    def load(name):
        return (SPECIMEN / name).read_text(encoding="utf8")

    license_set = {(ROOT / "LICENSE").read_text(encoding="utf8"): ["Formicand Fonts · 试字页代码"]}
    for f in sorted((ROOT / "licenses").glob("*-OFL.txt")):
        license_set.setdefault(f.read_text(encoding="utf8"), []).append(f.name[:-8])
    notices = (ROOT / "licenses" / "NerdFonts-NOTICES.txt").read_text(encoding="utf8")
    license_set[notices] = ["Nerd Fonts · Symbols Only"]
    data = {
        "shapes": shape_data(target),
        "choices": GLYPHS,
        "samples": json.loads(load("languages.json")),
        "licenses": [[" · ".join(names), lic] for lic, names in license_set.items()],
    }
    html = load("index.html").replace("/*STYLE*/", load("specimen.css") + "\n" + load("views.css"))
    html = html.replace("/*APP*/", load("app.js")).replace("/*VERSION*/", VERSION)

    def emit(filename, embedded, props, overrides=None):
        payload = json.dumps(props, ensure_ascii=False, separators=(",", ":")).replace(
            "<", "\\u003C"
        )
        page = html.replace("/*DATA*/", payload)
        if overrides:
            page = page.replace(f"v{VERSION} <span>", "Lite <span>").replace(
                f"{VERSION} · 离线试字版",
                f"{VERSION} · 轻量版保留简繁核心和演示字形，字库外的文字由系统补充。",
            )
            page = page.replace("核心和扩展字库均随样张离线提供。", "")
        page = page.replace("/*FACES*/", css_for(target / "web", embedded, overrides))
        (target / filename).write_text(page, encoding="utf8")

    emit("index.html", False, data)
    if standalone:
        emit("Formicand-Fonts.html", True, data)
        smaller, coverage = short_version(target / "web", html + load("languages.json"))
        emit("Formicand-Fonts-Lite.html", True, dict(data, coverage=coverage), smaller)
