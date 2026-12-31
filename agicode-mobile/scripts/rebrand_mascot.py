#!/usr/bin/env python3
"""Rebrand the AgiCode Bot mascot across agicode-mobile bundles to Ember Spark.

All patches are explicit, single-match, and idempotence-checked. Patches the active
bundle under agicode-mobile/app/dist/assets, verifies JS syntax with node --check,
and syncs the updated assets to iOS and Android Capacitor public asset directories.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST_ASSETS = ROOT / "app" / "dist" / "assets"
SYNC_TARGETS = [
    ROOT / "app" / "ios" / "App" / "App" / "public" / "assets",
    ROOT / "app" / "android" / "app" / "src" / "main" / "assets" / "public" / "assets",
]
REPORT = ROOT / "reports" / "mascot-rebrand-patch.json"

OLD_PATH = "M50 89 C24 89 9 82 9 65 C9 47 13 31 27 26 C35 23.5 43 25.5 47.5 31 C51.5 24.5 58.5 20.5 66.5 20.5 C81 20.5 91 35 91 56 C91 81 76 89 50 89 Z"
NEW_PATH = "M50 90 C24 90 12 78 12 58 C12 42 21 30 33 22 C39 18 42 12 45 9 C48 6.5 52 8 53 12 C55 17 61 18 66 15 C70 13 73 16 73 20 C74 26 88 38 88 58 C88 78 76 90 50 90 Z"
GLOSS_PATH = "M24 55 C24 41 33 32 42 26 C38 35 32 43 30 55 C29 59 24 59 24 55 Z"
OLD_STAR = "M80 3 Q81.6 11.4 90 13 Q81.6 14.6 80 23 Q78.4 14.6 70 13 Q78.4 11.4 80 3 Z"
NEW_STAR = "M84 5 Q85.5 12.5 93 14 Q85.5 15.5 84 23 Q82.5 15.5 75 14 Q82.5 12.5 84 5 Z"

FLAT_DARK_SEL = r"[data-theme=dark]:not(#\#):not(#\#):not(#\#):not(#\#):not(#\#):not(#\#):not(#\#):not(#\#):not(#\#):not(#\#)"

PATCHES = [
    # 1. Core Bot avatar component `mr`
    {
        "file": "index-BEhxys8r.js",
        "id": "mobile-core-matrix-face-ember-spark",
        "description": "Replace mobile matrix-face core mascot SVG silhouette, highlight gloss, star path, and eye center Y.",
        "old": (
            f'WEu="{OLD_PATH}",UEu="{OLD_STAR}";'
            'function mr({size:e=24,live:t,className:n}){const u=p.useRef(null),a=e<=20;'
            'p.useEffect(()=>u.current?xkn(u.current,{who:Mn}):void 0,[a,e]);'
            'const[o,r]=a?[12.5,20]:[10.5,17.5];'
            'return s.jsxs("svg",{ref:u,width:e,height:e,viewBox:"0 0 100 100",overflow:"visible","aria-hidden":"true",'
            'className:j("matrix-face shrink-0",n),"data-matrix-face":"",'
            'children:[s.jsx("path",{d:WEu,fill:"var(--matrix-face-body)"}),'
            's.jsx("g",{className:"matrix-face-eyes",children:[39,61].map(i=>s.jsx("rect",{className:"matrix-face-eye","data-face-eye":"",x:i-o/2,y:55-r/2,width:o,height:r,rx:o/2,fill:"var(--matrix-face-eye)"},i))}),'
        ),
        "new": (
            f'WEu="{NEW_PATH}",UEu="{NEW_STAR}";'
            'function mr({size:e=24,live:t,className:n}){const u=p.useRef(null),a=e<=20;'
            'p.useEffect(()=>u.current?xkn(u.current,{who:Mn}):void 0,[a,e]);'
            'const[o,r]=a?[12.5,20]:[10.5,17.5];'
            'return s.jsxs("svg",{ref:u,width:e,height:e,viewBox:"0 0 100 100",overflow:"visible","aria-hidden":"true",'
            'className:j("matrix-face shrink-0",n),"data-matrix-face":"",'
            'children:[s.jsx("path",{d:WEu,fill:"var(--matrix-face-body)"}),'
            f's.jsx("path",{{d:"{GLOSS_PATH}",fill:"#FFE4C7",opacity:.28}}),'
            's.jsx("g",{className:"matrix-face-eyes",children:[39,61].map(i=>s.jsx("rect",{className:"matrix-face-eye","data-face-eye":"",x:i-o/2,y:59-r/2,width:o,height:r,rx:o/2,fill:"var(--matrix-face-eye)"},i))}),'
        ),
        "marker": f'WEu="{NEW_PATH}",UEu="{NEW_STAR}"',
    },
    # 2. Setup-face reaction overlay
    {
        "file": "index-BEhxys8r.js",
        "id": "mobile-setup-face-overlay-warm-align",
        "description": "Align mobile setup-face reaction overlay to Ember Spark eye level and warm palette.",
        "old": (
            's.jsxs("g",{"data-face-part":"joy",opacity:0,children:['
            's.jsx("path",{d:"M31.5 60 Q39 46 46.5 60 M53.5 60 Q61 46 68.5 60",fill:"none",stroke:"var(--matrix-face-eye)",strokeWidth:6.5,strokeLinecap:"round",strokeLinejoin:"round"}),'
            's.jsx("ellipse",{cx:24,cy:69,rx:7,ry:4.2,fill:"#FF8DB3"}),'
            's.jsx("ellipse",{cx:76,cy:69,rx:7,ry:4.2,fill:"#FF8DB3"})]}),'
            's.jsxs("g",{"data-face-part":"shades",opacity:0,children:['
            's.jsx("path",{d:"M14 47 H86",stroke:"#0B0D12",strokeWidth:3.5,strokeLinecap:"round"}),'
            's.jsx("path",{d:"M25 44.5 H49 V51.5 C49 59.5 44.8 63.5 37 63.5 C29.2 63.5 25 59.5 25 51.5 Z M51 44.5 H75 V51.5 C75 59.5 70.8 63.5 63 63.5 C55.2 63.5 51 59.5 51 51.5 Z",fill:"#0B0D12"}),'
            's.jsx("path",{d:"M30 53 L35 47.5 M56 53 L61 47.5",stroke:"#fff",strokeOpacity:.5,strokeWidth:2.4,strokeLinecap:"round"})]}),'
            's.jsx("path",{"data-face-part":"glint",d:"M75 33 Q76 40 83 41 Q76 42 75 49 Q74 42 67 41 Q74 40 75 33 Z",fill:"#fff",opacity:0,style:dTt}),'
            's.jsxs("g",{"data-face-part":"paws",opacity:0,children:['
            's.jsx("ellipse",{cx:21,cy:72,rx:6.5,ry:3.8,fill:"#FF8DB3"}),'
            's.jsx("ellipse",{cx:79,cy:72,rx:6.5,ry:3.8,fill:"#FF8DB3"}),'
            '[[37.5,16],[62.5,-16]].map(([l,c])=>s.jsxs("g",{transform:`translate(${l} 56) rotate(${c})`,children:[s.jsx("path",{d:wNu,fill:"#EEF1FF"}),s.jsx("path",{d:"M-5 -8.6 V-4.6 M0 -10 V-5.4 M5 -8.6 V-4.6",stroke:"var(--matrix-face-body)",strokeWidth:1.7,strokeLinecap:"round"})]},l))]}),'
            '[[78,8],[90,1],[102,-6]].map(([l,c])=>s.jsx("circle",{"data-face-dot":"",cx:l,cy:c,r:4.2,fill:"#8FA4FF",opacity:0},l)),'
            '$Me.map(l=>s.jsx("g",{transform:`translate(${l.x} ${l.y})`,children:s.jsx("path",{"data-face-bit":"",d:l.d,fill:l.fill,opacity:0,style:dTt})},`${l.x},${l.y}`))]}),'
            's.jsxs("svg",{ref:a,width:20,height:14,viewBox:"0 0 20 14",fill:"none","aria-hidden":!0,className:j("pointer-events-none absolute -top-[10px] left-1/2 -ml-[10px] origin-bottom transition-opacity duration-[var(--dur-2)]",t==="spout"?"opacity-100":"opacity-0"),"data-setup-face-spout":"",children:[s.jsxs("g",{stroke:"#6F8CFF",strokeWidth:1.8,strokeLinecap:"round",children:[s.jsx("path",{d:"M10 14 V6.5"}),s.jsx("path",{d:"M10 7 C8.6 4.2 6 3.4 3.6 4.8"}),s.jsx("path",{d:"M10 7 C11.4 4.2 14 3.4 16.4 4.8"})]}),s.jsx("circle",{cx:"10",cy:"2.2",r:"1.5",fill:"#8FA4FF"}),s.jsx("circle",{cx:"2.6",cy:"7.2",r:"1.2",fill:"#A9BAFF"}),s.jsx("circle",{cx:"17.4",cy:"7.2",r:"1.2",fill:"#A9BAFF"})]})'
        ),
        "new": (
            's.jsxs("g",{"data-face-part":"joy",opacity:0,children:['
            's.jsx("path",{d:"M31.5 63 Q39 49 46.5 63 M53.5 63 Q61 49 68.5 63",fill:"none",stroke:"var(--matrix-face-eye)",strokeWidth:6.5,strokeLinecap:"round",strokeLinejoin:"round"}),'
            's.jsx("ellipse",{cx:24,cy:72,rx:7,ry:4.2,fill:"#FF8DB3"}),'
            's.jsx("ellipse",{cx:76,cy:72,rx:7,ry:4.2,fill:"#FF8DB3"})]}),'
            's.jsxs("g",{"data-face-part":"shades",transform:"translate(0 4)",opacity:0,children:['
            's.jsx("path",{d:"M14 47 H86",stroke:"#0B0D12",strokeWidth:3.5,strokeLinecap:"round"}),'
            's.jsx("path",{d:"M25 44.5 H49 V51.5 C49 59.5 44.8 63.5 37 63.5 C29.2 63.5 25 59.5 25 51.5 Z M51 44.5 H75 V51.5 C75 59.5 70.8 63.5 63 63.5 C55.2 63.5 51 59.5 51 51.5 Z",fill:"#0B0D12"}),'
            's.jsx("path",{d:"M30 53 L35 47.5 M56 53 L61 47.5",stroke:"#fff",strokeOpacity:.5,strokeWidth:2.4,strokeLinecap:"round"})]}),'
            's.jsx("path",{"data-face-part":"glint",d:"M75 33 Q76 40 83 41 Q76 42 75 49 Q74 42 67 41 Q74 40 75 33 Z",fill:"#fff",opacity:0,style:dTt}),'
            's.jsxs("g",{"data-face-part":"paws",opacity:0,children:['
            's.jsx("ellipse",{cx:21,cy:74,rx:6.5,ry:3.8,fill:"#FF8DB3"}),'
            's.jsx("ellipse",{cx:79,cy:74,rx:6.5,ry:3.8,fill:"#FF8DB3"}),'
            '[[37.5,16],[62.5,-16]].map(([l,c])=>s.jsxs("g",{transform:`translate(${l} 60) rotate(${c})`,children:[s.jsx("path",{d:wNu,fill:"#FFF3E6"}),s.jsx("path",{d:"M-5 -8.6 V-4.6 M0 -10 V-5.4 M5 -8.6 V-4.6",stroke:"var(--matrix-face-body)",strokeWidth:1.7,strokeLinecap:"round"})]},l))]}),'
            '[[78,8],[90,1],[102,-6]].map(([l,c])=>s.jsx("circle",{"data-face-dot":"",cx:l,cy:c,r:4.2,fill:"#FBBF24",opacity:0},l)),'
            '$Me.map(l=>s.jsx("g",{transform:`translate(${l.x} ${l.y})`,children:s.jsx("path",{"data-face-bit":"",d:l.d,fill:l.fill,opacity:0,style:dTt})},`${l.x},${l.y}`))]}),'
            's.jsxs("svg",{ref:a,width:20,height:14,viewBox:"0 0 20 14",fill:"none","aria-hidden":!0,className:j("pointer-events-none absolute -top-[10px] left-1/2 -ml-[10px] origin-bottom transition-opacity duration-[var(--dur-2)]",t==="spout"?"opacity-100":"opacity-0"),"data-setup-face-spout":"",children:[s.jsxs("g",{stroke:"#F59E0B",strokeWidth:1.8,strokeLinecap:"round",children:[s.jsx("path",{d:"M10 14 V6.5"}),s.jsx("path",{d:"M10 7 C8.6 4.2 6 3.4 3.6 4.8"}),s.jsx("path",{d:"M10 7 C11.4 4.2 14 3.4 16.4 4.8"})]}),s.jsx("circle",{cx:"10",cy:"2.2",r:"1.5",fill:"#FBBF24"}),s.jsx("circle",{cx:"2.6",cy:"7.2",r:"1.2",fill:"#FDE68A"}),s.jsx("circle",{cx:"17.4",cy:"7.2",r:"1.2",fill:"#FDE68A"})]})'
        ),
        "marker": 's.jsx("path",{d:wNu,fill:"#FFF3E6"})',
    },
    # 3. Cheer state mascot (`lr-cheer` / `j3o`)
    {
        "file": "index-BEhxys8r.js",
        "id": "mobile-cheer-mascot-ember-spark",
        "description": "Replace mobile lr-cheer mascot SVG with Ember Spark and aligned smile arcs.",
        "old": (
            f'cds="{OLD_PATH}";'
            'function j3o({size:e=32}){return s.jsxs("svg",{className:"lr-cheer shrink-0",width:e,height:e,viewBox:"0 0 100 100",overflow:"visible","aria-hidden":"true",'
            'children:[s.jsx("path",{d:cds,fill:"var(--matrix-face-body)"}),'
            's.jsx("g",{fill:"none",stroke:"var(--matrix-face-eye)",strokeWidth:6.5,strokeLinecap:"round",children:[39,61].map(t=>s.jsx("path",{d:`M${t-7} 58 Q${t} 47 ${t+7} 58`},t))})]})}'
        ),
        "new": (
            f'cds="{NEW_PATH}";'
            'function j3o({size:e=32}){return s.jsxs("svg",{className:"lr-cheer shrink-0",width:e,height:e,viewBox:"0 0 100 100",overflow:"visible","aria-hidden":"true",'
            'children:[s.jsx("path",{d:cds,fill:"var(--matrix-face-body)"}),'
            f's.jsx("path",{{d:"{GLOSS_PATH}",fill:"#FFE4C7",opacity:.28}}),'
            's.jsx("g",{fill:"none",stroke:"var(--matrix-face-eye)",strokeWidth:6.5,strokeLinecap:"round",children:[39,61].map(t=>s.jsx("path",{d:`M${t-7} 62 Q${t} 51 ${t+7} 62`},t))})]})}'
        ),
        "marker": f'cds="{NEW_PATH}"',
    },
    # 4. Entering / loading runner mascot (`wanzi`)
    {
        "file": "index-BEhxys8r.js",
        "id": "mobile-wanzi-constants-ember-spark",
        "description": "Replace mobile wanzi loading runner path P9 and eye baseline Y constants.",
        "old": f'P9="{OLD_PATH}",Rce={{x:33.5,y:46,h:17.8}},K9t={{x:55.5,y:46}}',
        "new": f'P9="{NEW_PATH}",Rce={{x:33.5,y:50,h:17.8}},K9t={{x:55.5,y:50}}',
        "marker": f'P9="{NEW_PATH}",Rce={{x:33.5,y:50,h:17.8}},K9t={{x:55.5,y:50}}',
    },
    {
        "file": "index-BEhxys8r.js",
        "id": "mobile-wanzi-highlights-and-eyes-ember-spark",
        "description": "Adjust mobile wanzi specular highlights, initial eye rect Y, and smile arc paths.",
        "old": (
            's.jsx("ellipse",{cx:"22",cy:"38",rx:"3.3",ry:"6.8",transform:"rotate(32 22 38)",fill:"#ffffff",opacity:"0.64"}),'
            's.jsx("circle",{cx:"27.8",cy:"31.5",r:"1.75",fill:"#ffffff",opacity:"0.64"}),'
            's.jsx("ellipse",{cx:"73",cy:"29.2",rx:"2.5",ry:"4.3",transform:"rotate(-48 73 29.2)",fill:"#ffffff",opacity:"0.44"}),'
            's.jsx("path",{d:P9,fill:"none",stroke:"var(--entering-cobalt-outline)",strokeWidth:"2.8",strokeLinejoin:"round"}),'
            's.jsxs("g",{children:['
            's.jsx("rect",{"data-ws":"eye-l",x:"33.5",y:"46",width:"11",height:"17.8",rx:"5.5",fill:"var(--entering-eye)"}),'
            's.jsx("rect",{"data-ws":"eye-r",x:"55.5",y:"46",width:"11",height:"17.8",rx:"5.5",fill:"var(--entering-eye)"}),'
            's.jsx("path",{"data-ws":"smile-l",d:"M32.5 57.5 Q39 49.5 45.5 57.5",fill:"none",stroke:"var(--entering-eye)",strokeWidth:"4.6",strokeLinecap:"round",opacity:"0"}),'
            's.jsx("path",{"data-ws":"smile-r",d:"M54.5 57.5 Q61 49.5 67.5 57.5",fill:"none",stroke:"var(--entering-eye)",strokeWidth:"4.6",strokeLinecap:"round",opacity:"0"})]})'
        ),
        "new": (
            's.jsx("ellipse",{cx:"26",cy:"44",rx:"3.1",ry:"6.4",transform:"rotate(34 26 44)",fill:"#ffffff",opacity:"0.58"}),'
            's.jsx("circle",{cx:"34",cy:"33",r:"1.75",fill:"#ffffff",opacity:"0.58"}),'
            's.jsx("ellipse",{cx:"71",cy:"35",rx:"2.3",ry:"4.0",transform:"rotate(-42 71 35)",fill:"#ffffff",opacity:"0.42"}),'
            's.jsx("path",{d:P9,fill:"none",stroke:"var(--entering-cobalt-outline)",strokeWidth:"2.8",strokeLinejoin:"round"}),'
            's.jsxs("g",{children:['
            's.jsx("rect",{"data-ws":"eye-l",x:"33.5",y:"50",width:"11",height:"17.8",rx:"5.5",fill:"var(--entering-eye)"}),'
            's.jsx("rect",{"data-ws":"eye-r",x:"55.5",y:"50",width:"11",height:"17.8",rx:"5.5",fill:"var(--entering-eye)"}),'
            's.jsx("path",{"data-ws":"smile-l",d:"M32.5 61.5 Q39 53.5 45.5 61.5",fill:"none",stroke:"var(--entering-eye)",strokeWidth:"4.6",strokeLinecap:"round",opacity:"0"}),'
            's.jsx("path",{"data-ws":"smile-r",d:"M54.5 61.5 Q61 53.5 67.5 61.5",fill:"none",stroke:"var(--entering-eye)",strokeWidth:"4.6",strokeLinecap:"round",opacity:"0"})]})'
        ),
        "marker": 's.jsx("ellipse",{cx:"26",cy:"44",rx:"3.1",ry:"6.4",transform:"rotate(34 26 44)"',
    },
    # 5. Standard CSS theme palette
    {
        "file": "index-CYSJzkGX.css",
        "id": "mobile-css-matrix-face-ember-palette",
        "description": "Update mobile CSS --matrix-face-* light & dark theme variables to Ember Spark palette.",
        "old": "--matrix-face-body:#2a58c0;--matrix-face-eye:#fff;--matrix-face-star:#5b83e6}[data-theme=dark]{--matrix-rule-dot:#ecebe761;--matrix-live:#3ddc97}",
        "new": "--matrix-face-body:#f26430;--matrix-face-eye:#fffdf9;--matrix-face-star:#f59e0b}[data-theme=dark]{--matrix-rule-dot:#ecebe761;--matrix-live:#3ddc97;--matrix-face-body:#fa7440;--matrix-face-star:#fbbf24}",
        "marker": "--matrix-face-body:#f26430;--matrix-face-eye:#fffdf9;--matrix-face-star:#f59e0b}",
    },
    {
        "file": "index-CYSJzkGX.css",
        "id": "mobile-css-entering-light-ember-palette",
        "description": "Update mobile CSS light-theme --entering-cobalt* and --entering-accent variables.",
        "old": "--entering-cobalt:#2a58c0;--entering-cobalt-shadow:#1d4398;--entering-cobalt-rim:#4f7ee3;--entering-cobalt-outline:#14296a;--entering-accent:var(--brand-mark-accent,#2a58c0);",
        "new": "--entering-cobalt:#f26430;--entering-cobalt-shadow:#c84316;--entering-cobalt-rim:#ff9a6b;--entering-cobalt-outline:#7c2409;--entering-accent:#f26430;",
        "marker": "--entering-cobalt:#f26430;--entering-cobalt-shadow:#c84316;--entering-cobalt-rim:#ff9a6b;--entering-cobalt-outline:#7c2409;--entering-accent:#f26430;",
    },
    {
        "file": "index-CYSJzkGX.css",
        "id": "mobile-css-entering-dark-ember-palette",
        "description": "Update mobile CSS dark-theme --entering-cobalt* and --entering-accent variables.",
        "old": "--entering-cobalt:#3362ce;--entering-cobalt-shadow:#21459b;--entering-cobalt-rim:#6e97f2;--entering-cobalt-outline:#0f1e4e;--entering-accent:var(--brand-mark-accent,#7499f2);",
        "new": "--entering-cobalt:#fa7440;--entering-cobalt-shadow:#c94518;--entering-cobalt-rim:#ffad85;--entering-cobalt-outline:#5c1905;--entering-accent:#fa7440;",
        "marker": "--entering-cobalt:#fa7440;--entering-cobalt-shadow:#c94518;--entering-cobalt-rim:#ffad85;--entering-cobalt-outline:#5c1905;--entering-accent:#fa7440;",
    },
    # 6. Flattened CSS theme palette (WebKit fallback stylesheet)
    {
        "file": "index-CYSJzkGX.flat.css",
        "id": "mobile-flat-css-matrix-face-ember-palette",
        "description": "Update mobile flat CSS --matrix-face-* light & dark theme variables to Ember Spark palette.",
        "old": f"--matrix-face-body:#2a58c0;--matrix-face-eye:#fff;--matrix-face-star:#5b83e6}}{FLAT_DARK_SEL}{{--matrix-rule-dot:#ecebe761;--matrix-live:#3ddc97}}",
        "new": f"--matrix-face-body:#f26430;--matrix-face-eye:#fffdf9;--matrix-face-star:#f59e0b}}{FLAT_DARK_SEL}{{--matrix-rule-dot:#ecebe761;--matrix-live:#3ddc97;--matrix-face-body:#fa7440;--matrix-face-star:#fbbf24}}",
        "marker": "--matrix-face-body:#f26430;--matrix-face-eye:#fffdf9;--matrix-face-star:#f59e0b}",
    },
    {
        "file": "index-CYSJzkGX.flat.css",
        "id": "mobile-flat-css-entering-light-ember-palette",
        "description": "Update mobile flat CSS light-theme --entering-cobalt* and --entering-accent variables.",
        "old": "--entering-cobalt:#2a58c0;--entering-cobalt-shadow:#1d4398;--entering-cobalt-rim:#4f7ee3;--entering-cobalt-outline:#14296a;--entering-accent:var(--brand-mark-accent,#2a58c0);",
        "new": "--entering-cobalt:#f26430;--entering-cobalt-shadow:#c84316;--entering-cobalt-rim:#ff9a6b;--entering-cobalt-outline:#7c2409;--entering-accent:#f26430;",
        "marker": "--entering-cobalt:#f26430;--entering-cobalt-shadow:#c84316;--entering-cobalt-rim:#ff9a6b;--entering-cobalt-outline:#7c2409;--entering-accent:#f26430;",
    },
    {
        "file": "index-CYSJzkGX.flat.css",
        "id": "mobile-flat-css-entering-dark-ember-palette",
        "description": "Update mobile flat CSS dark-theme --entering-cobalt* and --entering-accent variables.",
        "old": "--entering-cobalt:#3362ce;--entering-cobalt-shadow:#21459b;--entering-cobalt-rim:#6e97f2;--entering-cobalt-outline:#0f1e4e;--entering-accent:var(--brand-mark-accent,#7499f2);",
        "new": "--entering-cobalt:#fa7440;--entering-cobalt-shadow:#c94518;--entering-cobalt-rim:#ffad85;--entering-cobalt-outline:#5c1905;--entering-accent:#fa7440;",
        "marker": "--entering-cobalt:#fa7440;--entering-cobalt-shadow:#c94518;--entering-cobalt-rim:#ffad85;--entering-cobalt-outline:#5c1905;--entering-accent:#fa7440;",
    },
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    by_file: dict[str, list[dict]] = {}
    for p in PATCHES:
        by_file.setdefault(p["file"], []).append(p)

    records = []
    backups: dict[Path, str] = {}
    synced: dict[str, list[str]] = {}

    try:
        for filename, patches in by_file.items():
            path = DIST_ASSETS / filename
            before = path.read_text("utf-8")
            backups[path] = before
            before_hash = sha(path)
            text = before
            for p in patches:
                already = p["marker"] in text
                if not already:
                    count = text.count(p["old"])
                    if count != 1:
                        raise RuntimeError(f"{filename}: {p['id']} expected 1 match, found {count}")
                    text = text.replace(p["old"], p["new"], 1)
                records.append(
                    {
                        "file": filename,
                        "id": p["id"],
                        "description": p["description"],
                        "status": "already-applied" if already else "applied",
                    }
                )
            if text != before:
                path.write_text(text, "utf-8")
            if filename.endswith(".js"):
                check = subprocess.run(["node", "--check", str(path)], capture_output=True, text=True)
                if check.returncode != 0:
                    raise RuntimeError(f"node --check failed for {filename}:\n{check.stderr}")
            after_hash = sha(path)
            synced[filename] = []
            for target_dir in SYNC_TARGETS:
                dst = target_dir / filename
                shutil.copy2(path, dst)
                if sha(dst) != after_hash:
                    raise RuntimeError(f"Sync hash mismatch for {dst}")
                synced[filename].append(str(dst.relative_to(ROOT)))
            print(f"{filename}: {before_hash[:16]} -> {after_hash[:16]} (synced to iOS & Android)")
    except Exception:
        for p, orig in backups.items():
            p.write_text(orig, "utf-8")
        raise

    report = {
        "purpose": "Rebrand AgiCode Bot mascot across agicode-mobile bundles (dist, iOS, Android) to Ember Spark.",
        "synced_targets": synced,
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
                "synced_files": sum(len(v) for v in synced.values()),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
