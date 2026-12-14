"""Fetch only pinned public sources. Never touch an installed font."""

import hashlib
import json
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen

from . import ROOT, SOURCES


def sha(path: Path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def prepare(offline=False):
    lock = json.loads((ROOT / "sources.lock.json").read_text(encoding="utf8"))
    SOURCES.mkdir(parents=True, exist_ok=True)

    def get(name):
        record = lock[name]
        path = (ROOT / "licenses" if name.endswith(".txt") else SOURCES) / name
        if path.exists():
            if sha(path) != record["sha256"]:
                raise ValueError(f"SHA-256 mismatch: {path}. Remove the damaged file to retry.")
            return
        if offline or path.parent != SOURCES:
            raise FileNotFoundError(f"Missing pinned source: {path}")
        print(f"Fetching {name}", flush=True)
        with tempfile.TemporaryDirectory(dir=SOURCES) as temp:
            part = Path(temp) / name
            with urlopen(record["url"], timeout=180) as response, part.open("wb") as dst:
                while block := response.read(1024 * 256):
                    dst.write(block)
            if sha(part) != record["sha256"]:
                raise ValueError(f"SHA-256 mismatch for {name} from {record['url']}")
            part.replace(path)

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(get, lock))
    return lock
