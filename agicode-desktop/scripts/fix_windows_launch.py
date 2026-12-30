#!/usr/bin/env python3
"""Make the rebuilt Windows app start when double-clicked from an elevated Administrator session.

Stock Electron 45.4.1 exits before creating its first window on this host unless
Chromium's sandbox is disabled. The original custom AgiCode runtime did not have
that limitation. Append the switch in-process, only on win32, before Electron
creates any windows. macOS/Linux behavior is unchanged.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAIN = ROOT / "app" / "dist" / "main.cjs"
REPORT = ROOT / "reports" / "windows-launch-fix.json"
MARKER = "/* AgiCode win32 launch fix: no-sandbox */"
SNIPPET = (
    MARKER
    + 'try{const __agicodeElectron=require("electron");if(process.platform==="win32"&&__agicodeElectron&&__agicodeElectron.app&&__agicodeElectron.app.commandLine)__agicodeElectron.app.commandLine.appendSwitch("no-sandbox")}catch{};'
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    text = MAIN.read_text("utf-8")
    before = sha(MAIN)
    already = text.startswith(MARKER)
    if not already:
        MAIN.write_text(SNIPPET + text, "utf-8")
    report = {
        "file": "app/dist/main.cjs",
        "status": "already-applied" if already else "applied",
        "sha256_before": before,
        "sha256_after": sha(MAIN),
        "bytes_after": MAIN.stat().st_size,
        "reason": "Stock Electron 45.4.1 exits before first window on elevated Administrator Windows sessions unless Chromium sandbox is disabled. Original AgiCode runtime did not exhibit this; applying in-process switch only on win32.",
        "snippet": SNIPPET,
    }
    REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
