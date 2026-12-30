#!/usr/bin/env python3
"""Download and unpack the local Java/Android/APK reverse-engineering tools."""
from __future__ import annotations

import hashlib
import os
import time
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DL = ROOT / "toolchain" / "downloads"
TC = ROOT / "toolchain"
DL.mkdir(parents=True, exist_ok=True)

TOOLS = {
    "jdk21.zip": (
        "https://github.com/adoptium/temurin21-binaries/releases/download/jdk-21.0.13.1%2B2/OpenJDK21U-jdk_x64_windows_hotspot_21.0.13.1_2.zip",
        205447663,
    ),
    "cmdline-tools.zip": (
        "https://dl.google.com/android/repository/commandlinetools-win-17093898_latest.zip",
        None,
    ),
    "jadx-1.5.7.zip": (
        "https://github.com/skylot/jadx/releases/download/v1.5.7/jadx-1.5.7.zip",
        74766896,
    ),
    "apktool_3.0.3.jar": (
        "https://github.com/iBotPeaches/Apktool/releases/download/v3.0.3/apktool_3.0.3.jar",
        15478013,
    ),
}


def download(name: str, url: str, expected_size: int | None) -> Path:
    dst = DL / name
    if dst.exists() and (expected_size is None or dst.stat().st_size == expected_size):
        print(f"[skip] {name} already {dst.stat().st_size:,} bytes", flush=True)
        return dst
    part = dst.with_suffix(dst.suffix + ".part")
    if part.exists():
        part.unlink()
    print(f"[get ] {name} <- {url}", flush=True)
    t0 = time.time()
    req = urllib.request.Request(url, headers={"User-Agent": "agicode-mobile-rebuild/1.0"})
    h = hashlib.sha256()
    total = 0
    next_report = 16 << 20
    with urllib.request.urlopen(req, timeout=120) as r, part.open("wb") as f:
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)
            h.update(chunk)
            total += len(chunk)
            if total >= next_report:
                print(f"       {name}: {total/1048576:.1f} MiB ({time.time()-t0:.1f}s)", flush=True)
                next_report += 16 << 20
    part.rename(dst)
    print(f"[ok  ] {name}: {total:,} bytes sha256={h.hexdigest()} in {time.time()-t0:.1f}s", flush=True)
    if expected_size is not None and total != expected_size:
        raise RuntimeError(f"{name}: size {total} != expected {expected_size}")
    return dst


def lp(p: Path) -> str:
    # Android cmdline-tools contain paths over MAX_PATH once unpacked here.
    return "\\\\?\\" + str(p.resolve())


def extract(zip_path: Path, dest: Path, strip_prefix: str | None = None) -> None:
    marker = dest / ".extracted"
    if marker.exists():
        print(f"[skip] {dest.name} already extracted", flush=True)
        return
    dest.mkdir(parents=True, exist_ok=True)
    print(f"[unzip] {zip_path.name} -> {dest}", flush=True)
    with zipfile.ZipFile(zip_path) as z:
        for i in z.infolist():
            name = i.filename
            if strip_prefix and name.startswith(strip_prefix):
                name = name[len(strip_prefix) :]
            if not name:
                continue
            target = dest / name
            if i.is_dir():
                os.makedirs(lp(target), exist_ok=True)
                continue
            os.makedirs(lp(target.parent), exist_ok=True)
            with z.open(i) as src, open(lp(target), "wb") as out:
                while True:
                    b = src.read(1 << 20)
                    if not b:
                        break
                    out.write(b)
    marker.write_text("ok\n", encoding="utf-8")
    print(f"[ok  ] extracted {zip_path.name}", flush=True)


def main() -> int:
    paths = {name: download(name, url, size) for name, (url, size) in TOOLS.items()}
    extract(paths["jdk21.zip"], TC / "jdk21")
    # The archive contains a single top-level directory; keep standard JAVA_HOME layout.
    jdk_root = TC / "jdk21"
    entries = [p for p in jdk_root.iterdir() if p.is_dir() and p.name.startswith("jdk-")]
    if len(entries) == 1 and not (jdk_root / "bin" / "java.exe").exists():
        for p in entries[0].iterdir():
            target = jdk_root / p.name
            if target.exists():
                continue
            p.rename(target)
    extract(paths["cmdline-tools.zip"], TC / "android-sdk" / "cmdline-tools" / "latest", strip_prefix="cmdline-tools/")
    extract(paths["jadx-1.5.7.zip"], TC / "jadx")
    print("toolchain bootstrap complete", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
