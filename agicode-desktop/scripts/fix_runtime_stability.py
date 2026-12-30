#!/usr/bin/env python3
"""Stability patches for the rebuilt desktop payload.

1. Server: guard callback-style fs.watch() FSWatcher 'error' events. On restricted
   Windows tokens ReadDirectoryChangesW can emit EPERM asynchronously; without an
   error listener Node treats it as an unhandled error event and exits.

Note: Windows persistent system tray and hide-on-close behavior in
app/dist/main.cjs is managed by scripts/fix_windows_tray.py. This script no
longer overrides s8() to force-close windows.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SERVER_WRAPPER = ROOT / "resources" / "server.cjs"
REPORT = ROOT / "reports" / "runtime-stability-patch.json"

WATCH_MARKER = "/* AgiCode stability: FSWatcher error guard */"
WATCH_SNIPPET = (
    "\n"
    + WATCH_MARKER
    + "\n"
    + "(function(){try{var fs=require('node:fs');if(typeof fs.watch!=='function'||fs.watch.__agicodeErrorGuard)return;var original=fs.watch;var guarded=function(){var watcher=original.apply(this,arguments);try{watcher.on('error',function(err){try{process.stderr.write('[watch-guard] ignored FSWatcher error: '+((err&&err.code)||'')+' '+((err&&err.message)||'')+'\\n')}catch(_){}})}catch(_){}return watcher};guarded.__agicodeErrorGuard=true;fs.watch=guarded}catch(_){}})();\n"
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    server_before = sha(SERVER_WRAPPER)
    server_text = SERVER_WRAPPER.read_text("utf-8")
    if WATCH_MARKER in server_text:
        watch_status = "already-applied"
    else:
        if "module.exports = require('./server-main.cjs');" not in server_text:
            raise RuntimeError("unexpected server.cjs wrapper layout")
        if not server_text.startswith("'use strict';"):
            raise RuntimeError("unexpected server.cjs prefix")
        server_text = server_text.replace("'use strict';", "'use strict';" + WATCH_SNIPPET, 1)
        SERVER_WRAPPER.write_text(server_text, "utf-8")
        watch_status = "applied"

    report = {
        "patches": [
            {
                "file": "resources/server.cjs",
                "id": "guard-fs-watch-error-events",
                "status": watch_status,
                "sha256_before": server_before,
                "sha256_after": sha(SERVER_WRAPPER),
                "reason": "Node FSWatcher emitted EPERM asynchronously on restricted Windows token and crashed local server; guard attaches an error listener to every callback-style fs.watch watcher.",
            },
        ]
    }
    REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
