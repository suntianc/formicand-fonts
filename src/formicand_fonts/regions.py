"""Regional screen type split between common charsets and disjoint extensions."""

from pathlib import Path

from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates

from . import CACHE, STYLES
from .font import from_bytes, metadata, save, subset_font
from .han import REDRAWN, han_glyph, soften
from .instances import instance


def eastern(cp):
    return (
        0x2E80 <= cp <= 0xA4CF
        or 0x1100 <= cp <= 0x11FF
        or 0xA960 <= cp <= 0xA97F
        or 0xAC00 <= cp <= 0xD7FF
        or 0xF900 <= cp <= 0xFAFF
        or 0xFE10 <= cp <= 0xFE1F
        or 0xFE30 <= cp <= 0xFE6F
        or 0xFF01 <= cp <= 0xFFEF
        or 0x1B000 <= cp <= 0x1B2FF
        or 0x20000 <= cp <= 0x323AF
    )


def core_charset(region):
    # Stable, locally reproducible sets. Level 1 Big5 ends at C67E.
    codec, first, last = ("gb2312", 0xB0A1, 0xF7FE) if region == "SC" else ("big5", 0xA440, 0xC67E)
    cp = set(range(0x3000, 0x3040)) | set(range(0xFF01, 0xFF66))
    # Continue ①–⑳ in core-only apps. These East Asian forms occupy two Mono cells.
    cp.update(range(0x3251, 0x3260), range(0x32B1, 0x32C0), range(0x3280, 0x328A))  # ㉑–㊿, ㊀–㊉
    for code in range(first, last + 1):
        try:
            text = code.to_bytes(2, "big").decode(codec)
        except UnicodeDecodeError:
            continue
        if len(text) == 1:
            cp.add(ord(text))
    cp.update(
        map(
            ord,
            REDRAWN
            + "〇登录戶帳号賬號雲數據檔案網頁搜尋儲存設置體網络資訊後臺軟體程式碼驗證傳送螞蟻簡體繁體執行緒對話助手模型資料庫刪除鍵盤點擊複製預覽视窗輸入輸出檢視檔案標籤會話開啟連線糰",
        )
    )
    return cp


def regional_master(region, weight, compact):
    f = instance(region, weight, compact=compact)
    chars = {c for c in f.getBestCmap() if eastern(c)}
    subset_font(f, chars, features=["ccmp", "locl", "mark", "mkmk"])
    for k in ("BASE", "vhea", "vmtx"):
        if k in f:
            del f[k]
    glyf = f["glyf"]
    cmap = f.getBestCmap()
    custom = (
        {cmap[ord(c)]: c for c in REDRAWN if ord(c) in cmap} if region in {"SC", "TC", "HK"} else {}
    )
    full = {n for u, n in cmap.items() if (0x3400 <= u <= 0x9FFF or 0x20000 <= u <= 0x323AF)}
    advance = 960 if compact else 1000
    for n in f.getGlyphOrder():
        g = glyf[n]
        if n in custom:
            g = glyf[n] = han_glyph(custom[n], weight, compact=compact)
        elif n in full and g.numberOfContours > 0:
            # Leave more air on both sides of dense glyphs.
            if region in {"SC", "TC", "HK"}:
                soften(g, (15 if compact else 11) + (2 if weight == 600 else 0))
            g.coordinates = GlyphCoordinates(
                (round(500 + (x - 500) * 0.969), round(372 + (y - 380) * 0.973))
                for x, y in g.coordinates
            )
            g.recalcBounds(glyf)
        else:
            continue
        if compact:
            g.coordinates = GlyphCoordinates(
                (round(480 + (x - 500) * 0.975), y) for x, y in g.coordinates
            )
            g.recalcBounds(glyf)
        f["hmtx"][n] = (advance, g.xMin)
    metadata(f, ("UI " if compact else "Han ") + region, weight, ["NotoSans" + region])
    return f


def regional_job(item):
    (region, weight, compact), target = item
    style = "UI" if compact else "Han"
    stem = f"Formicand{style}{region}-{STYLES[weight]}"
    master = CACHE / (stem + ".ttf")
    f = regional_master(region, weight, compact)
    save(f, master)
    codes = set(f.getBestCmap())
    common = core_charset(region) & codes if region in ("SC", "TC") else set()
    for tier, chosen in (("core", common), ("extra", codes - common)):
        if not chosen:
            continue
        sf = from_bytes(master.read_bytes())
        if chosen != codes:
            subset_font(sf, chosen, features=["ccmp", "locl", "mark", "mkmk"])
        save(sf, Path(target) / "web" / tier / (stem + ".woff2"))
    print(f"{stem}   {len(common)} core + {len(codes - common)} extra", flush=True)
    return (stem, len(codes), len(common))
