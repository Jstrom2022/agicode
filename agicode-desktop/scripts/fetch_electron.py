#!/usr/bin/env python3
"""Download Electron v45.4.1 runtimes and verify them against official SHASUMS256.txt."""
from __future__ import annotations

import hashlib
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "toolchain" / "electron-zips"
OUT.mkdir(parents=True, exist_ok=True)
VERSION = "45.4.1"
ASSETS = [
    f"electron-v{VERSION}-win32-x64.zip",
    f"electron-v{VERSION}-darwin-x64.zip",
    f"electron-v{VERSION}-darwin-arm64.zip",
]
SUM_URL = f"https://github.com/electron/electron/releases/download/v{VERSION}/SHASUMS256.txt"
MIRRORS = [
    f"https://npmmirror.com/mirrors/electron/{VERSION}/",
    f"https://github.com/electron/electron/releases/download/v{VERSION}/",
]


def fetch(url: str, dest: Path, expected: str | None = None) -> str:
    part = dest.with_suffix(dest.suffix + ".part")
    if part.exists():
        part.unlink()
    print("[get ]", dest.name, "<-", url, flush=True)
    t0 = time.time()
    req = urllib.request.Request(url, headers={"User-Agent": "AgiCode-desktop-rebuild/1.0"})
    h = hashlib.sha256()
    total = 0
    next_report = 32 << 20
    with urllib.request.urlopen(req, timeout=180) as r, part.open("wb") as f:
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)
            h.update(chunk)
            total += len(chunk)
            if total >= next_report:
                print(f"       {dest.name}: {total/1048576:.0f} MiB ({time.time()-t0:.1f}s)", flush=True)
                next_report += 32 << 20
    digest = h.hexdigest()
    if expected and digest != expected:
        part.unlink()
        raise RuntimeError(f"SHA256 mismatch for {dest.name}: {digest} != {expected}")
    part.rename(dest)
    print(f"[ok  ] {dest.name}: {total:,} bytes sha256={digest} ({time.time()-t0:.1f}s)", flush=True)
    return digest


def main() -> int:
    sums_path = OUT / "SHASUMS256.txt"
    if not sums_path.exists():
        data = urllib.request.urlopen(urllib.request.Request(SUM_URL, headers={"User-Agent": "AgiCode-desktop-rebuild/1.0"}), timeout=60).read()
        sums_path.write_bytes(data)
    sums = {}
    for line in sums_path.read_text("utf-8").splitlines():
        parts = line.split()
        if len(parts) >= 2:
            sums[parts[-1].lstrip("*")] = parts[0].lower()
    for asset in ASSETS:
        dst = OUT / asset
        expected = sums.get(asset)
        if not expected:
            raise RuntimeError("missing official checksum for " + asset)
        if dst.exists() and hashlib.sha256(dst.read_bytes()).hexdigest() == expected:
            print("[skip] verified", asset, flush=True)
            continue
        last_err = None
        for base in MIRRORS:
            try:
                fetch(base + asset, dst, expected)
                last_err = None
                break
            except Exception as exc:
                last_err = exc
                print("[warn]", base, repr(exc), flush=True)
        if last_err is not None:
            raise last_err
    print("Electron runtimes ready and verified against official SHA-256", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
