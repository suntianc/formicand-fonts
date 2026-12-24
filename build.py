"""Run from this directory with uv run --locked python build.py [--offline]."""

import argparse
import os
from concurrent.futures import ProcessPoolExecutor
from itertools import product

from src.formicand_fonts import CJK, DIST, EXTRA, FAMILIES, STYLES, WEST
from src.formicand_fonts.companion import companion_job
from src.formicand_fonts.desktop import installable_job
from src.formicand_fonts.grid import grid_job
from src.formicand_fonts.regions import regional_job
from src.formicand_fonts.site import specimen
from src.formicand_fonts.sources import prepare
from src.formicand_fonts.western import western_job


def main():
    parser = argparse.ArgumentParser(description="Formicand Fonts")
    parser.add_argument(
        "--offline", action="store_true", help="require the checksummed local sources"
    )
    parser.add_argument(
        "--specimen", action="store_true", help="update HTML and CSS only after a full build"
    )
    parser.add_argument("--jobs", type=int, default=min(3, os.cpu_count() or 1))
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("--jobs must be positive")
    prepare(args.offline)
    if not args.specimen:
        with ProcessPoolExecutor(args.jobs) as pool:

            def build(fn, tasks):
                for _ in pool.map(fn, ((task, DIST) for task in tasks)):
                    pass

            # The Code job also exports NF from the same hinted master.
            build(western_job, product((*WEST, "Mono Code"), STYLES))
            build(regional_job, product(CJK, STYLES, [False]))
            build(regional_job, product(("SC", "TC", "HK"), STYLES, [True]))
            build(grid_job, STYLES)
            build(companion_job, EXTRA)
            build(installable_job, product(CJK, STYLES, FAMILIES))
    specimen(DIST)
    print("Ready:", DIST / "Formicand-Fonts.html")


if __name__ == "__main__":
    main()
