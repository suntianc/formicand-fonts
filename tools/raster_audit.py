"""Raster every encoded visible glyph in the final desktop distribution."""

from collections import Counter
from pathlib import Path
from unicodedata import category

import freetype

# Explicitly blank script fillers, Braille pattern blank and invisible operators.
BLANK = {0x115F, 0x1160, 0x2800, 0x3164, 0xFFA0, 0x034F, 0x17B4, 0x17B5, 0xEC03}  # cod-blank


def audit(font):
    face = freetype.Face(str(font))
    face.set_pixel_sizes(0, 16)
    count = 0
    empty = []
    for cp, idx in face.get_chars():
        kind = category(chr(cp))
        if cp in BLANK or (kind[0] in {"C", "Z"} and kind != "Co"):
            continue
        face.load_glyph(idx, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_PEDANTIC)
        count += 1
        bitmap = face.glyph.bitmap
        if not bitmap.rows or not bitmap.width or not any(bitmap.buffer):
            empty.append(cp)
    return count, empty


def main():
    fonts = sorted((Path(__file__).resolve().parents[1] / "dist" / "desktop").glob("*/*.ttf"))
    if not fonts:
        raise FileNotFoundError("Build the desktop fonts first")
    count = 0
    missing = Counter()
    for file in fonts:
        n, empty = audit(file)
        count += n
        missing.update(empty)
    print(f"{len(fonts)} TTF files, {count} encoded glyphs rendered at 16 ppem.")
    if missing:
        for cp, n in missing.most_common(40):
            print(f"No visible pixels: U+{cp:04X} {chr(cp)} ({n} files)")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
