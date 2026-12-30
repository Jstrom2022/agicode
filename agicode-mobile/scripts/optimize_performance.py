#!/usr/bin/env python3
"""Performance & battery optimization patches for agicode-mobile web assets.

All patches are explicit, single-match, idempotent, syntax-verified (`node --check`),
and mirrored to both Android (`assets/public/`) and iOS (`App/public/`) bundle targets.

Changes:
- Immediately pauses infinite Web Animations (and background animation drivers) when the
  mobile page becomes hidden (`visibilitychange`), and shortens unfocused idle pause grace
  from 20s to 5s, without interfering with one-shot UI transitions.
- Adds hidden-state animation pause CSS fallback (`html[data-agicode-hidden="1"]`) to
  both standard and flat stylesheets.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / "app"
DIST_ASSETS = APP / "dist" / "assets"
ANDROID_ASSETS = APP / "android" / "app" / "src" / "main" / "assets" / "public" / "assets"
IOS_ASSETS = APP / "ios" / "App" / "App" / "public" / "assets"
REPORT = ROOT / "reports" / "performance-optimization-patch.json"

BUNDLE = DIST_ASSETS / "index-BEhxys8r.js"
MAIN_CSS = DIST_ASSETS / "index-CYSJzkGX.css"
FLAT_CSS = DIST_ASSETS / "index-CYSJzkGX.flat.css"

HIDDEN_CSS_MARKER = "/* AgiCode perf: pause animations while hidden */"
HIDDEN_CSS_SNIPPET = (
    HIDDEN_CSS_MARKER
    + ':root[data-agicode-hidden="1"] *,:root[data-agicode-hidden="1"] :before,'
    + ':root[data-agicode-hidden="1"] :after{animation-play-state:paused!important}\n'
)

JS_PATCH = {
    "id": "pause-infinite-animations-on-mobile-hidden",
    "description": "Shorten unfocused animation pause grace from 20s to 5s and pause infinite animations immediately when document.hidden becomes true on touch devices.",
    "old": (
        'const Jpo=2e4;function Zpo(e){return e.effect?.getTiming().iterations===1/0}'
        'function efo(e=document,t=window,n=Jpo){const u=e.documentElement;let a,o=!1;const r=new Set;let i=0,l;'
        'const c=!Mf(),d=()=>{e.hidden&&c?u.setAttribute("data-anim-paused",""):u.removeAttribute("data-anim-paused")}'
    ),
    "new": (
        'const Jpo=5e3;function Zpo(e){return e.effect?.getTiming().iterations===1/0}'
        'function efo(e=document,t=window,n=Jpo){const u=e.documentElement;let a,o=!1;const r=new Set;let i=0,l;'
        'const c=!Mf(),d=()=>{e.hidden?(F(),c&&u.setAttribute("data-anim-paused",""),b(!0)):(u.removeAttribute("data-anim-paused"),b(!1),E())}'
    ),
    "marker": 'const Jpo=5e3;function Zpo(e){return e.effect?.getTiming().iterations===1/0}function efo(e=document,t=window,n=Jpo){const u=e.documentElement;let a,o=!1;const r=new Set;let i=0,l;const c=!Mf(),d=()=>{e.hidden?(F(),c&&u.setAttribute("data-anim-paused",""),b(!0)):(u.removeAttribute("data-anim-paused"),b(!1),E())}',
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_syntax(path: Path) -> None:
    res = subprocess.run(["node", "--check", str(path)], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"node --check failed for {path.name}:\n{res.stderr}")


def sync_to_platforms(files: list[Path]) -> dict[str, list[str]]:
    synced: dict[str, list[str]] = {"android": [], "ios": []}
    for src in files:
        for label, dst_dir in (("android", ANDROID_ASSETS), ("ios", IOS_ASSETS)):
            if dst_dir.is_dir():
                dst = dst_dir / src.name
                shutil.copy2(src, dst)
                if sha(dst) != sha(src):
                    raise RuntimeError(f"sync sha mismatch for {dst}")
                synced[label].append(src.name)
    return synced


def main() -> int:
    records = []
    files_meta = {}

    # 1. JS patch
    js_before = BUNDLE.read_text("utf-8")
    js_sha_before = sha(BUNDLE)
    if JS_PATCH["marker"] in js_before:
        js_status = "already-applied"
    else:
        count = js_before.count(JS_PATCH["old"])
        if count != 1:
            raise RuntimeError(f"{BUNDLE.name}: {JS_PATCH['id']} expected 1 match, found {count}")
        js_after = js_before.replace(JS_PATCH["old"], JS_PATCH["new"], 1)
        try:
            BUNDLE.write_text(js_after, "utf-8")
            check_syntax(BUNDLE)
        except Exception:
            BUNDLE.write_text(js_before, "utf-8")
            raise
        js_status = "applied"
    check_syntax(BUNDLE)
    records.append(
        {
            "file": f"app/dist/assets/{BUNDLE.name}",
            "id": JS_PATCH["id"],
            "description": JS_PATCH["description"],
            "status": js_status,
        }
    )
    files_meta[f"app/dist/assets/{BUNDLE.name}"] = {
        "sha256_before": js_sha_before,
        "sha256_after": sha(BUNDLE),
        "bytes_after": BUNDLE.stat().st_size,
    }

    # 2. CSS patches (standard + flat)
    for css_path in (MAIN_CSS, FLAT_CSS):
        before = css_path.read_text("utf-8")
        before_sha = sha(css_path)
        if HIDDEN_CSS_MARKER in before:
            status = "already-applied"
        else:
            sep = "" if before.endswith("\n") else "\n"
            css_path.write_text(before + sep + HIDDEN_CSS_SNIPPET, "utf-8")
            status = "applied"
        records.append(
            {
                "file": f"app/dist/assets/{css_path.name}",
                "id": f"hidden-animation-pause-{css_path.name}",
                "description": "Pause CSS animations when root has data-agicode-hidden='1'.",
                "status": status,
            }
        )
        files_meta[f"app/dist/assets/{css_path.name}"] = {
            "sha256_before": before_sha,
            "sha256_after": sha(css_path),
            "bytes_after": css_path.stat().st_size,
        }

    synced = sync_to_platforms([BUNDLE, MAIN_CSS, FLAT_CSS])

    report = {
        "purpose": "Reduce background GPU/animation power usage on mobile when hidden or unfocused.",
        "synced_platforms": synced,
        "files": files_meta,
        "patches": records,
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "applied": sum(r["status"] == "applied" for r in records),
                "already_applied": sum(r["status"] == "already-applied" for r in records),
                "total": len(records),
                "synced": synced,
                "syntax_ok": True,
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
