#!/usr/bin/env python3
"""Rebrand the AgiCode Bot mascot across agicode-desktop renderer bundles to Ember Spark.

All patches are explicit, single-match, and idempotence-checked. Only the active desktop
renderer bundle under agicode-desktop/app/dist/renderer is modified; decompiled archives
remain untouched. Recalculates integrity.json and verifies JS syntax with node --check.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RENDERER = ROOT / "app" / "dist" / "renderer"
ASSETS = RENDERER / "assets"
INTEGRITY = RENDERER / "integrity.json"
REPORT = ROOT / "reports" / "mascot-rebrand-patch.json"

OLD_PATH = "M50 89 C24 89 9 82 9 65 C9 47 13 31 27 26 C35 23.5 43 25.5 47.5 31 C51.5 24.5 58.5 20.5 66.5 20.5 C81 20.5 91 35 91 56 C91 81 76 89 50 89 Z"
NEW_PATH = "M50 90 C24 90 12 78 12 58 C12 42 21 30 33 22 C39 18 42 12 45 9 C48 6.5 52 8 53 12 C55 17 61 18 66 15 C70 13 73 16 73 20 C74 26 88 38 88 58 C88 78 76 90 50 90 Z"
GLOSS_PATH = "M24 55 C24 41 33 32 42 26 C38 35 32 43 30 55 C29 59 24 59 24 55 Z"
OLD_STAR = "M80 3 Q81.6 11.4 90 13 Q81.6 14.6 80 23 Q78.4 14.6 70 13 Q78.4 11.4 80 3 Z"
NEW_STAR = "M84 5 Q85.5 12.5 93 14 Q85.5 15.5 84 23 Q82.5 15.5 75 14 Q82.5 12.5 84 5 Z"

PATCHES = [
    # 1. Core Bot avatar component `ra` (matrix-face)
    {
        "file": "triage-view-hint-C4eBsY2d.js",
        "id": "core-matrix-face-ember-spark",
        "description": "Replace matrix-face core mascot SVG silhouette, highlight gloss, star path, and eye center Y.",
        "old": (
            f'Fwn="{OLD_PATH}",Bwn="{OLD_STAR}";'
            'function ra({size:e=24,live:t,className:n}){const s=h.useRef(null),r=e<=20;'
            'h.useEffect(()=>s.current?Wfn(s.current,{who:bn}):void 0,[r,e]);'
            'const[o,i]=r?[12.5,20]:[10.5,17.5];'
            'return a.jsxs("svg",{ref:s,width:e,height:e,viewBox:"0 0 100 100",overflow:"visible","aria-hidden":"true",'
            'className:A("matrix-face shrink-0",n),"data-matrix-face":"",'
            'children:[a.jsx("path",{d:Fwn,fill:"var(--matrix-face-body)"}),'
            'a.jsx("g",{className:"matrix-face-eyes",children:[39,61].map(l=>a.jsx("rect",{className:"matrix-face-eye","data-face-eye":"",x:l-o/2,y:55-i/2,width:o,height:i,rx:o/2,fill:"var(--matrix-face-eye)"},l))}),'
        ),
        "new": (
            f'Fwn="{NEW_PATH}",Bwn="{NEW_STAR}";'
            'function ra({size:e=24,live:t,className:n}){const s=h.useRef(null),r=e<=20;'
            'h.useEffect(()=>s.current?Wfn(s.current,{who:bn}):void 0,[r,e]);'
            'const[o,i]=r?[12.5,20]:[10.5,17.5];'
            'return a.jsxs("svg",{ref:s,width:e,height:e,viewBox:"0 0 100 100",overflow:"visible","aria-hidden":"true",'
            'className:A("matrix-face shrink-0",n),"data-matrix-face":"",'
            'children:[a.jsx("path",{d:Fwn,fill:"var(--matrix-face-body)"}),'
            f'a.jsx("path",{{d:"{GLOSS_PATH}",fill:"#FFE4C7",opacity:.28}}),'
            'a.jsx("g",{className:"matrix-face-eyes",children:[39,61].map(l=>a.jsx("rect",{className:"matrix-face-eye","data-face-eye":"",x:l-o/2,y:59-i/2,width:o,height:i,rx:o/2,fill:"var(--matrix-face-eye)"},l))}),'
        ),
        "marker": f'Fwn="{NEW_PATH}",Bwn="{NEW_STAR}"',
    },
    # 2. Setup-face reaction overlay alignment & warm palette harmony
    {
        "file": "triage-view-hint-C4eBsY2d.js",
        "id": "setup-face-overlay-warm-align",
        "description": "Align joy/shades reaction overlay to Ember Spark eye level and harmonize paws/dots/spout colors.",
        "old": (
            'a.jsxs("g",{"data-face-part":"joy",opacity:0,children:['
            'a.jsx("path",{d:"M31.5 60 Q39 46 46.5 60 M53.5 60 Q61 46 68.5 60",fill:"none",stroke:"var(--matrix-face-eye)",strokeWidth:6.5,strokeLinecap:"round",strokeLinejoin:"round"}),'
            'a.jsx("ellipse",{cx:24,cy:69,rx:7,ry:4.2,fill:"#FF8DB3"}),'
            'a.jsx("ellipse",{cx:76,cy:69,rx:7,ry:4.2,fill:"#FF8DB3"})]}),'
            'a.jsxs("g",{"data-face-part":"shades",opacity:0,children:['
            'a.jsx("path",{d:"M14 47 H86",stroke:"#0B0D12",strokeWidth:3.5,strokeLinecap:"round"}),'
            'a.jsx("path",{d:"M25 44.5 H49 V51.5 C49 59.5 44.8 63.5 37 63.5 C29.2 63.5 25 59.5 25 51.5 Z M51 44.5 H75 V51.5 C75 59.5 70.8 63.5 63 63.5 C55.2 63.5 51 59.5 51 51.5 Z",fill:"#0B0D12"}),'
            'a.jsx("path",{d:"M30 53 L35 47.5 M56 53 L61 47.5",stroke:"#fff",strokeOpacity:.5,strokeWidth:2.4,strokeLinecap:"round"})]}),'
            'a.jsx("path",{"data-face-part":"glint",d:"M75 33 Q76 40 83 41 Q76 42 75 49 Q74 42 67 41 Q74 40 75 33 Z",fill:"#fff",opacity:0,style:K6e}),'
            'a.jsxs("g",{"data-face-part":"paws",opacity:0,children:['
            'a.jsx("ellipse",{cx:21,cy:72,rx:6.5,ry:3.8,fill:"#FF8DB3"}),'
            'a.jsx("ellipse",{cx:79,cy:72,rx:6.5,ry:3.8,fill:"#FF8DB3"}),'
            '[[37.5,16],[62.5,-16]].map(([c,d])=>a.jsxs("g",{transform:`translate(${c} 56) rotate(${d})`,children:[a.jsx("path",{d:a6n,fill:"#EEF1FF"}),a.jsx("path",{d:"M-5 -8.6 V-4.6 M0 -10 V-5.4 M5 -8.6 V-4.6",stroke:"var(--matrix-face-body)",strokeWidth:1.7,strokeLinecap:"round"})]},c))]}),'
            '[[78,8],[90,1],[102,-6]].map(([c,d])=>a.jsx("circle",{"data-face-dot":"",cx:c,cy:d,r:4.2,fill:"#8FA4FF",opacity:0},c)),'
            'bY.map(c=>a.jsx("g",{transform:`translate(${c.x} ${c.y})`,children:a.jsx("path",{"data-face-bit":"",d:c.d,fill:c.fill,opacity:0,style:K6e})},`${c.x},${c.y}`))]}),'
            'a.jsxs("svg",{ref:r,width:20,height:14,viewBox:"0 0 20 14",fill:"none","aria-hidden":!0,className:A("pointer-events-none absolute -top-[10px] left-1/2 -ml-[10px] origin-bottom transition-opacity duration-[var(--dur-2)]",t==="spout"?"opacity-100":"opacity-0"),"data-setup-face-spout":"",children:[a.jsxs("g",{stroke:"#6F8CFF",strokeWidth:1.8,strokeLinecap:"round",children:[a.jsx("path",{d:"M10 14 V6.5"}),a.jsx("path",{d:"M10 7 C8.6 4.2 6 3.4 3.6 4.8"}),a.jsx("path",{d:"M10 7 C11.4 4.2 14 3.4 16.4 4.8"})]}),a.jsx("circle",{cx:"10",cy:"2.2",r:"1.5",fill:"#8FA4FF"}),a.jsx("circle",{cx:"2.6",cy:"7.2",r:"1.2",fill:"#A9BAFF"}),a.jsx("circle",{cx:"17.4",cy:"7.2",r:"1.2",fill:"#A9BAFF"})]})'
        ),
        "new": (
            'a.jsxs("g",{"data-face-part":"joy",opacity:0,children:['
            'a.jsx("path",{d:"M31.5 63 Q39 49 46.5 63 M53.5 63 Q61 49 68.5 63",fill:"none",stroke:"var(--matrix-face-eye)",strokeWidth:6.5,strokeLinecap:"round",strokeLinejoin:"round"}),'
            'a.jsx("ellipse",{cx:24,cy:72,rx:7,ry:4.2,fill:"#FF8DB3"}),'
            'a.jsx("ellipse",{cx:76,cy:72,rx:7,ry:4.2,fill:"#FF8DB3"})]}),'
            'a.jsxs("g",{"data-face-part":"shades",transform:"translate(0 4)",opacity:0,children:['
            'a.jsx("path",{d:"M14 47 H86",stroke:"#0B0D12",strokeWidth:3.5,strokeLinecap:"round"}),'
            'a.jsx("path",{d:"M25 44.5 H49 V51.5 C49 59.5 44.8 63.5 37 63.5 C29.2 63.5 25 59.5 25 51.5 Z M51 44.5 H75 V51.5 C75 59.5 70.8 63.5 63 63.5 C55.2 63.5 51 59.5 51 51.5 Z",fill:"#0B0D12"}),'
            'a.jsx("path",{d:"M30 53 L35 47.5 M56 53 L61 47.5",stroke:"#fff",strokeOpacity:.5,strokeWidth:2.4,strokeLinecap:"round"})]}),'
            'a.jsx("path",{"data-face-part":"glint",d:"M75 33 Q76 40 83 41 Q76 42 75 49 Q74 42 67 41 Q74 40 75 33 Z",fill:"#fff",opacity:0,style:K6e}),'
            'a.jsxs("g",{"data-face-part":"paws",opacity:0,children:['
            'a.jsx("ellipse",{cx:21,cy:74,rx:6.5,ry:3.8,fill:"#FF8DB3"}),'
            'a.jsx("ellipse",{cx:79,cy:74,rx:6.5,ry:3.8,fill:"#FF8DB3"}),'
            '[[37.5,16],[62.5,-16]].map(([c,d])=>a.jsxs("g",{transform:`translate(${c} 60) rotate(${d})`,children:[a.jsx("path",{d:a6n,fill:"#FFF3E6"}),a.jsx("path",{d:"M-5 -8.6 V-4.6 M0 -10 V-5.4 M5 -8.6 V-4.6",stroke:"var(--matrix-face-body)",strokeWidth:1.7,strokeLinecap:"round"})]},c))]}),'
            '[[78,8],[90,1],[102,-6]].map(([c,d])=>a.jsx("circle",{"data-face-dot":"",cx:c,cy:d,r:4.2,fill:"#FBBF24",opacity:0},c)),'
            'bY.map(c=>a.jsx("g",{transform:`translate(${c.x} ${c.y})`,children:a.jsx("path",{"data-face-bit":"",d:c.d,fill:c.fill,opacity:0,style:K6e})},`${c.x},${c.y}`))]}),'
            'a.jsxs("svg",{ref:r,width:20,height:14,viewBox:"0 0 20 14",fill:"none","aria-hidden":!0,className:A("pointer-events-none absolute -top-[10px] left-1/2 -ml-[10px] origin-bottom transition-opacity duration-[var(--dur-2)]",t==="spout"?"opacity-100":"opacity-0"),"data-setup-face-spout":"",children:[a.jsxs("g",{stroke:"#F59E0B",strokeWidth:1.8,strokeLinecap:"round",children:[a.jsx("path",{d:"M10 14 V6.5"}),a.jsx("path",{d:"M10 7 C8.6 4.2 6 3.4 3.6 4.8"}),a.jsx("path",{d:"M10 7 C11.4 4.2 14 3.4 16.4 4.8"})]}),a.jsx("circle",{cx:"10",cy:"2.2",r:"1.5",fill:"#FBBF24"}),a.jsx("circle",{cx:"2.6",cy:"7.2",r:"1.2",fill:"#FDE68A"}),a.jsx("circle",{cx:"17.4",cy:"7.2",r:"1.2",fill:"#FDE68A"})]})'
        ),
        "marker": 'a.jsx("path",{d:a6n,fill:"#FFF3E6"})',
    },
    # 3. SkyLive Bot avatars (2 places)
    {
        "file": "skylive-CH4AhZON.js",
        "id": "skylive-talk-avatar-ember-spark",
        "description": "Replace first SkyLive fallback Bot avatar SVG with Ember Spark.",
        "old": (
            'c.jsxs("svg",{className:"sk-face",viewBox:"0 0 100 100",role:"img","aria-label":n?.name??"AgiCode Bot",'
            f'children:[c.jsx("title",{{children:n?.name??"AgiCode Bot"}}),c.jsx("path",{{d:"{OLD_PATH}",fill:"#2a58c0"}}),'
            '[39,61].map(t=>c.jsx("rect",{x:t-5.5,y:"46",width:"11",height:"18",rx:"5.5",fill:"#fff"},t))]})'
        ),
        "new": (
            'c.jsxs("svg",{className:"sk-face",viewBox:"0 0 100 100",role:"img","aria-label":n?.name??"AgiCode Bot",'
            f'children:[c.jsx("title",{{children:n?.name??"AgiCode Bot"}}),c.jsx("path",{{d:"{NEW_PATH}",fill:"#F26430"}}),'
            f'c.jsx("path",{{d:"{GLOSS_PATH}",fill:"#FFE4C7",opacity:.28}}),'
            '[39,61].map(t=>c.jsx("rect",{x:t-5.5,y:"50",width:"11",height:"18",rx:"5.5",fill:"#FFFDF9"},t))]})'
        ),
        "marker": f'c.jsx("title",{{children:n?.name??"AgiCode Bot"}}),c.jsx("path",{{d:"{NEW_PATH}",fill:"#F26430"}})',
    },
    {
        "file": "skylive-CH4AhZON.js",
        "id": "skylive-card-avatar-ember-spark",
        "description": "Replace second SkyLive fallback Bot avatar SVG with Ember Spark.",
        "old": (
            'c.jsxs("svg",{className:"sk-face",viewBox:"0 0 100 100",role:"img","aria-label":"AgiCode Bot",'
            f'children:[c.jsx("title",{{children:"AgiCode Bot"}}),c.jsx("path",{{d:"{OLD_PATH}",fill:"#2a58c0"}}),'
            '[39,61].map(t=>c.jsx("rect",{x:t-5.5,y:"46",width:"11",height:"18",rx:"5.5",fill:"#fff"},t))]})'
        ),
        "new": (
            'c.jsxs("svg",{className:"sk-face",viewBox:"0 0 100 100",role:"img","aria-label":"AgiCode Bot",'
            f'children:[c.jsx("title",{{children:"AgiCode Bot"}}),c.jsx("path",{{d:"{NEW_PATH}",fill:"#F26430"}}),'
            f'c.jsx("path",{{d:"{GLOSS_PATH}",fill:"#FFE4C7",opacity:.28}}),'
            '[39,61].map(t=>c.jsx("rect",{x:t-5.5,y:"50",width:"11",height:"18",rx:"5.5",fill:"#FFFDF9"},t))]})'
        ),
        "marker": f'c.jsx("title",{{children:"AgiCode Bot"}}),c.jsx("path",{{d:"{NEW_PATH}",fill:"#F26430"}})',
    },
    # 4. Quick Voice pill icon
    {
        "file": "quickVoice-DxERueUd.js",
        "id": "quickvoice-icon-ember-spark",
        "description": "Replace Quick Voice pill mascot SVG with Ember Spark.",
        "old": (
            f'const rr="{OLD_PATH}",nr=[.42,.72,1,.84,.56,.92,.48];'
            'function He(){return a.jsxs("svg",{width:22,height:22,viewBox:"0 0 100 100","aria-hidden":"true",'
            'children:[a.jsx("path",{d:rr,fill:"#4b74e8"}),'
            'a.jsx("rect",{x:32.75,y:45,width:12.5,height:20,rx:6.25,fill:"#ffffff"}),'
            'a.jsx("rect",{x:54.75,y:45,width:12.5,height:20,rx:6.25,fill:"#ffffff"})]})}'
        ),
        "new": (
            f'const rr="{NEW_PATH}",nr=[.42,.72,1,.84,.56,.92,.48];'
            'function He(){return a.jsxs("svg",{width:22,height:22,viewBox:"0 0 100 100","aria-hidden":"true",'
            'children:[a.jsx("path",{d:rr,fill:"#F26430"}),'
            f'a.jsx("path",{{d:"{GLOSS_PATH}",fill:"#FFE4C7",opacity:.28}}),'
            'a.jsx("rect",{x:32.75,y:49,width:12.5,height:20,rx:6.25,fill:"#FFFDF9"}),'
            'a.jsx("rect",{x:54.75,y:49,width:12.5,height:20,rx:6.25,fill:"#FFFDF9"})]})}'
        ),
        "marker": f'const rr="{NEW_PATH}"',
    },
    # 5. Cheer state mascot (`lr-cheer`)
    {
        "file": "index-Cz6f8DRi.js",
        "id": "cheer-mascot-ember-spark",
        "description": "Replace lr-cheer celebrating mascot SVG with Ember Spark and aligned smile arcs.",
        "old": (
            f'fr="{OLD_PATH}";'
            'function jp({size:e=32}){return s.jsxs("svg",{className:"lr-cheer shrink-0",width:e,height:e,viewBox:"0 0 100 100",overflow:"visible","aria-hidden":"true",'
            'children:[s.jsx("path",{d:fr,fill:"var(--matrix-face-body)"}),'
            's.jsx("g",{fill:"none",stroke:"var(--matrix-face-eye)",strokeWidth:6.5,strokeLinecap:"round",children:[39,61].map(t=>s.jsx("path",{d:`M${t-7} 58 Q${t} 47 ${t+7} 58`},t))})]})}'
        ),
        "new": (
            f'fr="{NEW_PATH}";'
            'function jp({size:e=32}){return s.jsxs("svg",{className:"lr-cheer shrink-0",width:e,height:e,viewBox:"0 0 100 100",overflow:"visible","aria-hidden":"true",'
            'children:[s.jsx("path",{d:fr,fill:"var(--matrix-face-body)"}),'
            f's.jsx("path",{{d:"{GLOSS_PATH}",fill:"#FFE4C7",opacity:.28}}),'
            's.jsx("g",{fill:"none",stroke:"var(--matrix-face-eye)",strokeWidth:6.5,strokeLinecap:"round",children:[39,61].map(t=>s.jsx("path",{d:`M${t-7} 62 Q${t} 51 ${t+7} 62`},t))})]})}'
        ),
        "marker": f'fr="{NEW_PATH}"',
    },
    # 6. Entering / loading runner mascot (`wanzi`)
    {
        "file": "nav-history-keys-BscUUl4p.js",
        "id": "wanzi-constants-ember-spark",
        "description": "Replace wanzi loading runner path Vc and eye baseline Y constants.",
        "old": f'Vc="{OLD_PATH}",Lg={{x:33.5,y:46,h:17.8}},nP={{x:55.5,y:46}}',
        "new": f'Vc="{NEW_PATH}",Lg={{x:33.5,y:50,h:17.8}},nP={{x:55.5,y:50}}',
        "marker": f'Vc="{NEW_PATH}",Lg={{x:33.5,y:50,h:17.8}},nP={{x:55.5,y:50}}',
    },
    {
        "file": "nav-history-keys-BscUUl4p.js",
        "id": "wanzi-highlights-and-eyes-ember-spark",
        "description": "Adjust wanzi specular highlights, initial eye rect Y, and smile arc paths to Ember Spark silhouette.",
        "old": (
            't.jsx("ellipse",{cx:"22",cy:"38",rx:"3.3",ry:"6.8",transform:"rotate(32 22 38)",fill:"#ffffff",opacity:"0.64"}),'
            't.jsx("circle",{cx:"27.8",cy:"31.5",r:"1.75",fill:"#ffffff",opacity:"0.64"}),'
            't.jsx("ellipse",{cx:"73",cy:"29.2",rx:"2.5",ry:"4.3",transform:"rotate(-48 73 29.2)",fill:"#ffffff",opacity:"0.44"}),'
            't.jsx("path",{d:Vc,fill:"none",stroke:"var(--entering-cobalt-outline)",strokeWidth:"2.8",strokeLinejoin:"round"}),'
            't.jsxs("g",{children:['
            't.jsx("rect",{"data-ws":"eye-l",x:"33.5",y:"46",width:"11",height:"17.8",rx:"5.5",fill:"var(--entering-eye)"}),'
            't.jsx("rect",{"data-ws":"eye-r",x:"55.5",y:"46",width:"11",height:"17.8",rx:"5.5",fill:"var(--entering-eye)"}),'
            't.jsx("path",{"data-ws":"smile-l",d:"M32.5 57.5 Q39 49.5 45.5 57.5",fill:"none",stroke:"var(--entering-eye)",strokeWidth:"4.6",strokeLinecap:"round",opacity:"0"}),'
            't.jsx("path",{"data-ws":"smile-r",d:"M54.5 57.5 Q61 49.5 67.5 57.5",fill:"none",stroke:"var(--entering-eye)",strokeWidth:"4.6",strokeLinecap:"round",opacity:"0"})]})'
        ),
        "new": (
            't.jsx("ellipse",{cx:"26",cy:"44",rx:"3.1",ry:"6.4",transform:"rotate(34 26 44)",fill:"#ffffff",opacity:"0.58"}),'
            't.jsx("circle",{cx:"34",cy:"33",r:"1.75",fill:"#ffffff",opacity:"0.58"}),'
            't.jsx("ellipse",{cx:"71",cy:"35",rx:"2.3",ry:"4.0",transform:"rotate(-42 71 35)",fill:"#ffffff",opacity:"0.42"}),'
            't.jsx("path",{d:Vc,fill:"none",stroke:"var(--entering-cobalt-outline)",strokeWidth:"2.8",strokeLinejoin:"round"}),'
            't.jsxs("g",{children:['
            't.jsx("rect",{"data-ws":"eye-l",x:"33.5",y:"50",width:"11",height:"17.8",rx:"5.5",fill:"var(--entering-eye)"}),'
            't.jsx("rect",{"data-ws":"eye-r",x:"55.5",y:"50",width:"11",height:"17.8",rx:"5.5",fill:"var(--entering-eye)"}),'
            't.jsx("path",{"data-ws":"smile-l",d:"M32.5 61.5 Q39 53.5 45.5 61.5",fill:"none",stroke:"var(--entering-eye)",strokeWidth:"4.6",strokeLinecap:"round",opacity:"0"}),'
            't.jsx("path",{"data-ws":"smile-r",d:"M54.5 61.5 Q61 53.5 67.5 61.5",fill:"none",stroke:"var(--entering-eye)",strokeWidth:"4.6",strokeLinecap:"round",opacity:"0"})]})'
        ),
        "marker": 't.jsx("ellipse",{cx:"26",cy:"44",rx:"3.1",ry:"6.4",transform:"rotate(34 26 44)"',
    },
    # 7. Theme CSS palette variables (light & dark)
    {
        "file": "main-CszwLKPI.css",
        "id": "css-matrix-face-ember-palette",
        "description": "Update --matrix-face-* light & dark theme CSS variables to Ember Spark warm coral-orange and amber gold.",
        "old": "--matrix-face-body:#2a58c0;--matrix-face-eye:#fff;--matrix-face-star:#5b83e6}[data-theme=dark]{--matrix-rule-dot:#ecebe761;--matrix-live:#3ddc97}",
        "new": "--matrix-face-body:#f26430;--matrix-face-eye:#fffdf9;--matrix-face-star:#f59e0b}[data-theme=dark]{--matrix-rule-dot:#ecebe761;--matrix-live:#3ddc97;--matrix-face-body:#fa7440;--matrix-face-star:#fbbf24}",
        "marker": "--matrix-face-body:#f26430;--matrix-face-eye:#fffdf9;--matrix-face-star:#f59e0b}",
    },
    {
        "file": "main-CszwLKPI.css",
        "id": "css-entering-light-ember-palette",
        "description": "Update light-theme --entering-cobalt* and --entering-accent variables for Ember Spark loading runner.",
        "old": "--entering-cobalt:#2a58c0;--entering-cobalt-shadow:#1d4398;--entering-cobalt-rim:#4f7ee3;--entering-cobalt-outline:#14296a;--entering-accent:var(--brand-mark-accent,#2a58c0);",
        "new": "--entering-cobalt:#f26430;--entering-cobalt-shadow:#c84316;--entering-cobalt-rim:#ff9a6b;--entering-cobalt-outline:#7c2409;--entering-accent:#f26430;",
        "marker": "--entering-cobalt:#f26430;--entering-cobalt-shadow:#c84316;--entering-cobalt-rim:#ff9a6b;--entering-cobalt-outline:#7c2409;--entering-accent:#f26430;",
    },
    {
        "file": "main-CszwLKPI.css",
        "id": "css-entering-dark-ember-palette",
        "description": "Update dark-theme --entering-cobalt* and --entering-accent variables for Ember Spark loading runner.",
        "old": "--entering-cobalt:#3362ce;--entering-cobalt-shadow:#21459b;--entering-cobalt-rim:#6e97f2;--entering-cobalt-outline:#0f1e4e;--entering-accent:var(--brand-mark-accent,#7499f2);",
        "new": "--entering-cobalt:#fa7440;--entering-cobalt-shadow:#c94518;--entering-cobalt-rim:#ffad85;--entering-cobalt-outline:#5c1905;--entering-accent:#fa7440;",
        "marker": "--entering-cobalt:#fa7440;--entering-cobalt-shadow:#c94518;--entering-cobalt-rim:#ffad85;--entering-cobalt-outline:#5c1905;--entering-accent:#fa7440;",
    },
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def update_integrity(modified_files: list[str]) -> dict:
    data = json.loads(INTEGRITY.read_text("utf-8"))
    files = data.get("files", {})
    updated = {}
    for filename in modified_files:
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
    by_file: dict[str, list[dict]] = {}
    for p in PATCHES:
        by_file.setdefault(p["file"], []).append(p)

    records = []
    backups: dict[Path, str] = {}
    touched: list[str] = []

    try:
        for filename, patches in by_file.items():
            path = ASSETS / filename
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
            touched.append(filename)
            print(f"{filename}: {before_hash[:16]} -> {sha(path)[:16]} (ok)")
    except Exception:
        for p, orig in backups.items():
            p.write_text(orig, "utf-8")
        raise

    integrity_summary = update_integrity(touched)
    report = {
        "purpose": "Rebrand AgiCode Bot mascot across agicode-desktop renderer assets to Ember Spark (coral orange + amber gold).",
        "integrity": integrity_summary,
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
                "integrity_verified_files": integrity_summary["verified_files"],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
