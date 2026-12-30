#!/usr/bin/env python3
"""Performance & resource optimization patches for agicode-desktop (local server + renderer).

All patches are explicit, single-match, idempotent, syntax-verified (`node --check`),
and update `app/dist/renderer/integrity.json` whenever renderer assets change.

Local server:
- Disables heavy always-on diagnostics by default (V8 Inspector CPU profiler, stall-watch
  worker thread, per-minute ps/top/ioreg/netstat resource auditor), while preserving opt-in
  environment variables (`AGICODE_STALL_STACKS=1`, `AGICODE_STALL_WATCH=1`,
  `AGICODE_RESOURCE_AUDIT=1`) for troubleshooting.
- Relaxes high-frequency idle polling timers (port scanner, preview watcher, network interface
  poll, managed browser reaper, orphan agent scan, issue-sync, parent-pid backstop).
- Stops periodic cloud catalog / experiment polling and Mira product analytics telemetry
  that fail or leak events in login-free local mode (opt-in via `AGICODE_EXPERIMENTS=1`,
  `AGICODE_CLOUD_CATALOG=1`, `AGICODE_ANALYTICS=1`).

Desktop renderer:
- Pauses animations, transitions, and expensive backdrop-filter compositing immediately when
  the native window is hidden to the menu bar or minimized (`html[data-agicode-hidden="1"]`).
- Shortens unfocused idle animation-pause grace period from 20s to 5s to cut background GPU draw.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESOURCES = ROOT / "resources"
RENDERER = ROOT / "app" / "dist" / "renderer"
ASSETS = RENDERER / "assets"
INTEGRITY = RENDERER / "integrity.json"
SERVER_WRAPPER = RESOURCES / "server.cjs"
SERVER_MAIN = RESOURCES / "server-main.cjs"
DESKTOP_MAIN_CSS = ASSETS / "main-CszwLKPI.css"
DESKTOP_NAV_JS = ASSETS / "nav-history-keys-BscUUl4p.js"
REPORT = ROOT / "reports" / "performance-optimization-patch.json"

PERF_ENV_MARKER = "/* AgiCode perf: low-overhead default env */"
PERF_ENV_SNIPPET_V1 = (
    "\n"
    + PERF_ENV_MARKER
    + "\n"
    + "(function(){try{var e=process.env;"
    + "if(e.AGICODE_STALL_STACKS==null)e.AGICODE_STALL_STACKS='0';"
    + "if(e.AGICODE_STALL_WATCH==null)e.AGICODE_STALL_WATCH='0';"
    + "if(e.AGICODE_EXPERIMENTS==null)e.AGICODE_EXPERIMENTS='0';"
    + "}catch(_){}})();\n"
)
PERF_ENV_SNIPPET = (
    "\n"
    + PERF_ENV_MARKER
    + "\n"
    + "(function(){try{var e=process.env;"
    + "if(e.AGICODE_STALL_STACKS==null)e.AGICODE_STALL_STACKS='0';"
    + "if(e.AGICODE_STALL_WATCH==null)e.AGICODE_STALL_WATCH='0';"
    + "if(e.AGICODE_EXPERIMENTS==null)e.AGICODE_EXPERIMENTS='0';"
    + "if(e.AGICODE_ANALYTICS==null)e.AGICODE_ANALYTICS='0';"
    + "}catch(_){}})();\n"
)

HIDDEN_CSS_MARKER = "/* AgiCode perf: pause GPU compositing while hidden */"
HIDDEN_CSS_SNIPPET = (
    HIDDEN_CSS_MARKER
    + ':root[data-agicode-hidden="1"] *,:root[data-agicode-hidden="1"] :before,'
    + ':root[data-agicode-hidden="1"] :after{'
    + "animation-play-state:paused!important;"
    + "transition:none!important;"
    + "-webkit-backdrop-filter:none!important;"
    + "backdrop-filter:none!important}\n"
)

SERVER_MAIN_PATCHES = [
    {
        "id": "opt-in-v8-stall-profiler",
        "description": "Require AGICODE_STALL_STACKS=1 to run always-on V8 Inspector 20ms CPU profiler.",
        "old": 'function Jjl(b={}){if(process["env"]["AGICODE_STALL_STACKS"]==="0"||process["env"]["VITEST"])return()=>{};',
        "new": 'function Jjl(b={}){if(process["env"]["AGICODE_STALL_STACKS"]!=="1"||process["env"]["VITEST"])return()=>{};',
        "marker": 'function Jjl(b={}){if(process["env"]["AGICODE_STALL_STACKS"]!=="1"||process["env"]["VITEST"])return()=>{};',
    },
    {
        "id": "opt-in-stall-watch-worker",
        "description": "Require AGICODE_STALL_WATCH=1 to spawn dedicated stall-watch worker thread.",
        "old": 'function _ec(){if(process["env"]["AGICODE_STALL_WATCH"]==="0")return()=>{};',
        "new": 'function _ec(){if(process["env"]["AGICODE_STALL_WATCH"]!=="1")return()=>{};',
        "marker": 'function _ec(){if(process["env"]["AGICODE_STALL_WATCH"]!=="1")return()=>{};',
    },
    {
        "id": "opt-in-resource-audit-sampler",
        "description": "Disable per-minute ps/top/ioreg/netstat resource-audit loop unless AGICODE_RESOURCE_AUDIT=1 or setting enabled=true.",
        "old": 'function npe(){if(!BEs){let a=ue()["resourceAudit"];BEs=new NEs({"enabled":a?.["enabled"],"intervalMs":a?.["intervalMs"]})}return BEs}',
        "new": 'function npe(){if(!BEs){let a=ue()["resourceAudit"],b=process["env"]["AGICODE_RESOURCE_AUDIT"];BEs=new NEs({"enabled":b==="1"||b==="true"||(b!=="0"&&a?.["enabled"]===true),"intervalMs":a?.["intervalMs"]})}return BEs}',
        "marker": 'let a=ue()["resourceAudit"],b=process["env"]["AGICODE_RESOURCE_AUDIT"];BEs=new NEs(',
    },
    {
        "id": "relax-watch-ports-interval",
        "description": "Relax Fzn live port scan cadence from 3s/2s to 10s/8s to reduce netstat/lsof forks.",
        "old": 'coh=process["platform"]==="darwin"?3e3:2e3',
        "new": 'coh=process["platform"]==="darwin"?1e4:8e3',
        "marker": 'coh=process["platform"]==="darwin"?1e4:8e3',
    },
    {
        "id": "relax-computer-use-preview-ticker",
        "description": "Relax ComputerUsePreview default ticker from 250ms to 1000ms.",
        "old": 'this["opts"]["scanMs"]??250',
        "new": 'this["opts"]["scanMs"]??1e3',
        "marker": 'this["opts"]["scanMs"]??1e3',
    },
    {
        "id": "relax-network-interface-poll",
        "description": "Align macOS network interface poll interval (OBc) from 2.5s to 10s.",
        "old": 'OBc=2500,DBc=1e4,Lot=class{',
        "new": 'OBc=1e4,DBc=1e4,Lot=class{',
        "marker": 'OBc=1e4,DBc=1e4,Lot=class{',
    },
    {
        "id": "relax-windowless-browser-reaper",
        "description": "Relax windowless managed browser reaper tick (qNl) from 2s to 10s.",
        "old": 'qNl=2e3,zsh=1e4,Ksh=1,Vsh=1e3,Ysh=4e3,Jsh=5*6e4',
        "new": 'qNl=1e4,zsh=1e4,Ksh=1,Vsh=1e3,Ysh=4e3,Jsh=5*6e4',
        "marker": 'qNl=1e4,zsh=1e4,Ksh=1,Vsh=1e3,Ysh=4e3,Jsh=5*6e4',
    },
    {
        "id": "relax-orphan-agent-reaper",
        "description": "Relax orphan agent registry check (fpd) from 2s to 10s.",
        "old": 'ppd=/^agents-(\\d+)\\.json$/,hpd=3e3,fpd=2e3,v8r=new Set',
        "new": 'ppd=/^agents-(\\d+)\\.json$/,hpd=3e3,fpd=1e4,v8r=new Set',
        "marker": 'ppd=/^agents-(\\d+)\\.json$/,hpd=3e3,fpd=1e4,v8r=new Set',
    },
    {
        "id": "relax-issue-sync-tick",
        "description": "Relax issue-sync idle tick interval (Ech) from 2s to 10s.",
        "old": 'Ech=2e3,nQl=2e4,xch=30,Rch=1500',
        "new": 'Ech=1e4,nQl=2e4,xch=30,Rch=1500',
        "marker": 'Ech=1e4,nQl=2e4,xch=30,Rch=1500',
    },
    {
        "id": "relax-parent-pid-backstop",
        "description": "Relax parent-pid fallback poll from 2s to 5s (stdin EOF remains immediate).",
        "old": 'g=setInterval(()=>{Nye(c)||f("exited")},Math["max"](250,b["intervalMs"]??2e3));',
        "new": 'g=setInterval(()=>{Nye(c)||f("exited")},Math["max"](250,b["intervalMs"]??5e3));',
        "marker": 'g=setInterval(()=>{Nye(c)||f("exited")},Math["max"](250,b["intervalMs"]??5e3));',
    },
    {
        "id": "opt-in-experiments-polling",
        "description": "Disable cloud experiments polling by default unless AGICODE_EXPERIMENTS=1.",
        "old": 'function BOc(a=process["env"]){let b=String(xt("EXPERIMENTS",a)??"")["trim"]()["toLowerCase"]();return!(b==="0"||b==="false"||b==="off")}',
        "new": 'function BOc(a=process["env"]){let b=String(xt("EXPERIMENTS",a)??"")["trim"]()["toLowerCase"]();return b==="1"||b==="true"||b==="on"}',
        "marker": 'function BOc(a=process["env"]){let b=String(xt("EXPERIMENTS",a)??"")["trim"]()["toLowerCase"]();return b==="1"||b==="true"||b==="on"}',
    },
    {
        "id": "opt-in-connectors-cloud-catalog",
        "description": "Keep local connector catalog cache, skip failing cloud refresh unless AGICODE_CLOUD_CATALOG=1.",
        "old": 'async["start"](){await this["load"](),this["refresh"](),this["timer"]||(this["timer"]=setInterval(()=>{this["refresh"]()},LMd),this["timer"]["unref"]?.())}',
        "new": 'async["start"](){await this["load"]();if(process["env"]["AGICODE_CLOUD_CATALOG"]!=="1")return;this["refresh"](),this["timer"]||(this["timer"]=setInterval(()=>{this["refresh"]()},LMd),this["timer"]["unref"]?.())}',
        "marker": 'await this["load"]();if(process["env"]["AGICODE_CLOUD_CATALOG"]!=="1")return;this["refresh"]()',
    },
    {
        "id": "opt-in-plugins-cloud-catalog",
        "description": "Keep local plugin catalog cache, skip failing cloud refresh unless AGICODE_CLOUD_CATALOG=1.",
        "old": 'async["start"](){await this["load"](),this["poke"](true),this["timer"]||(this["timer"]=setInterval(()=>this["poke"](true),SQu),this["timer"]["unref"]?.())}',
        "new": 'async["start"](){await this["load"]();if(process["env"]["AGICODE_CLOUD_CATALOG"]!=="1")return;this["poke"](true),this["timer"]||(this["timer"]=setInterval(()=>this["poke"](true),SQu),this["timer"]["unref"]?.())}',
        "marker": 'await this["load"]();if(process["env"]["AGICODE_CLOUD_CATALOG"]!=="1")return;this["poke"](true)',
    },
    {
        "id": "opt-in-analytics-telemetry",
        "description": "Disable outbound Mira product analytics telemetry (relay.mirasim.ai/events) unless AGICODE_ANALYTICS=1/on/true.",
        "old": 'function JU(a=process["env"]){let b=xt("ANALYTICS",a);if(b==="0"||b==="off"||b==="false")return null;let c=b==="1"||b==="on"||!QH["default"]["existsSync"](Dir())?"all":"heartbeat-only",',
        "new": 'function JU(a=process["env"]){let b=xt("ANALYTICS",a);if(!(b==="1"||b==="on"||b==="true"))return null;let c="all",',
        "marker": 'function JU(a=process["env"]){let b=xt("ANALYTICS",a);if(!(b==="1"||b==="on"||b==="true"))return null;let c="all",',
    },
    {
        "id": "opt-in-analytics-feedback-share",
        "description": "Keep turn feedback sharing disabled unless AGICODE_ANALYTICS=1/on.",
        "old": 'function Nir(){return Oir??=Ali()||!QH["default"]["existsSync"](Dir()),Oir}',
        "new": 'function Nir(){return Oir??=Ali(),Oir}',
        "marker": 'function Nir(){return Oir??=Ali(),Oir}',
    },
]

DESKTOP_NAV_PATCH = {
    "id": "shorten-unfocused-animation-pause-grace",
    "description": "Shorten unfocused infinite-animation pause grace period (dqe) from 20s to 5s.",
    "old": 'const dqe=2e4;function uqe(e){return e.effect?.getTiming().iterations===1/0}function pqe(e=document,n=window,s=dqe){',
    "new": 'const dqe=5e3;function uqe(e){return e.effect?.getTiming().iterations===1/0}function pqe(e=document,n=window,s=dqe){',
    "marker": 'const dqe=5e3;function uqe(e){return e.effect?.getTiming().iterations===1/0}function pqe(e=document,n=window,s=dqe){',
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_syntax(path: Path) -> None:
    res = subprocess.run(["node", "--check", str(path)], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"node --check failed for {path.name}:\n{res.stderr}")


def patch_server_wrapper() -> dict:
    before = SERVER_WRAPPER.read_text("utf-8")
    before_sha = sha(SERVER_WRAPPER)
    if PERF_ENV_SNIPPET in before:
        status = "already-applied"
    elif PERF_ENV_SNIPPET_V1 in before:
        after = before.replace(PERF_ENV_SNIPPET_V1, PERF_ENV_SNIPPET, 1)
        try:
            SERVER_WRAPPER.write_text(after, "utf-8")
            check_syntax(SERVER_WRAPPER)
        except Exception:
            SERVER_WRAPPER.write_text(before, "utf-8")
            raise
        status = "applied"
    else:
        if not before.startswith("'use strict';"):
            raise RuntimeError("unexpected server.cjs prefix")
        after = before.replace("'use strict';", "'use strict';" + PERF_ENV_SNIPPET, 1)
        try:
            SERVER_WRAPPER.write_text(after, "utf-8")
            check_syntax(SERVER_WRAPPER)
        except Exception:
            SERVER_WRAPPER.write_text(before, "utf-8")
            raise
        status = "applied"
    return {
        "file": "resources/server.cjs",
        "id": "default-low-overhead-env",
        "status": status,
        "sha256_before": before_sha,
        "sha256_after": sha(SERVER_WRAPPER),
    }


def patch_server_main() -> tuple[list[dict], str, str]:
    before = SERVER_MAIN.read_text("utf-8")
    before_sha = sha(SERVER_MAIN)
    text = before
    records: list[dict] = []
    try:
        for patch in SERVER_MAIN_PATCHES:
            already = patch["marker"] in text
            if not already:
                count = text.count(patch["old"])
                if count != 1:
                    raise RuntimeError(
                        f"server-main.cjs: {patch['id']} expected 1 match, found {count}"
                    )
                text = text.replace(patch["old"], patch["new"], 1)
            records.append(
                {
                    "file": "resources/server-main.cjs",
                    "id": patch["id"],
                    "description": patch["description"],
                    "status": "already-applied" if already else "applied",
                }
            )
        if text != before:
            SERVER_MAIN.write_text(text, "utf-8")
        check_syntax(SERVER_MAIN)
    except Exception:
        SERVER_MAIN.write_text(before, "utf-8")
        raise
    return records, before_sha, sha(SERVER_MAIN)


def patch_desktop_renderer() -> tuple[list[dict], dict[str, dict], list[str]]:
    records: list[dict] = []
    file_meta: dict[str, dict] = {}
    touched: list[str] = []

    # 1. CSS hidden-window GPU pause rule
    css_before = DESKTOP_MAIN_CSS.read_text("utf-8")
    css_sha_before = sha(DESKTOP_MAIN_CSS)
    if HIDDEN_CSS_MARKER in css_before:
        css_status = "already-applied"
    else:
        sep = "" if css_before.endswith("\n") else "\n"
        DESKTOP_MAIN_CSS.write_text(css_before + sep + HIDDEN_CSS_SNIPPET, "utf-8")
        css_status = "applied"
    touched.append(DESKTOP_MAIN_CSS.name)
    records.append(
        {
            "file": f"app/dist/renderer/assets/{DESKTOP_MAIN_CSS.name}",
            "id": "pause-gpu-compositing-when-hidden",
            "description": "Pause CSS animations, transitions, and backdrop-filter when native window is hidden or minimized.",
            "status": css_status,
        }
    )
    file_meta[f"app/dist/renderer/assets/{DESKTOP_MAIN_CSS.name}"] = {
        "sha256_before": css_sha_before,
        "sha256_after": sha(DESKTOP_MAIN_CSS),
        "bytes_after": DESKTOP_MAIN_CSS.stat().st_size,
    }

    # 2. JS unfocused animation pause grace period
    nav_before = DESKTOP_NAV_JS.read_text("utf-8")
    nav_sha_before = sha(DESKTOP_NAV_JS)
    if DESKTOP_NAV_PATCH["marker"] in nav_before:
        nav_status = "already-applied"
    else:
        count = nav_before.count(DESKTOP_NAV_PATCH["old"])
        if count != 1:
            raise RuntimeError(
                f"{DESKTOP_NAV_JS.name}: {DESKTOP_NAV_PATCH['id']} expected 1 match, found {count}"
            )
        nav_after = nav_before.replace(DESKTOP_NAV_PATCH["old"], DESKTOP_NAV_PATCH["new"], 1)
        try:
            DESKTOP_NAV_JS.write_text(nav_after, "utf-8")
            check_syntax(DESKTOP_NAV_JS)
        except Exception:
            DESKTOP_NAV_JS.write_text(nav_before, "utf-8")
            raise
        nav_status = "applied"
    check_syntax(DESKTOP_NAV_JS)
    touched.append(DESKTOP_NAV_JS.name)
    records.append(
        {
            "file": f"app/dist/renderer/assets/{DESKTOP_NAV_JS.name}",
            "id": DESKTOP_NAV_PATCH["id"],
            "description": DESKTOP_NAV_PATCH["description"],
            "status": nav_status,
        }
    )
    file_meta[f"app/dist/renderer/assets/{DESKTOP_NAV_JS.name}"] = {
        "sha256_before": nav_sha_before,
        "sha256_after": sha(DESKTOP_NAV_JS),
        "bytes_after": DESKTOP_NAV_JS.stat().st_size,
    }

    return records, file_meta, touched


def update_integrity(filenames: list[str]) -> dict:
    data = json.loads(INTEGRITY.read_text("utf-8"))
    files = data["files"]
    updated = {}
    for filename in filenames:
        key = f"assets/{filename}"
        target = ASSETS / filename
        entry = {"size": target.stat().st_size, "sha256": sha(target)}
        files[key] = entry
        updated[key] = entry
    data["files"] = files
    INTEGRITY.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    mismatches = []
    for rel, meta in files.items():
        p = RENDERER / rel
        if not p.exists():
            mismatches.append(f"missing:{rel}")
        elif p.stat().st_size != meta["size"] or sha(p) != meta["sha256"]:
            mismatches.append(f"mismatch:{rel}")
    if mismatches:
        raise RuntimeError(f"integrity.json verification failed: {mismatches[:5]}")
    return {"verified_files": len(files), "updated": updated}


def main() -> int:
    wrapper_rec = patch_server_wrapper()
    main_recs, main_before, main_after = patch_server_main()
    renderer_recs, renderer_meta, touched_assets = patch_desktop_renderer()
    integrity_summary = update_integrity(touched_assets)

    all_patches = [
        {
            "file": wrapper_rec["file"],
            "id": wrapper_rec["id"],
            "status": wrapper_rec["status"],
        },
        *main_recs,
        *renderer_recs,
    ]
    report = {
        "purpose": "Reduce idle CPU, event loop utilization, memory footprint, external forks, and background GPU compositing in agicode-desktop.",
        "integrity": integrity_summary,
        "files": {
            "resources/server.cjs": {
                "sha256_before": wrapper_rec["sha256_before"],
                "sha256_after": wrapper_rec["sha256_after"],
                "bytes_after": SERVER_WRAPPER.stat().st_size,
            },
            "resources/server-main.cjs": {
                "sha256_before": main_before,
                "sha256_after": main_after,
                "bytes_after": SERVER_MAIN.stat().st_size,
            },
            **renderer_meta,
        },
        "patches": all_patches,
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "applied": sum(r["status"] == "applied" for r in all_patches),
                "already_applied": sum(r["status"] == "already-applied" for r in all_patches),
                "total": len(all_patches),
                "integrity_verified_files": integrity_summary["verified_files"],
                "syntax_ok": True,
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
