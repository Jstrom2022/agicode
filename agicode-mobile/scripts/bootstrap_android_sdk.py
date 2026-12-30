#!/usr/bin/env python3
"""Install the two Android SDK packages needed by Gradle without sdkmanager.

The new Android CLI tries to write shims outside this workspace, so packages
are fetched from Google's official repository and laid out in SDK format.
"""
from __future__ import annotations

import os
import shutil
import time
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TC = ROOT / "toolchain"
SDK = TC / "android-sdk"
DL = TC / "downloads"
DL.mkdir(parents=True, exist_ok=True)


def lp(p: Path) -> str:
    return "\\\\?\\" + str(p.resolve())


def get(name: str, url: str) -> Path:
    dst = DL / name
    if dst.exists() and dst.stat().st_size > 1_000_000:
        print("[skip]", name, dst.stat().st_size)
        return dst
    part = dst.with_suffix(dst.suffix + ".part")
    print("[get ]", name, flush=True)
    t0 = time.time()
    req = urllib.request.Request(url, headers={"User-Agent": "agicode-mobile-rebuild/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r, part.open("wb") as f:
        while True:
            b = r.read(1 << 20)
            if not b:
                break
            f.write(b)
    part.rename(dst)
    print(f"[ok  ] {name}: {dst.stat().st_size:,} bytes in {time.time()-t0:.1f}s", flush=True)
    return dst


def unzip_stripped(zp: Path, dest: Path) -> None:
    marker = dest / ".extracted"
    if marker.exists():
        print("[skip] already extracted", dest)
        return
    if dest.exists():
        shutil.rmtree(lp(dest), ignore_errors=True)
    os.makedirs(lp(dest), exist_ok=True)
    print("[unzip]", zp.name, "->", dest, flush=True)
    with zipfile.ZipFile(zp) as z:
        names = z.namelist()
        first = names[0].split("/")[0] + "/"
        for i in z.infolist():
            name = i.filename
            if name.startswith(first):
                name = name[len(first) :]
            if not name:
                continue
            target = dest / name
            if i.is_dir():
                os.makedirs(lp(target), exist_ok=True)
                continue
            os.makedirs(lp(target.parent), exist_ok=True)
            with z.open(i) as src, open(lp(target), "wb") as out:
                shutil.copyfileobj(src, out, 1 << 20)
    marker.write_text("ok\n")
    print("[ok  ] extracted", zp.name, flush=True)


def main() -> int:
    platform_zip = get("platform-36_r02.zip", "https://dl.google.com/android/repository/platform-36_r02.zip")
    tools_zip = get("build-tools_r36_windows.zip", "https://dl.google.com/android/repository/build-tools_r36_windows.zip")
    unzip_stripped(platform_zip, SDK / "platforms" / "android-36")
    unzip_stripped(tools_zip, SDK / "build-tools" / "36.0.0")
    licenses = SDK / "licenses"
    licenses.mkdir(parents=True, exist_ok=True)
    # Hashes accepted by Android Gradle Plugin for the standard SDK licenses.
    (licenses / "android-sdk-license").write_text(
        "24333f8a63b6825ea9c5514f83c2829b004d1fee\n"
        "d56f5187479451eabf01fb78af6dfcb131a6481e\n"
        "8933bad161af4178b1185d1a37fbf41ea5269c55\n",
        encoding="utf-8",
    )
    print("Android SDK packages installed under", SDK)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
