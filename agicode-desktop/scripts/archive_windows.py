#!/usr/bin/env python3
"""Create a distributable ZIP of the rebuilt Windows x64 application."""
from __future__ import annotations

import hashlib
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "dist" / "AgiCode-win32-x64"
ART = ROOT / "artifacts"
ART.mkdir(exist_ok=True)
OUT = ART / "AgiCode-1.0.1-win32-x64.zip"
PREFIX = "AgiCode-1.0.1-win32-x64"
README = """AgiCode 1.0.1 (Windows x64 application, no AgiCode account login)

Run AgiCode.exe from this directory. Keep all DLLs, PAK files, AgiCode-runtime.exe and
the resources directory beside it. If a launcher issue occurs, try
AgiCode-safe-launch.cmd and inspect AgiCode-launcher.log.

This is an unsigned local build packaged with official Electron 45.4.1, with AgiCode
platform sign-in UI/relay gates removed. Local use does not require a AgiCode account;
model access still requires locally configured provider accounts or API keys. Windows
SmartScreen may warn because no Authenticode certificate was available.
"""


def main() -> int:
    t0 = time.time()
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True) as z:
        z.writestr(PREFIX + "/README-RUN.txt", README)
        for p in sorted(SRC.rglob("*")):
            if p.is_file():
                z.write(p, PREFIX + "/" + p.relative_to(SRC).as_posix())
    print(f"{OUT} size={OUT.stat().st_size:,} sha256={hashlib.sha256(OUT.read_bytes()).hexdigest()} time={time.time()-t0:.1f}s")
    with zipfile.ZipFile(OUT) as z:
        print("entries", len(z.namelist()), "testzip", z.testzip())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
