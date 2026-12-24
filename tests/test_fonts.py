"""Regression checks on final files, independent of the build implementation."""

import json
import unicodedata
import unittest
from itertools import product
from pathlib import Path

import freetype
import uharfbuzz as hb
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dist"
REGIONS = ("SC", "TC", "HK", "JP", "KR")
FACES = ("Sans", "Text", "Mono", "Mono Code", "Mono NF")
STYLES = ("Regular", "SemiBold")
SAMPLES = json.loads((ROOT / "specimen" / "languages.json").read_text(encoding="utf8"))


def files():
    for region, family, style in product(["", *REGIONS], FACES, STYLES):
        stem = "Formicand" + family.replace(" ", "")
        path = OUT / "desktop" / (region or "Latin") / f"{stem}{region}-{style}.ttf"
        yield region, family, style, path


def shape(f, text, **features):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(f, buf, features)
    if any(g.codepoint == 0 for g in buf.glyph_infos):
        raise AssertionError(f"Missing glyph in {text}")
    return [p.x_advance for p in buf.glyph_positions]


class FontTests(unittest.TestCase):
    def test_names_licenses_metrics(self):
        names = set()
        for region, face, style, path in files():
            with self.subTest(name=path.stem), TTFont(path, checkChecksums=2) as f:
                n = f["name"]
                self.assertEqual(n.getDebugName(6), path.stem)
                self.assertNotIn(path.stem, names)
                names.add(n.getDebugName(6))
                self.assertEqual(n.getDebugName(16), f"Formicand {face} {region}".strip())
                self.assertEqual(n.getDebugName(17), style)
                self.assertIn("SIL Open Font License", n.getDebugName(13))
                self.assertIn("Copyright", n.getDebugName(0))
                if region or not face.startswith("Mono"):
                    self.assertEqual(n.getDebugName(0).count("Adobe"), 1)
                self.assertEqual(f["head"].unitsPerEm, 1000)
                self.assertEqual(f["OS/2"].usWeightClass, 400 if style == "Regular" else 600)
                self.assertGreaterEqual(f["OS/2"].usWinAscent, f["head"].yMax)
                self.assertGreaterEqual(f["OS/2"].usWinDescent, -f["head"].yMin)
                self.assertEqual((f["hhea"].ascent, f["hhea"].descent), (980, -260))
                self.assertEqual(f["OS/2"].fsType, 0)
                self.assertIn("fpgm", f)
                self.assertEqual(f["post"].isFixedPitch, int(face.startswith("Mono")))
        self.assertEqual(len(names), 60)

    def test_only_first_point_can_mark_overlap(self):
        for path in (OUT / "desktop" / "Latin").glob("*.ttf"):
            with TTFont(path) as sf:
                for key in sf.getGlyphOrder():
                    g = sf["glyf"][key]
                    if g.numberOfContours > 0:
                        self.assertFalse(any(x & 64 for x in g.flags[1:]), f"{path.stem} {key}")

    def test_widths(self):
        for region, face, style, path in files():
            with self.subTest(name=path.stem):
                f = hb.Font(hb.Face(path.read_bytes()))
                if face.startswith("Mono"):
                    with TTFont(path) as sf:
                        cmap = sf.getBestCmap()
                        advances = {sf["hmtx"][g][0] for g in cmap.values()}
                        self.assertEqual(advances, {0, 500, 1000} if region else {0, 500})
                    self.assertEqual(shape(f, "".join(chr(i) for i in range(32, 127))), [500] * 95)
                    for text in ["ABC123", "iiiiii", "WWWWWW", "0O1lI_"]:
                        self.assertEqual(sum(shape(f, text)), 3000)
                    if region:
                        for text in ["中文字", "１２３", "，。！", "ＡＢＣ", "「雪」"]:
                            self.assertEqual(shape(f, text), [1000] * 3, text)
                    if region == "KR":
                        self.assertEqual(shape(f, "한글로"), [1000] * 3)
                        self.assertEqual(shape(f, "ﾡㄱ"), [500, 1000])
                else:
                    self.assertLess(sum(shape(f, "iii")), sum(shape(f, "WWW")))
                    self.assertEqual(len(set(shape(f, "0123456789", tnum=True))), 1)
                    self.assertEqual(len(set(shape(f, "IÍÌĪ"))), 1)
                    self.assertEqual(len(set(shape(f, "lĺł"))), 1)
                    if region in ("SC", "TC", "HK"):
                        self.assertEqual(
                            shape(f, "中日"), ([960] if face == "Sans" else [1000]) * 2
                        )

    def test_operator_shaping_and_cursor_columns(self):
        operators = ("->", "=>", "<-", "==", "===", "!=", "!==", ">=", "<=", "<=>", "::", "...")
        for _, face, _, path in files():
            if not face.startswith("Mono"):
                continue
            f = hb.Font(hb.Face(path.read_bytes()))
            for op in operators:
                with self.subTest(font=path.stem, operator=op):
                    buf = hb.Buffer()
                    buf.add_str(op)
                    buf.guess_segment_properties()
                    hb.shape(f, buf)
                    nominal = [f.get_nominal_glyph(ord(c)) for c in op]
                    glyphs = [i.codepoint for i in buf.glyph_infos]
                    self.assertEqual(glyphs != nominal, face != "Mono")
                    self.assertEqual([g.cluster for g in buf.glyph_infos], list(range(len(op))))
                    self.assertEqual([p.x_advance for p in buf.glyph_positions], [500] * len(op))
                    buf.clear_contents()
                    buf.add_str(op)
                    buf.guess_segment_properties()
                    hb.shape(f, buf, {"calt": False})
                    self.assertEqual([i.codepoint for i in buf.glyph_infos], nominal)

    def test_nerd_font_prompt_and_private_use_coverage(self):
        import zipfile
        from io import BytesIO

        with zipfile.ZipFile(ROOT / ".cache/sources/NerdFontsSymbolsOnly.zip") as z:
            symbols = TTFont(BytesIO(z.read("SymbolsNerdFontMono-Regular.ttf")))
        private = {cp for cp in symbols.getBestCmap() if unicodedata.category(chr(cp)) == "Co"}
        self.assertEqual(len(private), 10610)
        prompt = "╭─ \uf179 \uf07c ~/repo \uf126 main ❮❯➜ \ue0a0\ue0b0\ue0b2 \U000f02a2"
        for _, face, _, path in files():
            if not face.startswith("Mono"):
                continue
            with self.subTest(font=path.stem), TTFont(path) as f:
                cmap = f.getBestCmap()
                if face != "Mono NF":
                    self.assertTrue(private.isdisjoint(cmap))
                    continue
                self.assertTrue(private <= cmap.keys())
                self.assertEqual({f["hmtx"][cmap[c]][0] for c in private}, {500})
                self.assertIn("Ryan McIntyre", f["name"].getDebugName(0))
                h = hb.Font(hb.Face(path.read_bytes()))
                self.assertEqual(shape(h, prompt), [500] * len(prompt))
                for cp in (0xE0B0, 0xE0B2):
                    glyph = f["glyf"][cmap[cp]]
                    self.assertGreaterEqual(glyph.yMax, f["hhea"].ascent)
                    self.assertLessEqual(glyph.yMin, f["hhea"].descent)
                    if cp == 0xE0B0:
                        self.assertLessEqual(glyph.xMin, 0)
                    else:
                        self.assertGreaterEqual(glyph.xMax, 500)

    def test_inline_circles(self):
        # Check the transition from single to double digits, including the
        # negative and double-circle series split across Unicode blocks.
        labels = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳"
        labels += "".join(map(chr, range(0x24B6, 0x2500)))
        labels += "".join(map(chr, range(0x2776, 0x2794)))
        symbols = labels + "◯⊕⊖⊗⊘⊙"
        for region, face, style, path in files():
            cell = 500 if face.startswith("Mono") else 1000
            with self.subTest(name=path.stem), TTFont(path) as font:
                shaper = hb.Font(hb.Face(path.read_bytes()))
                self.assertEqual(shape(shaper, symbols), [cell] * len(symbols))
                for base in "1A!→":
                    self.assertEqual(sum(shape(shaper, base + "\u20dd")), cell)
                cmap = font.getBestCmap()
                for ch in symbols:
                    g = font["glyf"][cmap[ord(ch)]]
                    self.assertTrue(0 < g.xMin < g.xMax < cell, ch)
                    if ch == "◯":
                        self.assertEqual(g.xMax - g.xMin, g.yMax - g.yMin)
                    elif face.startswith("Mono") and ch in labels:
                        self.assertAlmostEqual(g.yMax - g.yMin, 700, delta=10, msg=ch)
                    elif ch in labels:
                        self.assertAlmostEqual(g.yMax - g.yMin, 930, delta=20, msg=ch)
                        self.assertAlmostEqual(g.yMax + g.yMin, 760, delta=20, msg=ch)
                        self.assertEqual(g.xMax - g.xMin, g.yMax - g.yMin, ch)
                if region:
                    self.assertEqual(shape(shaper, "⑳㉑㉟㊱㊿㊀㊉"), [cell] + [1000] * 6)

    def test_mono_screen_forms(self):
        for style in STYLES:
            path = OUT / "desktop" / "Latin" / f"FormicandMono-{style}.ttf"
            with self.subTest(style=style), TTFont(path) as font:
                cmap = font.getBestCmap()
                glyphs = font["glyf"]
                cap = glyphs[cmap[ord("H")]].yMax
                lower = glyphs[cmap[ord("x")]].yMax
                self.assertEqual((font["OS/2"].sCapHeight, font["OS/2"].sxHeight), (cap, lower))
                # A non-precomposed acute over a capital uses mark positioning.
                # Its offset should match the distance between the two heights.
                f = hb.Font(hb.Face(path.read_bytes()))
                buf = hb.Buffer()
                buf.add_str("T\u0301")
                buf.guess_segment_properties()
                hb.shape(f, buf)
                base, accent = buf.glyph_positions
                self.assertEqual((base.x_advance, accent.x_advance), (500, 0))
                self.assertAlmostEqual(accent.y_offset, cap - lower, delta=1)
                face = freetype.Face(str(path))
                for px in (12, 13, 14, 15, 16, 18):
                    face.set_pixel_sizes(0, px)
                    for group in ("iIl1", "oO0", "ce", "frt"):
                        forms = set()
                        for char in group:
                            face.load_char(
                                char, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_PEDANTIC
                            )
                            image = face.glyph.bitmap
                            self.assertTrue(any(image.buffer), (style, px, char))
                            forms.add((image.width, image.rows, bytes(image.buffer)))
                        self.assertEqual(len(forms), len(group), (style, px, group))

    def test_language_samples(self):
        for region, face, style, path in files():
            with self.subTest(name=path.stem):
                f = hb.Font(hb.Face(path.read_bytes()))
                for _, _, _, script, sample in SAMPLES:
                    if script != (region or "Latin"):
                        continue
                    for form in ["NFC", "NFD"]:
                        shape(f, unicodedata.normalize(form, sample))

    def test_small_size_raster(self):
        # Exercise the actual TrueType instructions and grayscale raster in
        # FreeType, including contact points and small counters at non-default DPI.
        for region, face, style, path in files():
            f = freetype.Face(str(path))
            for px in [12, 14, 15, 16, 18, 20, 24, 28, 32]:
                f.set_pixel_sizes(0, px)
                for char in "0OI1lF24_.7Íĺ¼Ǻ①⑨⑩⑳◯" + ("一日中目口田回㉑㊿" if region else ""):
                    self.assertNotEqual(f.get_char_index(ord(char)), 0)
                    f.load_char(char, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_PEDANTIC)
                    self.assertTrue(any(f.glyph.bitmap.buffer), f"{path.stem} {px}: {char}")

    def test_additional_scripts(self):
        for tier, _, _, script, sample in SAMPLES:
            if tier != "B":
                continue
            with self.subTest(script=script):
                path = OUT / "web" / "extra" / f"NotoSans{script}.woff2"
                with TTFont(path) as f:
                    self.assertIn("GPOS", f)
                    self.assertIn("GSUB", f)
                    self.assertTrue(set(map(ord, sample)).issubset(f.getBestCmap()))
                    # Decompress before passing the same bytes to HarfBuzz.
                    from io import BytesIO

                    buf = BytesIO()
                    f.flavor = None
                    f.save(buf)
                    shaper = hb.Font(hb.Face(buf.getvalue()))
                    for w in [400, 600]:
                        shaper.set_variations({"wght": w})
                        self.assertGreater(sum(shape(shaper, sample)), 0)

    def test_web_split_and_core_budget(self):
        web = OUT / "web"
        self.assertLess(sum(f.stat().st_size for f in (web / "core").glob("*.woff2")), 10_000_000)
        for prefix, region, style in product(["UI", "Han"], REGIONS, STYLES):
            if prefix == "UI" and region not in ("SC", "TC", "HK"):
                continue
            name = f"Formicand{prefix}{region}-{style}.woff2"
            files = [web / "extra" / name]
            if region in ["SC", "TC"]:
                files.append(web / "core" / name)
            combined = set()
            for p in files:
                with TTFont(p) as sf:
                    new = set(sf.getBestCmap())
                    if p.parent.name == "core":
                        for start, end in [(0x3251, 0x325F), (0x3280, 0x3289), (0x32B1, 0x32BF)]:
                            self.assertTrue(set(range(start, end + 1)) <= new, name)
                    self.assertTrue(new.isdisjoint(combined))
                    combined.update(new)
            face = "Sans" if prefix == "UI" else "Text"
            with (
                TTFont(OUT / "desktop" / region / f"Formicand{face}{region}-{style}.ttf") as desk,
                TTFont(web / "core" / f"Formicand{face}-{style}.woff2") as base,
            ):
                self.assertEqual(set(desk.getBestCmap()), combined | set(base.getBestCmap()))
