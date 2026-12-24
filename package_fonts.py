"""Build reproducible SC, TC, HK, JP, KR and complete offline zip files."""

import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo

from src.formicand_fonts import CJK, DIST, FAMILIES, ROOT, STYLES, TERMINAL, VERSION
from src.formicand_fonts.sources import sha

PACKAGES = DIST / "packages"


def inputs():
    desktop = sorted((DIST / "desktop").glob("*/*.ttf"))
    web = sorted((DIST / "web").glob("*/*.woff2"))
    expected = {
        DIST
        / "desktop"
        / (region or "Latin")
        / f"Formicand{face.replace(' ', '')}{region}-{style}.ttf"
        for region in ("", *CJK)
        for face in FAMILIES
        for style in STYLES.values()
    }
    if set(desktop) != expected:
        raise ValueError(f"Unexpected or missing desktop files: {set(desktop) ^ expected}")
    if len(web) != 42:
        raise ValueError(f"Expected 42 WOFF2 files, got {len(web)}")
    return desktop, web


def create(label, paths):
    out = PACKAGES / f"Formicand-Fonts-{VERSION}-{label}.zip"
    prefix = out.stem + "/"
    with ZipFile(out.with_suffix(".part"), "w", compression=ZIP_DEFLATED) as z:

        def write(relative, data, compressed=True):
            info = ZipInfo(prefix + relative, (2026, 12, 13, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(
                info,
                data,
                compress_type=ZIP_DEFLATED if compressed else ZIP_STORED,
                compresslevel=6 if compressed else None,
            )

        lines = []
        for file in sorted(paths):
            relative = file.relative_to(DIST if file.is_relative_to(DIST) else ROOT).as_posix()
            write(relative, file.read_bytes(), file.suffix != ".woff2")
            lines.append(f"{sha(file)}  {relative}\n")
        write("SHA256SUMS.txt", "".join(lines).encode())
    with ZipFile(out.with_suffix(".part")) as z:
        damaged = z.testzip()
        if damaged:
            raise ValueError(f"Corrupt entry: {damaged}")
    out.with_suffix(".part").replace(out)
    print(out.name, out.stat().st_size, flush=True)
    return out


def main():
    PACKAGES.mkdir(parents=True, exist_ok=True)
    desktop, web = inputs()
    notices = [
        ROOT / "LICENSE",
        ROOT / "docs" / "INSTALL.md",
        ROOT / "docs" / "PRIORITIES.md",
        ROOT / "docs" / "SOURCES.md",
        ROOT / "sources.lock.json",
        ROOT / "licenses" / "NerdFonts-NOTICES.txt",
        *sorted((ROOT / "licenses").glob("*-OFL.txt")),
    ]
    artifacts = []
    for region in CJK:
        fonts = [p for p in desktop if p.parent.name == region]
        artifacts.append(create(region, notices + fonts))
        for face in TERMINAL:
            stem = face.replace(" ", "")
            pair = [p for p in fonts if p.name.startswith("Formicand" + stem)]
            artifacts.append(create(f"{stem}-{region}", notices + pair))
    artifacts.append(
        create("Full", notices + desktop + web + [DIST / "index.html", DIST / "fonts.css"])
    )
    items = [
        (f if f.parent == PACKAGES else Path("..") / f.name, sha(f))
        for f in [*artifacts, DIST / "Formicand-Fonts.html", DIST / "Formicand-Fonts-Lite.html"]
    ]
    (PACKAGES / "SHA256SUMS.txt").write_text(
        "".join(
            f"{digest}  {p.name if p.is_absolute() else p.as_posix()}\n" for p, digest in items
        ),
        encoding="utf8",
    )
    manifest = {}
    for file in [
        *desktop,
        *web,
        DIST / "Formicand-Fonts.html",
        DIST / "Formicand-Fonts-Lite.html",
        DIST / "fonts.css",
        DIST / "index.html",
        *artifacts,
    ]:
        manifest[file.relative_to(DIST).as_posix()] = {
            "bytes": file.stat().st_size,
            "sha256": sha(file),
        }
    (DIST / "manifest.json").write_text(
        json.dumps({"version": VERSION, "files": manifest}, indent=2) + "\n", encoding="utf8"
    )


if __name__ == "__main__":
    main()
