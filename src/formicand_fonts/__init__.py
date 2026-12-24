"""Formicand Fonts — horizontal desktop type and web specimens."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCES = ROOT / ".cache" / "sources"
CACHE = ROOT / ".cache" / "instances"
DIST = ROOT / "dist"
WEST = ("Sans", "Text", "Mono")
TERMINAL = ("Mono Code", "Mono NF")
FAMILIES = WEST + TERMINAL
CJK = ("SC", "TC", "HK", "JP", "KR")
EXTRA = ("Arabic", "Hebrew", "Thai", "Devanagari", "Bengali")
STYLES = {400: "Regular", 600: "SemiBold"}
VERSION = "0.1.3"
# Fixed epoch for sfnt head (seconds since 1904-01-01).
STAMP = 3_880_000_000
