"""Freeze the upstream variable fonts at optical weights used for upright text."""

from io import BytesIO
from zipfile import ZipFile

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import OverlapMode, instantiateVariableFont

from . import CACHE, SOURCES, STYLES
from .sources import sha


def instance(name, weight, *, compact=False):
    # For the same apparent darkness on screen, use lighter CJK emphasis and
    # a slightly heavier mono. Code and NF share the same contextual alternates.
    if name in ("Mono", "Mono Code"):
        master = "IosevkaFixed" if name == "Mono" else "IosevkaTerm"
        with ZipFile(SOURCES / f"{master}.zip") as z:
            return TTFont(BytesIO(z.read(f"{master}-{STYLES[weight]}.ttf")), recalcTimestamp=False)
    if name == "Text":
        font, axes = "Inter", {"opsz": 14, "wght": {400: 402, 600: 570}[weight]}
    elif name == "Sans":
        font, axes = "Inter", {"opsz": 18, "wght": {400: 427, 600: 600}[weight]}
    else:
        axis = {400: 438, 600: 594} if compact else {400: 398, 600: 555}
        font, axes = f"NotoSans{name}", {"wght": axis[weight]}
    source = SOURCES / (font + ".ttf")
    CACHE.mkdir(parents=True, exist_ok=True)
    spec = "-".join(f"{tag}{val}" for tag, val in axes.items())
    path = CACHE / f"{font}-{sha(source)[:16]}-{spec}.ttf"
    if not path.exists():
        raw = TTFont(source, recalcTimestamp=False)
        instantiateVariableFont(raw, axes, inplace=True, overlap=OverlapMode.KEEP_AND_SET_FLAGS)
        tmp = path.with_suffix(".tmp")
        raw.save(tmp)
        tmp.replace(path)
    return TTFont(path, recalcTimestamp=False)
