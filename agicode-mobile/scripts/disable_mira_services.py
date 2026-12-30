#!/usr/bin/env python3
"""Disable 12 Mira cloud/website/auth/relay/update/feedback services in agicode-mobile.

All patches are explicit, single-match, idempotent, syntax-verified (`node --check`),
and mirrored to both Android (`assets/public/`) and iOS (`App/public/`) bundle targets.

Preserved features (not blocked):
- Remote mobile pairing signaling: wss://mirachannel.mirasim.ai/mirachannel/rendezvous
- Pairing enrollment key fetch: GET https://relay.mirasim.ai/v1/machines/enroll-key
- Help docs index: GET https://mirasim.ai/config/docs-index.json
- Third-party connector OAuth callback: https://auth.mirasim.ai/auth/connectors/*
- LAN direct pairing & self-hosted agicode-relay
- Non-Mira external links (e.g. GitHub, third-party docs)
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / "app"
DIST = APP / "dist"
ANDROID_PUBLIC = APP / "android" / "app" / "src" / "main" / "assets" / "public"
IOS_PUBLIC = APP / "ios" / "App" / "App" / "public"
REPORT = ROOT / "reports" / "mira-services-disable-patch.json"

BUILD_JSON = DIST / "agicode-build.json"
INDEX_HTML = DIST / "index.html"
BUNDLE = DIST / "assets" / "index-BEhxys8r.js"

MIRA_EXTERNAL_URL_RE = r"/^https?:\/\/(?:(?:www\.)?(?:mira\.pro|mirasim\.ai)|support\.mirasim\.ai)(?:[/?#:]|$)/i"

# Central mobile cloud HTTP guard for Cu() and ZAt().
MOBILE_HTTP_BLOCK_GUARD = (
    'try{const _u=new URL(e),_h=_u.hostname.toLowerCase(),_p=_u.pathname;'
    'if(_h==="api.pub.mirasim.ai"||_h==="mira.pro"||_h==="www.mira.pro"||_h==="support.mirasim.ai"'
    '||(_h==="auth.mirasim.ai"&&!_p.startsWith("/auth/connectors"))'
    '||(_h==="cdn-assets.mirasim.ai"&&(_p.startsWith("/mirasim/content/")||_p.startsWith("/mirasim/releases/android/")))'
    '||((_h==="mirasim.ai"||_h==="www.mirasim.ai")&&_p!=="/config/docs-index.json"&&!_p.startsWith("/trial-demo/")&&_p!=="/troubleshoot.md")'
    '||(_h==="relay.mirasim.ai"&&_p!=="/v1/machines/enroll-key")){'
    'throw new tu("mira cloud disabled","network")}}catch(_e){if(_e instanceof tu)throw _e}'
)

MOBILE_ZAT_BLOCK_GUARD = MOBILE_HTTP_BLOCK_GUARD.replace(
    'throw new tu("mira cloud disabled","network")',
    'throw new Error("mira cloud disabled")',
).replace('if(_e instanceof tu)throw _e', 'if(_e&&_e.message==="mira cloud disabled")throw _e')

JS_PATCHES = [
    {
        "id": "disable-android-update-check-rj",
        "description": "Force RJ() to false so Android release update feed is never checked.",
        "old": 'function RJ(){return Kle()&&u7t()!==""}',
        "new": 'function RJ(){return!1}',
        "marker": 'function RJ(){return!1}function hLr(',
    },
    {
        "id": "disable-content-manifest-iae",
        "description": "Short-circuit iae() so cdn-assets.mirasim.ai/mirasim/content/manifest.json is never fetched.",
        "old": 'function iae(){return typeof fetch!="function"?Promise.resolve():(Uce&&Date.now()-YBt<E3u||(YBt=Date.now(),Uce=(async()=>{const e=await Zvn(b3u),t=e?k3u(await e.json().catch(()=>null)):null;le("ui.content.fetch",{name:"manifest",ok:!!t}),t&&d6e(n=>({...n,manifest:t}))})()),Uce)}',
        "new": 'function iae(){return Promise.resolve()}',
        "marker": 'let YBt=0,Uce=null;function iae(){return Promise.resolve()}',
    },
    {
        "id": "disable-connector-cdn-icons-axa",
        "description": "Make AXa() a no-op so connector icons are never loaded from cdn-assets.mirasim.ai.",
        "old": 'function AXa(e){for(const t of e)t.icon&&EXa.test(t.icon)&&zus.set(t.id.toLowerCase(),`${FXa}${t.icon}`)}',
        "new": 'function AXa(e){}',
        "marker": 'function AXa(e){}function _Ce(e){',
    },
    {
        "id": "clear-brand-mira-cdn-base-s3u",
        "description": "Clear brand-mira CDN base S3u so no CDN media URLs are constructed.",
        "old": 'S3u="https://cdn-assets.mirasim.ai/mirasim/content/brand-mira/v1/",',
        "new": 'S3u="",',
        "marker": 'S3u="",M3u="https://mira.pro";',
    },
    {
        "id": "guard-brand-mira-media-player-w3u",
        "description": "Return null in W3u() when cdnBase is empty to avoid relative 404 media requests.",
        "old": 'function W3u({demo:e,cdnBase:t,playLabel:n,expandAria:u,pauseAria:a,fallbackHint:o,fallbackLink:r,onExpand:i,onPlayStart:l,onProgress:c,onLoopComplete:d,onOpenFallback:h}){const f=t.endsWith("/")?t:`${t}/`,',
        "new": 'function W3u({demo:e,cdnBase:t,playLabel:n,expandAria:u,pauseAria:a,fallbackHint:o,fallbackLink:r,onExpand:i,onPlayStart:l,onProgress:c,onLoopComplete:d,onOpenFallback:h}){if(!t)return null;const f=t.endsWith("/")?t:`${t}/`,',
        "marker": 'onLoopComplete:d,onOpenFallback:h}){if(!t)return null;const f=t.endsWith("/")?t:`${t}/`,',
    },
    {
        "id": "disable-onboarding-config-fetch-llu",
        "description": "Short-circuit llu() so mira.pro/config/onboarding.json is never fetched.",
        "old": 'async function llu(e,t,n=fetch){const u=typeof AbortController=="function"?new AbortController:null,',
        "new": 'async function llu(e,t,n=fetch){return null;const u=typeof AbortController=="function"?new AbortController:null,',
        "marker": 'async function llu(e,t,n=fetch){return null;',
    },
    {
        "id": "clear-pricing-webp-urls-t7",
        "description": "Clear t7 pricing card image URLs so mira.pro/site/pricing/*.webp are never fetched.",
        "old": 'const t7={lite:"https://mira.pro/site/pricing/basic.webp",std:"https://mira.pro/site/pricing/pro.webp",pro:"https://mira.pro/site/pricing/max.webp"},',
        "new": 'const t7={lite:"",std:"",pro:""},',
        "marker": 'const t7={lite:"",std:"",pro:""},',
    },
    {
        "id": "disable-login-providers-probe-zsr",
        "description": "Short-circuit zsr() so auth.mirasim.ai/auth/oauth/providers is never probed.",
        "old": 'async function zsr(e){try{const t=await Cu(`${e.replace(/\\/+$/,"")}/auth/oauth/providers`,{},"could not list sign-in options");',
        "new": 'async function zsr(e){return{state:"offline",providers:[]};try{const t=await Cu(`${e.replace(/\\/+$/,"")}/auth/oauth/providers`,{},"could not list sign-in options");',
        "marker": 'async function zsr(e){return{state:"offline",providers:[]};',
    },
    {
        "id": "block-mira-cloud-http-cu",
        "description": "Block Mira cloud HTTP requests in Cu() while preserving /v1/machines/enroll-key, /auth/connectors/*, and docs-index.json.",
        "old": 'async function Cu(e,t,n){if(zn.isNativePlatform())return Osr(e,t,n);',
        "new": f'async function Cu(e,t,n){{{MOBILE_HTTP_BLOCK_GUARD}if(zn.isNativePlatform())return Osr(e,t,n);',
        "marker": 'throw new tu("mira cloud disabled","network")}}catch(_e){if(_e instanceof tu)throw _e}if(zn.isNativePlatform())return Osr(e,t,n);',
    },
    {
        "id": "block-mira-cloud-http-zat",
        "description": "Block Mira cloud HTTP requests in ZAt() (used by auth ticket polling).",
        "old": 'const ZAt=async(e,t)=>{if(!zn.isNativePlatform())return fetch(e,t);',
        "new": f'const ZAt=async(e,t)=>{{{MOBILE_ZAT_BLOCK_GUARD}if(!zn.isNativePlatform())return fetch(e,t);',
        "marker": 'throw new Error("mira cloud disabled")}}catch(_e){if(_e&&_e.message==="mira cloud disabled")throw _e}if(!zn.isNativePlatform())return fetch(e,t);',
    },
    {
        "id": "disable-site-handoff-j7n",
        "description": "Short-circuit j7n() so mobile never requests getSiteHandoff or opens mira.pro.",
        "old": 'async function j7n(e,t){let n=null;if(e){const u=`site-${Math.random().toString(36).slice(2)}`;n=await nn(e,{type:"getSiteHandoff",reqId:u,path:t},"siteHandoff",{match:a=>a.reqId===u,timeoutMs:12e3}).then(a=>a.url,()=>null)}window.open(n??`${uL}${t}`,"_blank","noopener,noreferrer")}',
        "new": 'async function j7n(e,t){return}',
        "marker": 'async function j7n(e,t){return}function ilt(',
    },
    {
        "id": "disable-site-handoff-api-ur",
        "description": "Short-circuit $ur() so /api/auth/handoff is never called.",
        "old": 'async function $ur(e,t,n=u1){try{const u=await Cu(`${n}/api/auth/handoff`,{method:"POST",headers:{authorization:`Bearer ${t}`,"content-type":"application/json"},body:"{}"},"could not hand off the sign-in");return typeof u.code!="string"||!u.code?null:`${n}/handoff?next=${encodeURIComponent(e)}#h=${encodeURIComponent(u.code)}`}catch{return null}}',
        "new": 'async function $ur(e,t,n=u1){return null}',
        "marker": 'async function $ur(e,t,n=u1){return null}',
    },
    {
        "id": "disable-mira-site-open-jw-vur",
        "description": "Short-circuit jW() and Vur() so mira.pro and mira.pro/support never open.",
        "old": 'async function jW(e,t){const n=(t?await $ur(e,t):null)??`${u1}${e}`;if(zn.isNativePlatform()){await ki.open({url:n,presentationStyle:"fullscreen"});return}window.open(n,"_blank","noopener")}async function Vur(e){const t=e.startsWith("/?")?e.slice(1):e==="/"?"":e.startsWith("?")?e:"",n=`${u1}/support${t}`;if(zn.isNativePlatform()){await ki.open({url:n,presentationStyle:"fullscreen"});return}window.open(n,"_blank","noopener")}',
        "new": 'async function jW(e,t){return}async function Vur(e){return}',
        "marker": 'async function jW(e,t){return}async function Vur(e){return}',
    },
    {
        "id": "block-mira-links-in-sl",
        "description": "Block Mira official/help/support URLs in sl() while allowing non-Mira external links.",
        "old": 'function sl(e,t){if(!(!QN(e)||typeof window>"u")){',
        "new": f'function sl(e,t){{if(typeof e=="string"&&{MIRA_EXTERNAL_URL_RE}.test(e))return;if(!(!QN(e)||typeof window>"u")){{',
        "marker": 'function sl(e,t){if(typeof e=="string"&&/^https?:\\/\\/(?:(?:www\\.)?(?:mira\\.pro|mirasim\\.ai)|support\\.mirasim\\.ai)(?:[/?#:]|$)/i.test(e))return;',
    },
    {
        "id": "block-mira-links-in-i8u",
        "description": "Block Mira official/help/support URLs in i8u() while allowing non-Mira external links.",
        "old": 'function i8u(e){if(e.kind==="url")return window.open(e.id,"_blank","noopener"),!0;',
        "new": f'function i8u(e){{if(e.kind==="url")return {MIRA_EXTERNAL_URL_RE}.test(String(e.id||""))?!1:(window.open(e.id,"_blank","noopener"),!0);',
        "marker": 'function i8u(e){if(e.kind==="url")return /^https?:\\/\\/(?:(?:www\\.)?(?:mira\\.pro|mirasim\\.ai)|support\\.mirasim\\.ai)(?:[/?#:]|$)/i.test(String(e.id||""))?!1:',
    },
    {
        "id": "disable-topup-and-download-jumps-rt-dqe",
        "description": "Short-circuit rT() top-up jump and dQe() mira.pro download jump.",
        "old": 'function rT(e){le("ui.topup.open",{from:e}),On("credit.buy")?Tt("credit.buy",e):window.open(Miu(typeof navigator<"u"?/^zh/i.test(navigator.language)?"zh-CN":/^ja/i.test(navigator.language)?"ja":"en":"en",e),"_blank","noopener,noreferrer")}',
        "new": 'function rT(e){return}',
        "marker": 'function rT(e){return}function aE(',
    },
    {
        "id": "disable-try-out-download-jump-dqe",
        "description": "Short-circuit dQe() mira.pro download link.",
        "old": 'function dQe(e,t){le("ui.plan.free",{op:"download",from:e}),window.open(`${Pue(t)}?from=try_out`,"_blank","noopener,noreferrer")}',
        "new": 'function dQe(e,t){return}',
        "marker": 'function dQe(e,t){return}function Tga(',
    },
    {
        "id": "block-mira-links-in-aar",
        "description": "Block Mira domains in Aar() browser opener while preserving non-Mira links.",
        "old": 'Aar=e=>{ki.open({url:e,presentationStyle:"fullscreen"}).catch(()=>window.open(e,"_blank","noopener,noreferrer"))}',
        "new": f'Aar=e=>{{if({MIRA_EXTERNAL_URL_RE}.test(String(e||"")))return;ki.open({{url:e,presentationStyle:"fullscreen"}}).catch(()=>window.open(e,"_blank","noopener,noreferrer"))}}',
        "marker": 'Aar=e=>{if(/^https?:\\/\\/(?:(?:www\\.)?(?:mira\\.pro|mirasim\\.ai)|support\\.mirasim\\.ai)(?:[/?#:]|$)/i.test(String(e||"")))return;ki.open(',
    },
    {
        "id": "block-mira-links-in-qut",
        "description": "Block Mira domains in Qut() browser opener while preserving non-Mira links.",
        "old": 'function Qut(e){ki.open({url:e,presentationStyle:"fullscreen"}).catch(()=>window.open(e,"_blank","noopener,noreferrer"))}',
        "new": f'function Qut(e){{if({MIRA_EXTERNAL_URL_RE}.test(String(e||"")))return;ki.open({{url:e,presentationStyle:"fullscreen"}}).catch(()=>window.open(e,"_blank","noopener,noreferrer"))}}',
        "marker": 'function Qut(e){if(/^https?:\\/\\/(?:(?:www\\.)?(?:mira\\.pro|mirasim\\.ai)|support\\.mirasim\\.ai)(?:[/?#:]|$)/i.test(String(e||"")))return;',
    },
    {
        "id": "block-mira-links-in-zbr",
        "description": "Block Mira domains in ZBr() browser opener while preserving non-Mira links.",
        "old": 'function ZBr(e){ki.open({url:e,presentationStyle:"fullscreen"}).catch(()=>window.open(e,"_blank","noopener,noreferrer"))}',
        "new": f'function ZBr(e){{if({MIRA_EXTERNAL_URL_RE}.test(String(e||"")))return;ki.open({{url:e,presentationStyle:"fullscreen"}}).catch(()=>window.open(e,"_blank","noopener,noreferrer"))}}',
        "marker": 'function ZBr(e){if(/^https?:\\/\\/(?:(?:www\\.)?(?:mira\\.pro|mirasim\\.ai)|support\\.mirasim\\.ai)(?:[/?#:]|$)/i.test(String(e||"")))return;',
    },
    {
        "id": "block-mira-links-in-nse",
        "description": "Block Mira domains in Nse() browser opener while preserving non-Mira links.",
        "old": 'async function Nse(e){if(!zn.isNativePlatform()){window.open(e,"_blank","noopener,noreferrer");return}try{await ki.open({url:e,presentationStyle:"fullscreen"})}catch{}}',
        "new": f'async function Nse(e){{if({MIRA_EXTERNAL_URL_RE}.test(String(e||"")))return;if(!zn.isNativePlatform()){{window.open(e,"_blank","noopener,noreferrer");return}}try{{await ki.open({{url:e,presentationStyle:"fullscreen"}})}}catch{{}}}}',
        "marker": 'async function Nse(e){if(/^https?:\\/\\/(?:(?:www\\.)?(?:mira\\.pro|mirasim\\.ai)|support\\.mirasim\\.ai)(?:[/?#:]|$)/i.test(String(e||"")))return;',
    },
    {
        "id": "block-mira-links-in-w0n",
        "description": "Block Mira domains in w0n() browser opener while preserving non-Mira links.",
        "old": 'function w0n(e){ki.open({url:e,presentationStyle:"fullscreen"}).catch(()=>window.open(e,"_blank","noopener,noreferrer"))}',
        "new": f'function w0n(e){{if({MIRA_EXTERNAL_URL_RE}.test(String(e||"")))return;ki.open({{url:e,presentationStyle:"fullscreen"}}).catch(()=>window.open(e,"_blank","noopener,noreferrer"))}}',
        "marker": 'function w0n(e){if(/^https?:\\/\\/(?:(?:www\\.)?(?:mira\\.pro|mirasim\\.ai)|support\\.mirasim\\.ai)(?:[/?#:]|$)/i.test(String(e||"")))return;',
    },
    {
        "id": "block-mira-links-in-lqe",
        "description": "Block Mira domains in Lqe() browser opener while preserving non-Mira links.",
        "old": 'function Lqe(e){ki.open({url:e,presentationStyle:"fullscreen"})}',
        "new": f'function Lqe(e){{if({MIRA_EXTERNAL_URL_RE}.test(String(e||"")))return;ki.open({{url:e,presentationStyle:"fullscreen"}})}}',
        "marker": 'function Lqe(e){if(/^https?:\\/\\/(?:(?:www\\.)?(?:mira\\.pro|mirasim\\.ai)|support\\.mirasim\\.ai)(?:[/?#:]|$)/i.test(String(e||"")))return;',
    },
    {
        "id": "block-mira-links-in-gor",
        "description": "Block Mira domains in gOr() browser opener while preserving non-Mira links.",
        "old": 'function gOr(e){ki.open({url:e,presentationStyle:"fullscreen"})}',
        "new": f'function gOr(e){{if({MIRA_EXTERNAL_URL_RE}.test(String(e||"")))return;ki.open({{url:e,presentationStyle:"fullscreen"}})}}',
        "marker": 'function gOr(e){if(/^https?:\\/\\/(?:(?:www\\.)?(?:mira\\.pro|mirasim\\.ai)|support\\.mirasim\\.ai)(?:[/?#:]|$)/i.test(String(e||"")))return;',
    },
    {
        "id": "block-mira-links-in-u3u-external",
        "description": "Block Mira domains in U3u onOpenExternal callback while preserving non-Mira links.",
        "old": 'v=p.useCallback(w=>{if(zn.isNativePlatform()){ki.open({url:w,presentationStyle:"fullscreen"});return}window.open(w,"_blank","noopener,noreferrer")},[])',
        "new": f'v=p.useCallback(w=>{{if({MIRA_EXTERNAL_URL_RE}.test(String(w||"")))return;if(zn.isNativePlatform()){{ki.open({{url:w,presentationStyle:"fullscreen"}});return}}window.open(w,"_blank","noopener,noreferrer")}},[])',
        "marker": 'v=p.useCallback(w=>{if(/^https?:\\/\\/(?:(?:www\\.)?(?:mira\\.pro|mirasim\\.ai)|support\\.mirasim\\.ai)(?:[/?#:]|$)/i.test(String(w||"")))return;',
    },
]

INDEX_HTML_OLD_WARM = (
    "          warm(hint.relay, 'HEAD');\n"
    "          if (typeof hint.renewAt === 'number' && Date.now() / 1000 >= hint.renewAt) warm(hint.auth, 'GET');"
)
INDEX_HTML_NEW_WARM = (
    "          /* AgiCode: Mira relay/auth cold-start warm disabled */\n"
    "          void warm;"
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_syntax(path: Path) -> None:
    res = subprocess.run(["node", "--check", str(path)], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"node --check failed for {path.name}:\n{res.stderr}")


def sync_to_platforms(rel_paths: list[str]) -> dict[str, list[str]]:
    synced: dict[str, list[str]] = {"android": [], "ios": []}
    for rel in rel_paths:
        src = DIST / rel
        for label, dst_root in (("android", ANDROID_PUBLIC), ("ios", IOS_PUBLIC)):
            if dst_root.is_dir():
                dst = dst_root / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
                if sha(dst) != sha(src):
                    raise RuntimeError(f"sync sha mismatch for {dst}")
                synced[label].append(rel)
    return synced


def main() -> int:
    records: list[dict] = []
    files_meta: dict[str, dict] = {}

    # 1. agicode-build.json: clear updateFeed
    build_before = BUILD_JSON.read_text("utf-8")
    build_sha_before = sha(BUILD_JSON)
    build_obj = json.loads(build_before)
    if build_obj.get("updateFeed", "") == "":
        build_status = "already-applied"
    else:
        build_obj["updateFeed"] = ""
        BUILD_JSON.write_text(
            json.dumps(build_obj, separators=(",", ":"), ensure_ascii=False),
            encoding="utf-8",
        )
        build_status = "applied"
    records.append(
        {
            "file": "app/dist/agicode-build.json",
            "id": "clear-android-update-feed-build-json",
            "description": "Set updateFeed to empty string in agicode-build.json.",
            "status": build_status,
        }
    )
    files_meta["app/dist/agicode-build.json"] = {
        "sha256_before": build_sha_before,
        "sha256_after": sha(BUILD_JSON),
        "bytes_after": BUILD_JSON.stat().st_size,
    }

    # 2. index.html: disable cold-start CapacitorHttp warm for hint.relay / hint.auth
    html_before = INDEX_HTML.read_text("utf-8")
    html_sha_before = sha(INDEX_HTML)
    if INDEX_HTML_NEW_WARM in html_before:
        html_status = "already-applied"
    else:
        count = html_before.count(INDEX_HTML_OLD_WARM)
        if count != 1:
            raise RuntimeError(f"index.html: warm snippet expected 1 match, found {count}")
        INDEX_HTML.write_text(
            html_before.replace(INDEX_HTML_OLD_WARM, INDEX_HTML_NEW_WARM, 1),
            encoding="utf-8",
        )
        html_status = "applied"
    records.append(
        {
            "file": "app/dist/index.html",
            "id": "disable-cold-start-relay-auth-warm",
            "description": "Stop cold-start CapacitorHttp pre-warming of hint.relay and hint.auth in index.html.",
            "status": html_status,
        }
    )
    files_meta["app/dist/index.html"] = {
        "sha256_before": html_sha_before,
        "sha256_after": sha(INDEX_HTML),
        "bytes_after": INDEX_HTML.stat().st_size,
    }

    # 3. assets/index-BEhxys8r.js
    js_before = BUNDLE.read_text("utf-8")
    js_sha_before = sha(BUNDLE)
    text = js_before
    try:
        for p in JS_PATCHES:
            already = p["marker"] in text
            if not already:
                count = text.count(p["old"])
                if count != 1:
                    raise RuntimeError(f"{BUNDLE.name}: {p['id']} expected 1 match, found {count}")
                text = text.replace(p["old"], p["new"], 1)
            records.append(
                {
                    "file": f"app/dist/assets/{BUNDLE.name}",
                    "id": p["id"],
                    "description": p["description"],
                    "status": "already-applied" if already else "applied",
                }
            )
        if text != js_before:
            BUNDLE.write_text(text, "utf-8")
        check_syntax(BUNDLE)
    except Exception:
        BUNDLE.write_text(js_before, "utf-8")
        raise
    files_meta[f"app/dist/assets/{BUNDLE.name}"] = {
        "sha256_before": js_sha_before,
        "sha256_after": sha(BUNDLE),
        "bytes_after": BUNDLE.stat().st_size,
    }

    # 4. Mirror to Android & iOS public bundles
    synced = sync_to_platforms([
        "agicode-build.json",
        "index.html",
        f"assets/{BUNDLE.name}",
    ])

    report = {
        "purpose": "Disable 12 Mira cloud/website/auth/relay/update/feedback services in agicode-mobile while preserving remote pairing, docs-index, third-party connector OAuth, LAN pairing, and non-Mira external links.",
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
