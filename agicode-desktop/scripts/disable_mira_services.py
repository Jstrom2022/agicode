#!/usr/bin/env python3
"""Disable 12 Mira cloud/website/telemetry/relay/update/feedback services in agicode-desktop.

All patches are explicit, single-match, idempotent, syntax-verified (`node --check`),
and update `app/dist/renderer/integrity.json` across every modified renderer asset & HTML.

Preserved features (not blocked):
- Remote mobile pairing signaling: wss://mirachannel.mirasim.ai/mirachannel/rendezvous
- Pairing enrollment key fetch: GET https://relay.mirasim.ai/v1/machines/enroll-key
- Help docs index: GET https://mirasim.ai/config/docs-index.json
- On-demand backend downloads: cdn-assets.mirasim.ai/mirasim/releases/{agents,voice-kit,dws,...},
  mirasim.ai/trial-demo/v1/*, mirasim.ai/troubleshoot.md
- Third-party connector OAuth callback: https://auth.mirasim.ai/auth/connectors/*
- LAN direct pairing & self-hosted agicode-relay
- Non-Mira external links (e.g. GitHub, third-party docs)
"""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESOURCES = ROOT / "resources"
DIST = ROOT / "app" / "dist"
RENDERER = DIST / "renderer"
ASSETS = RENDERER / "assets"
INTEGRITY = RENDERER / "integrity.json"
SERVER_MAIN = RESOURCES / "server-main.cjs"
MAIN_CJS = DIST / "main.cjs"
REPORT = ROOT / "reports" / "mira-services-disable-patch.json"

MIRA_EXTERNAL_HOST_RE = r"/^(?:www\.)?(?:mira\.pro|mirasim\.ai)$|^support\.mirasim\.ai$/i"
MIRA_EXTERNAL_URL_RE = r"/^https?:\/\/(?:(?:www\.)?(?:mira\.pro|mirasim\.ai)|support\.mirasim\.ai)(?:[/?#:]|$)/i"

# Central backend outbound URL filter injected at Ie() and UR() entrypoints.
# Blocks the 12 disabled Mira services while explicitly preserving enroll-key,
# /auth/connectors/*, on-demand release downloads, docs-index, trial-demo, troubleshoot.md,
# and opt-in endpoints governed by optimize_performance.py.
BACKEND_BLOCK_GUARD_IE = (
    'let _mh=g["hostname"]["toLowerCase"](),_mp=g["pathname"];'
    'if(_mh==="api.pub.mirasim.ai"'
    '||_mh==="mira.pro"||_mh==="www.mira.pro"||_mh==="support.mirasim.ai"'
    '||(_mh==="auth.mirasim.ai"&&!_mp["startsWith"]("/auth/connectors"))'
    '||(_mh==="cdn-assets.mirasim.ai"&&(_mp["startsWith"]("/mirasim/content/")||_mp["startsWith"]("/mirasim/releases/android/")))'
    '||((_mh==="mirasim.ai"||_mh==="www.mirasim.ai")&&_mp!=="/config/docs-index.json"&&!_mp["startsWith"]("/trial-demo/")&&_mp!=="/troubleshoot.md")'
    '||(_mh==="relay.mirasim.ai"&&_mp!=="/v1/machines/enroll-key"&&('
    '_mp==="/feedback"||_mp["startsWith"]("/feedback/")'
    '||_mp==="/notices"||_mp["startsWith"]("/api/auth/handoff")||_mp["startsWith"]("/api/pay/")||_mp["startsWith"]("/api/invite/")'
    '||_mp["startsWith"]("/v1/messages")||_mp["startsWith"]("/v1/responses")||_mp["startsWith"]("/v1/chat/")||_mp["startsWith"]("/v1/images/")||_mp["startsWith"]("/v1/videos")'
    '||_mp["startsWith"]("/v1/limits")||_mp["startsWith"]("/v1/credits/")||_mp["startsWith"]("/v1/pay/")||_mp["startsWith"]("/v1/skylive")||_mp==="/v1/model-roster"'
    '||_mp["startsWith"]("/v1/machines")||_mp["startsWith"]("/v1/mirachannel/")||_mp["startsWith"]("/v2/machines")||_mp["startsWith"]("/v2/gateway/")||_mp==="/v2/runs/records"'
    '||_mp["startsWith"]("/v2/plugins/installed")||_mp["startsWith"]("/v2/plugins/poke")||_mp["startsWith"]("/v2/plugins/reports")||_mp["startsWith"]("/v2/plugins/stats")'
    '))){throw new Error("mira service disabled: "+_mh+_mp)}'
)

BACKEND_BLOCK_GUARD_UR = BACKEND_BLOCK_GUARD_IE.replace('g["hostname"]', 'c["hostname"]').replace('g["pathname"]', 'c["pathname"]')

SERVER_MAIN_PATCHES = [
    {
        "id": "backend-ie-mira-egress-guard",
        "description": "Block outbound HTTP calls in Ie() for all 12 disabled Mira services while preserving enroll-key, connectors OAuth, on-demand downloads, docs-index, trial-demo, and troubleshoot.md.",
        "old": 'async function Ie(b,d={}){d={...d,"headers":qnr(d["headers"])};let f=typeof b=="string"?b:b["toString"](),g;try{g=new URL(f)}catch{return globalThis["fetch"](f,d)}if(!Frt(g))return globalThis["fetch"](f,d);',
        "new": f'async function Ie(b,d={{}}){{d={{...d,"headers":qnr(d["headers"])}};let f=typeof b=="string"?b:b["toString"](),g;try{{g=new URL(f)}}catch{{return globalThis["fetch"](f,d)}}{BACKEND_BLOCK_GUARD_IE}if(!Frt(g))return globalThis["fetch"](f,d);',
        "marker": 'throw new Error("mira service disabled: "+_mh+_mp)}if(!Frt(g))',
    },
    {
        "id": "backend-ur-mira-egress-guard",
        "description": "Block low-level outbound HTTP calls in UR() (used by egress probe Spi/Bot/Xlr) for the 12 disabled Mira services.",
        "old": 'function UR(a,b){let c=new URL(a),d=c["protocol"]==="https:",',
        "new": f'function UR(a,b){{let c=new URL(a);{BACKEND_BLOCK_GUARD_UR}let d=c["protocol"]==="https:",',
        "marker": 'function UR(a,b){let c=new URL(a);let _mh=c["hostname"]',
    },
    {
        "id": "disable-login-providers-probe-rit",
        "description": "Short-circuit Rit() so server never probes auth.mirasim.ai/auth/oauth/providers.",
        "old": 'async function Rit(a){let b;try{b=await Ie(a["replace"](/\\/+$/,"")+"/auth/oauth/providers")}catch{return{"state":"offline"}}',
        "new": 'async function Rit(a){return{"state":"offline"};let b;try{b=await Ie(a["replace"](/\\/+$/,"")+"/auth/oauth/providers")}catch{return{"state":"offline"}}',
        "marker": 'async function Rit(a){return{"state":"offline"};',
    },
    {
        "id": "disable-login-providers-refresh",
        "description": "Keep refreshLoginProviders() strictly offline without contacting auth.mirasim.ai.",
        "old": 'async["refreshLoginProviders"](){let a=Date["now"]();if(a-this["loginProvidersAt"]<H1c)return;this["loginProvidersAt"]=a;let b=await Rit(Ur());',
        "new": 'async["refreshLoginProviders"](){let a=Date["now"]();if(a-this["loginProvidersAt"]<H1c)return;this["loginProvidersAt"]=a;let b={"state":"offline"};',
        "marker": 'this["loginProvidersAt"]=a;let b={"state":"offline"};',
    },
    {
        "id": "disable-feedback-upload-ci",
        "description": "Short-circuit _ci() so user feedback is never posted to relay.mirasim.ai/feedback.",
        "old": 'async function _ci(b,f,g=[]){let h=gM();if(!h)return{"delivered":false,"status":0,"error":"no backend origin configured"};',
        "new": 'async function _ci(b,f,g=[]){return{"delivered":false,"status":0,"error":"feedback disabled"};let h=gM();if(!h)return{"delivered":false,"status":0,"error":"no backend origin configured"};',
        "marker": 'async function _ci(b,f,g=[]){return{"delivered":false,"status":0,"error":"feedback disabled"};',
    },
    {
        "id": "disable-site-handoff-far",
        "description": "Short-circuit far() so getSiteHandoff never requests /api/auth/handoff or returns mira.pro/support.mirasim.ai links.",
        "old": 'async function far(b,c,d){let f=Mui(d);if(!f)return null;',
        "new": 'async function far(b,c,d){return null;let f=Mui(d);if(!f)return null;',
        "marker": 'async function far(b,c,d){return null;',
    },
    {
        "id": "block-mira-open-external-ws",
        "description": "Block openExternal WS requests targeting Mira official/help/support domains while allowing non-Mira URLs.",
        "old": 'case"openExternal":await this["delegate"]["openExternal"]?.(g["url"],f);break;',
        "new": f'case"openExternal":{{let _u;try{{_u=new URL(String(g["url"]??""))}}catch{{}}if(_u&&{MIRA_EXTERNAL_HOST_RE}["test"](_u["hostname"]))break;await this["delegate"]["openExternal"]?.(g["url"],f);break}}',
        "marker": 'case"openExternal":{let _u;try{_u=new URL(String(g["url"]??""))}catch{}if(_u&&/^(?:www\\.)?(?:mira\\.pro|mirasim\\.ai)$|^support\\.mirasim\\.ai$/i["test"](_u["hostname"]))break;',
    },
    {
        "id": "disable-auth-token-refresh-br",
        "description": "Short-circuit br() so background Mira auth token renewal never runs.",
        "old": 'async function br(a={}){if(ane)return a["force"]&&!ane["forced"]?(await ane["promise"]["catch"](()=>null),br(a)):(a["onReauthRequired"]&&ane["onReauth"]["push"](a["onReauthRequired"]),ane["promise"]);',
        "new": 'async function br(a={}){return null;if(ane)return a["force"]&&!ane["forced"]?(await ane["promise"]["catch"](()=>null),br(a)):(a["onReauthRequired"]&&ane["onReauth"]["push"](a["onReauthRequired"]),ane["promise"]);',
        "marker": 'async function br(a={}){return null;',
    },
    {
        "id": "disable-auth-me-oge",
        "description": "Short-circuit Oge() so /auth/me is never queried.",
        "old": 'async function Oge(b,c,d=2e3){let f=new AbortController,g=setTimeout(()=>f["abort"](),d);',
        "new": 'async function Oge(b,c,d=2e3){return{};let f=new AbortController,g=setTimeout(()=>f["abort"](),d);',
        "marker": 'async function Oge(b,c,d=2e3){return{};',
    },
    {
        "id": "disable-auth-profile-refresh-yor",
        "description": "Short-circuit yor() so account profile refresh never contacts auth.mirasim.ai.",
        "old": 'async function yor(a=false){let b=zd();if(!b)return null;',
        "new": 'async function yor(a=false){return null;let b=zd();if(!b)return null;',
        "marker": 'async function yor(a=false){return null;',
    },
    {
        "id": "disable-auth-ready-probe-oit",
        "description": "Short-circuit Oit() so /signin/app and /auth/app-code/status probes never fire.",
        "old": 'async function Oit(a,b,c=Date["now"]()){if(Sor&&c-Sor<J_c)return true;',
        "new": 'async function Oit(a,b,c=Date["now"]()){return false;if(Sor&&c-Sor<J_c)return true;',
        "marker": 'async function Oit(a,b,c=Date["now"]()){return false;',
    },
    {
        "id": "disable-relay-invite-license-methods",
        "description": "Short-circuit relayRedeemInvite and relayPreviewLicense host methods.",
        "old": '["relayRedeemInvite"](a,b){return this["relay"]["redeemInvite"](a,b)}["relayPreviewLicense"](a){return this["relay"]["previewLicense"](a)}',
        "new": '["relayRedeemInvite"](a,b){b?.({"phase":"idle"});return Promise.resolve()}["relayPreviewLicense"](a){return Promise.resolve({"outcome":"error","message":"disabled"})}',
        "marker": '["relayRedeemInvite"](a,b){b?.({"phase":"idle"});return Promise.resolve()}["relayPreviewLicense"](a){return Promise.resolve({"outcome":"error","message":"disabled"})}',
    },
    {
        "id": "disable-platform-relay-sle",
        "description": "Short-circuit sle() so platform AI relay/skylive endpoints are never called.",
        "old": 'async function sle(b,j,k,q,v,w,x="",z){let B=(L,M,N)=>pe(z)?L:Mi(z)?N:M,',
        "new": 'async function sle(b,j,k,q,v,w,x="",z){return{"refused":{"code":"disabled","message":"platform relay disabled"}};let B=(L,M,N)=>pe(z)?L:Mi(z)?N:M,',
        "marker": 'async function sle(b,j,k,q,v,w,x="",z){return{"refused":{"code":"disabled","message":"platform relay disabled"}};',
    },
    {
        "id": "disable-platform-usage-limits-n1c",
        "description": "Short-circuit N1c() so /v1/limits is never queried.",
        "old": 'async function N1c(b,j,k,q){let v=new AbortController,w=setTimeout(()=>v["abort"](),sfi),x=false;',
        "new": 'async function N1c(b,j,k,q){return{"usage":null,"status":"unknown","rateLimited":false,"reached":false,"attempted":false};let v=new AbortController,w=setTimeout(()=>v["abort"](),sfi),x=false;',
        "marker": 'async function N1c(b,j,k,q){return{"usage":null,"status":"unknown","rateLimited":false,"reached":false,"attempted":false};',
    },
    {
        "id": "disable-credit-activity-zoc",
        "description": "Short-circuit zOc() and $ar() so /v1/credits/activity is never queried.",
        "old": 'async function zOc(){let a=Qi()?.["token"];if(!a)return{"ok":false,"reason":"not-signed-in"};',
        "new": 'async function zOc(){return{"ok":false,"reason":"not-signed-in"};let a=Qi()?.["token"];if(!a)return{"ok":false,"reason":"not-signed-in"};',
        "marker": 'async function zOc(){return{"ok":false,"reason":"not-signed-in"};',
    },
    {
        "id": "disable-campaign-pay-link-zar",
        "description": "Short-circuit Zar() so /v1/pay/campaign/my-link is never queried.",
        "old": 'async function Zar(a,b){if(!a||!b)return null;let c;try{c=await Ie(a["replace"](/\\/+$/,"")+"/v1/pay/campaign/my-link",',
        "new": 'async function Zar(a,b){return null;if(!a||!b)return null;let c;try{c=await Ie(a["replace"](/\\/+$/,"")+"/v1/pay/campaign/my-link",',
        "marker": 'async function Zar(a,b){return null;',
    },
    {
        "id": "disable-cloud-attach-predicates",
        "description": "Force RSi() and SFe() to false so Cloud Attach never initializes or attaches.",
        "old": 'function RSi(a,b=Bw()){return!a&&!Cmr(b)}function SFe(a){return a["cloudAttach"]===true}',
        "new": 'function RSi(a,b=Bw()){return false}function SFe(a){return false}',
        "marker": 'function RSi(a,b=Bw()){return false}function SFe(a){return false}',
    },
    {
        "id": "disable-cloud-attach-mirachannel-config-gjp",
        "description": "Short-circuit Gjp() so /v1/mirachannel/config is never requested.",
        "old": 'async function Gjp(b){let f=(b["baseUrl"]??Wr())["replace"](/\\/+$/,""),g=b["fetchImpl"]??Ie,',
        "new": 'async function Gjp(b){return null;let f=(b["baseUrl"]??Wr())["replace"](/\\/+$/,""),g=b["fetchImpl"]??Ie,',
        "marker": 'async function Gjp(b){return null;',
    },
    {
        "id": "disable-set-cloud-attach-handler",
        "description": "Reject setCloudAttach calls without attaching to Mira cloud.",
        "old": '"setCloudAttach":async(b4,b5)=>(b4&&b5?await az["startFresh"]():await az["setEnabled"](b4),b4&&!a5&&(aN||GOt)&&await aU({"enabled":true})["catch"](()=>{}),{"ok":true,"pair":aR()}),',
        "new": '"setCloudAttach":async()=>({"ok":false,"pair":aR(),"error":"cloud attach disabled"}),',
        "marker": '"setCloudAttach":async()=>({"ok":false,"pair":aR(),"error":"cloud attach disabled"}),',
    },
    {
        "id": "disable-gateway-base-url-ect",
        "description": "Force Ect() to return null, disabling /v2/gateway/{model,turn-capability/renew,events,usage-cap}.",
        "old": 'function Ect(a){return((a["AGICODE_MACHINES_URL"]??"")["trim"]()||_s())["replace"](/\\/+$/,"")||null}',
        "new": 'function Ect(a){return null}',
        "marker": 'function Ect(a){return null}',
    },
    {
        "id": "disable-managed-cloud-pod-gpl",
        "description": "Force Gpl() to return null, disabling managed cloud container bootstrap/attest/heartbeat.",
        "old": 'function Gpl(b,c=process["env"],d={}){let f=c["AGICODE_MC2_BOOTSTRAP"]?.["trim"](),g=c["AGICODE_MC2_CONTROL_PLANE"]?.["trim"]();if(!f||!g)return null;',
        "new": 'function Gpl(b,c=process["env"],d={}){return null;let f=c["AGICODE_MC2_BOOTSTRAP"]?.["trim"](),g=c["AGICODE_MC2_CONTROL_PLANE"]?.["trim"]();if(!f||!g)return null;',
        "marker": 'function Gpl(b,c=process["env"],d={}){return null;',
    },
    {
        "id": "disable-invite-signals-noc",
        "description": "Force nOc() to false, disabling /api/invite/{config,signals,me,backfill,shares,nudges,materials}.",
        "old": 'function nOc(a=process["env"]){let b=String(xt("INVITE_SIGNALS",a)??"")["trim"]()["toLowerCase"]();return!(b==="0"||b==="false"||b==="off")}',
        "new": 'function nOc(a=process["env"]){return false}',
        "marker": 'function nOc(a=process["env"]){return false}',
    },
    {
        "id": "disable-plugin-stats-fetch",
        "description": "Short-circuit fetchStats() so /v2/plugins/stats is never queried.",
        "old": 'async["fetchStats"](){let a=this["opts"]["statsUrl"]?.()??_s()+"/v2/plugins/stats",',
        "new": 'async["fetchStats"](){return;let a=this["opts"]["statsUrl"]?.()??_s()+"/v2/plugins/stats",',
        "marker": 'async["fetchStats"](){return;',
    },
    {
        "id": "disable-plugin-installed-reports-vas",
        "description": "Short-circuit Vas() so /v2/plugins/{installed,reports,reports/mine} never upload.",
        "old": 'async function Vas(b,c,d,f){let g=(b["token"]??(()=>qe()["auth"]?.["token"]??null))();if(!g)return{"failure":"signed_out"};',
        "new": 'async function Vas(b,c,d,f){return{"failure":"disabled"};let g=(b["token"]??(()=>qe()["auth"]?.["token"]??null))();if(!g)return{"failure":"signed_out"};',
        "marker": 'async function Vas(b,c,d,f){return{"failure":"disabled"};',
    },
    {
        "id": "disable-plugin-poke-qh",
        "description": "Short-circuit Q_h() so /v2/plugins/poke is never called.",
        "old": 'async function Q_h(b){let c=await isc("submit",b[0]),d;try{d=await Ie(_s()+"/v2/plugins/poke",',
        "new": 'async function Q_h(b){return{"code":1,"json":{"ok":false,"code":"disabled"},"human":["plugin submit disabled"]};let c=await isc("submit",b[0]),d;try{d=await Ie(_s()+"/v2/plugins/poke",',
        "marker": 'async function Q_h(b){return{"code":1,"json":{"ok":false,"code":"disabled"},"human":["plugin submit disabled"]};',
    },
    {
        "id": "disable-backend-ppe-noe",
        "description": "Short-circuit noe() so PPE preview routing is never activated.",
        "old": 'async function noe(a){let b=SQ(a),c=process["env"]["AGICODE_DESKTOP_PPE_FILE"];if(!c||b["baseUrl"]!=="https://relay.mirasim.ai")return nin(b);',
        "new": 'async function noe(a){return nin(SQ(a));let b=SQ(a),c=process["env"]["AGICODE_DESKTOP_PPE_FILE"];if(!c||b["baseUrl"]!=="https://relay.mirasim.ai")return nin(b);',
        "marker": 'async function noe(a){return nin(SQ(a));',
    },
]

MAIN_CJS_PATCHES = [
    {
        "id": "disable-electron-ppe-updater",
        "description": "Force Qf() to false so Electron legacy shell never checks relay.mirasim.ai/v2/machines/ppe.",
        "old": 'Qf=()=>dk["app"]["isPackaged"]&&process["platform"]==="darwin"&&!ot()&&!process["env"]["AGICODE_APP_DIR"]',
        "new": 'Qf=()=>false',
        "marker": 'aN="https://relay.mirasim.ai/v2/machines/ppe",Qf=()=>false,',
    },
    {
        "id": "block-electron-mira-open-external",
        "description": "Block shell.openExternal in xy() for Mira official/help/support domains while preserving non-Mira links.",
        "old": 'async function xy(b,c,d={}){if(typeof b!="string"||!/^https?:\\/\\//i["test"](b))return false;',
        "new": f'async function xy(b,c,d={{}}){{if(typeof b!="string"||!/^https?:\\/\\//i["test"](b))return false;try{{if({MIRA_EXTERNAL_HOST_RE}["test"](new URL(b)["hostname"]))return false}}catch{{return false}}',
        "marker": 'try{if(/^(?:www\\.)?(?:mira\\.pro|mirasim\\.ai)$|^support\\.mirasim\\.ai$/i["test"](new URL(b)["hostname"]))return false}catch{return false}',
    },
]

RENDERER_JS_PATCHES = [
    # --- triage-view-hint-C4eBsY2d.js ---
    {
        "file": "triage-view-hint-C4eBsY2d.js",
        "id": "disable-renderer-content-manifest-ye",
        "description": "Short-circuit yE() so renderer never fetches cdn-assets.mirasim.ai/mirasim/content/manifest.json.",
        "old": 'function yE(){return typeof fetch!="function"?Promise.resolve():(yP&&Date.now()-I4e<Xun||(I4e=Date.now(),yP=(async()=>{const e=await ast(Vun),t=e?Zun(await e.json().catch(()=>null)):null;re("ui.content.fetch",{name:"manifest",ok:!!t}),t&&wD(n=>({...n,manifest:t}))})()),yP)}',
        "new": 'function yE(){return Promise.resolve()}',
        "marker": 'let I4e=0,yP=null;function yE(){return Promise.resolve()}',
    },
    {
        "file": "triage-view-hint-C4eBsY2d.js",
        "id": "disable-connector-cdn-icons-j4r",
        "description": "Make j4r() a no-op so connector icons are never resolved from cdn-assets.mirasim.ai.",
        "old": 'function j4r(e){for(const t of e)t.icon&&PDs.test(t.icon)&&e6t.set(t.id.toLowerCase(),`${EDs}${t.icon}`)}',
        "new": 'function j4r(e){}',
        "marker": 'function j4r(e){}function gV(e){',
    },
    {
        "file": "triage-view-hint-C4eBsY2d.js",
        "id": "clear-brand-mira-cdn-base-ofn",
        "description": "Clear brand-mira CDN base ofn and guard bfn() against empty cdnBase so no CDN or relative 404 media requests occur.",
        "old": 'ofn="https://cdn-assets.mirasim.ai/mirasim/content/brand-mira/v1/",',
        "new": 'ofn="",',
        "marker": 'barTail:"11 エージェント · 60+ プラグイン"}}},ofn="",',
    },
    {
        "file": "triage-view-hint-C4eBsY2d.js",
        "id": "guard-brand-mira-media-player-bfn",
        "description": "Return null in bfn() when cdnBase is empty.",
        "old": 'function bfn({demo:e,cdnBase:t,playLabel:n,expandAria:s,pauseAria:r,fallbackHint:o,fallbackLink:i,onExpand:l,onPlayStart:c,onProgress:d,onLoopComplete:u,onOpenFallback:f}){const p=t.endsWith("/")?t:`${t}/`,',
        "new": 'function bfn({demo:e,cdnBase:t,playLabel:n,expandAria:s,pauseAria:r,fallbackHint:o,fallbackLink:i,onExpand:l,onPlayStart:c,onProgress:d,onLoopComplete:u,onOpenFallback:f}){if(!t)return null;const p=t.endsWith("/")?t:`${t}/`,',
        "marker": 'onLoopComplete:u,onOpenFallback:f}){if(!t)return null;const p=t.endsWith("/")?t:`${t}/`,',
    },
    {
        "file": "triage-view-hint-C4eBsY2d.js",
        "id": "block-mira-links-in-_i",
        "description": "Block Mira official/help/support URLs in _i() while allowing non-Mira external links.",
        "old": 'function _i(e,t){if(!(!qj(e)||typeof window>"u")){',
        "new": f'function _i(e,t){{if(typeof e=="string"&&{MIRA_EXTERNAL_URL_RE}.test(e))return;if(!(!qj(e)||typeof window>"u")){{',
        "marker": 'function _i(e,t){if(typeof e=="string"&&/^https?:\\/\\/(?:(?:www\\.)?(?:mira\\.pro|mirasim\\.ai)|support\\.mirasim\\.ai)(?:[/?#:]|$)/i.test(e))return;',
    },
    {
        "file": "triage-view-hint-C4eBsY2d.js",
        "id": "block-mira-links-in-bbn",
        "description": "Block Mira official/help/support URLs in Bbn() while allowing non-Mira external links.",
        "old": 'function Bbn(e){if(e.kind==="url")return window.open(e.id,"_blank","noopener"),!0;',
        "new": f'function Bbn(e){{if(e.kind==="url")return {MIRA_EXTERNAL_URL_RE}.test(String(e.id||""))?!1:(window.open(e.id,"_blank","noopener"),!0);',
        "marker": 'function Bbn(e){if(e.kind==="url")return /^https?:\\/\\/(?:(?:www\\.)?(?:mira\\.pro|mirasim\\.ai)|support\\.mirasim\\.ai)(?:[/?#:]|$)/i.test(String(e.id||""))?!1:',
    },
    {
        "file": "triage-view-hint-C4eBsY2d.js",
        "id": "disable-topup-download-external-jumps",
        "description": "Disable x0e() top-up jump and hTe() mira.pro download jump.",
        "old": 'function x0e(e){re("ui.topup.open",{from:e}),on("credit.buy")?Lt("credit.buy",e):window.open(nan(typeof navigator<"u"?/^zh/i.test(navigator.language)?"zh-CN":/^ja/i.test(navigator.language)?"ja":"en":"en",e),"_blank","noopener,noreferrer")}',
        "new": 'function x0e(e){return}',
        "marker": 'function x0e(e){return}function u2(e,t){',
    },
    {
        "file": "triage-view-hint-C4eBsY2d.js",
        "id": "disable-try-out-download-jump-hte",
        "description": "Disable hTe() external jump to mira.pro/download.",
        "old": 'function hTe(e,t){re("ui.plan.free",{op:"download",from:e}),window.open(`${$rn(t)}?from=try_out`,"_blank","noopener,noreferrer")}',
        "new": 'function hTe(e,t){return}',
        "marker": 'function hTe(e,t){return}function Hkr(e){',
    },
    # --- nav-history-keys-BscUUl4p.js ---
    {
        "file": "nav-history-keys-BscUUl4p.js",
        "id": "disable-onboarding-config-fetch-vie",
        "description": "Short-circuit vIe() so mira.pro/config/onboarding.json is never fetched (falls back cleanly to bundled defaults).",
        "old": 'async function vIe(e,n,s=fetch){const a=typeof AbortController=="function"?new AbortController:null,',
        "new": 'async function vIe(e,n,s=fetch){return null;const a=typeof AbortController=="function"?new AbortController:null,',
        "marker": 'async function vIe(e,n,s=fetch){return null;',
    },
    {
        "file": "nav-history-keys-BscUUl4p.js",
        "id": "clear-pricing-webp-urls-ml",
        "description": "Clear ml pricing card image URLs so mira.pro/site/pricing/*.webp are never requested.",
        "old": 'const ml={lite:"https://mira.pro/site/pricing/basic.webp",std:"https://mira.pro/site/pricing/pro.webp",pro:"https://mira.pro/site/pricing/max.webp"},',
        "new": 'const ml={lite:"",std:"",pro:""},',
        "marker": 'const ml={lite:"",std:"",pro:""},',
    },
    {
        "file": "nav-history-keys-BscUUl4p.js",
        "id": "disable-site-handoff-open-m9-hbt",
        "description": "Short-circuit m9() and hbt() so mira.pro and support handoff pages are never opened.",
        "old": 'async function m9(e,n){let s=null;if(e){const a=`site-${Math.random().toString(36).slice(2)}`;s=await mt(e,{type:"getSiteHandoff",reqId:a,path:n},"siteHandoff",{match:r=>r.reqId===a,timeoutMs:12e3}).then(r=>r.url,()=>null)}window.open(s??`${Md}${n}`,"_blank","noopener,noreferrer")}async function hbt(e,n){const s=n.startsWith("/?")?n.slice(1):n==="/"?"":n.startsWith("?")?n:"";window.open(`${Md}/support${s}`,"_blank","noopener,noreferrer")}',
        "new": 'async function m9(e,n){return}async function hbt(e,n){return}',
        "marker": 'async function m9(e,n){return}async function hbt(e,n){return}',
    },
    # --- desktop-app-CJB1LVLE.js ---
    {
        "file": "desktop-app-CJB1LVLE.js",
        "id": "remove-help-docs-mira-menu-item",
        "description": "Remove the 'help:docs' menu item pointing to https://mira.pro/docs from IPe() while keeping local tips and setup items.",
        "old": 'function IPe({client:e,t:s,close:n}){return[{key:"help:docs",label:s("help.docs"),onOpen:()=>{n(),H("ui.help.docs",{via:"menu"});const a=z.getState().locale.startsWith("zh");e.post({type:"openExternal",url:`https://mira.pro/docs${a?"/zh":""}/quickstart?ref=app_menu`})},glyph:$s(t.jsxs(t.Fragment,{children:[t.jsx("path",{d:"M12 7v14"}),t.jsx("path",{d:"M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z"})]}))},...Ss("tips.open")?',
        "new": 'function IPe({client:e,t:s,close:n}){return[...Ss("tips.open")?',
        "marker": 'function IPe({client:e,t:s,close:n}){return[...Ss("tips.open")?',
    },
    {
        "file": "desktop-app-CJB1LVLE.js",
        "id": "disable-changelog-external-link",
        "description": "Make changelog click handler us() a no-op instead of opening mira.pro/changelog.",
        "old": 'us=()=>{const qs=`https://mira.pro/changelog?ref=app_version${Wt&&!Wt.includes("-")?`#v${Wt}`:""}`;H("update.notes.open",{version:Wt||""}),ws?n.openExternal(qs):e.post({type:"openExternal",url:qs})},',
        "new": 'us=()=>{},',
        "marker": 'Wt=uU(f,a)??a,us=()=>{},ln=Je?"":',
    },
    {
        "file": "desktop-app-CJB1LVLE.js",
        "id": "clear-forced-update-download-url-gre",
        "description": "Clear GRe download URL and guard openExternal(GRe).",
        "old": 'const GRe="https://mira.pro/download",Wy=',
        "new": 'const GRe="",Wy=',
        "marker": 'const GRe="",Wy=',
    },
    {
        "file": "desktop-app-CJB1LVLE.js",
        "id": "guard-forced-update-download-click",
        "description": "Avoid calling openExternal when GRe is empty.",
        "old": 'we().openExternal(GRe)',
        "new": 'GRe&&we().openExternal(GRe)',
        "marker": 'GRe&&we().openExternal(GRe)',
    },
    # --- bridge-CEX5SJU9.js ---
    {
        "file": "bridge-CEX5SJU9.js",
        "id": "block-mira-links-in-web-bridge-open-external",
        "description": "Block Mira official/help/support URLs in web fallback openExternal while allowing other URLs.",
        "old": 'openExternal:o=>{window.open(o,"_blank","noopener")}',
        "new": f'openExternal:o=>{{if({MIRA_EXTERNAL_URL_RE}.test(String(o||"")))return;window.open(o,"_blank","noopener")}}',
        "marker": 'openExternal:o=>{if(/^https?:\\/\\/(?:(?:www\\.)?(?:mira\\.pro|mirasim\\.ai)|support\\.mirasim\\.ai)(?:[/?#:]|$)/i.test(String(o||"")))return;',
    },
    # --- client-BiJnwlE4.js ---
    {
        "file": "client-BiJnwlE4.js",
        "id": "disable-web-fallback-feedback-rn",
        "description": "Short-circuit web-mode feedback sender rn() so it never posts to /feedback.",
        "old": 'async function rn(e,t,n,r){const o={"content-type":"application/json",accept:"application/json"};',
        "new": 'async function rn(e,t,n,r){return{delivered:!1,status:0,error:"feedback disabled"};const o={"content-type":"application/json",accept:"application/json"};',
        "marker": 'async function rn(e,t,n,r){return{delivered:!1,status:0,error:"feedback disabled"};',
    },
    # --- campaign-dialog-RA3K6Twp.js ---
    {
        "file": "campaign-dialog-RA3K6Twp.js",
        "id": "disable-campaign-dialog-site-handoff",
        "description": "Prevent campaign dialog from issuing getSiteHandoff or opening mira.pro URLs.",
        "old": 'const G=n.useCallback((l,v)=>{const A=`camp-${Date.now().toString(36)}-${Nt+=1}`;Ae(i,{type:"getSiteHandoff",reqId:A,path:l},"siteHandoff",{match:U=>U.reqId===A,timeoutMs:12e3}).then(U=>U.url,()=>null).then(U=>{v()&&H(U??`${V}${l}`)})},[i]);n.useEffect(()=>{if(T||b&&!$)return;let l=!0;return O.current=!1,q.current=null,b?H(`${V}${N}`):G(N,()=>l),()=>{l=!1}},[N,b,$,T,G]);',
        "new": 'const G=n.useCallback(()=>{},[]);n.useEffect(()=>{},[N,b,$,T,G]);',
        "marker": 'const G=n.useCallback(()=>{},[]);n.useEffect(()=>{},[N,b,$,T,G]);',
    },
    # --- page-CLnomEv-.js ---
    {
        "file": "page-CLnomEv-.js",
        "id": "disable-page-brand-and-gift-mira-links",
        "description": "Disable mira.pro brand and gift links inside embedded page template.",
        "old": '<a id="brand" href="https://mira.pro" target="_blank" rel="noopener">',
        "new": '<a id="brand" href="#" rel="noopener">',
        "marker": '<a id="brand" href="#" rel="noopener">',
    },
    {
        "file": "page-CLnomEv-.js",
        "id": "disable-page-brand-onclick",
        "description": "Prevent #brand click from calling openExternal('https://mira.pro').",
        "old": "$('#brand').onclick = (e) => { if (S) { e.preventDefault(); S.ui.openExternal('https://mira.pro') } }",
        "new": "$('#brand').onclick = (e) => { e.preventDefault() }",
        "marker": "$('#brand').onclick = (e) => { e.preventDefault() }",
    },
    {
        "file": "page-CLnomEv-.js",
        "id": "disable-page-gift-open-external",
        "description": "Prevent gift share button from opening mira.pro/gift.",
        "old": "const url = \\`https://mira.pro/gift?from=app&hl=\\${L.slice(0, 2)}#\\${q}\\`; S ? S.ui.openExternal(url) : window.open(url, '_blank', 'noopener')",
        "new": "void q",
        "marker": "if (from) q.set('from', from)\n  void q\n}",
    },
]

# Tightened CSP for all 4 renderer HTML files:
# - Strips mira.pro, cdn-assets.mira.pro, cdn-assets.mirasim.ai, *.pub.mirasim.ai, wss://relay.mirasim.ai
# - Preserves wss://mirachannel.mirasim.ai (remote pairing) and https://mirasim.ai (docs-index.json) in connect-src
HTML_FILES = ["index.html", "quick-voice.html", "screenshot.html", "skylive.html"]
CSP_REPLACEMENTS = [
    (
        "img-src 'self' data: blob: http://127.0.0.1:* http://localhost:* https://*.pub.mirasim.ai https://mirasim.ai https://cdn-assets.mirasim.ai https://mira.pro https://cdn-assets.mira.pro;",
        "img-src 'self' data: blob: http://127.0.0.1:* http://localhost:*;",
    ),
    (
        "media-src 'self' data: blob: agicode-media: http://127.0.0.1:* http://localhost:* https://mirasim.ai https://cdn-assets.mirasim.ai https://mira.pro https://cdn-assets.mira.pro;",
        "media-src 'self' data: blob: agicode-media: http://127.0.0.1:* http://localhost:*;",
    ),
    (
        "connect-src 'self' blob: ws://127.0.0.1:* ws://localhost:* http://127.0.0.1:* http://localhost:* wss://mirachannel.mirasim.ai wss://relay.mirasim.ai https://mirasim.ai https://cdn-assets.mirasim.ai https://mira.pro https://cdn-assets.mira.pro",
        "connect-src 'self' blob: ws://127.0.0.1:* ws://localhost:* http://127.0.0.1:* http://localhost:* wss://mirachannel.mirasim.ai https://mirasim.ai",
    ),
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_syntax(path: Path) -> None:
    res = subprocess.run(["node", "--check", str(path)], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"node --check failed for {path.name}:\n{res.stderr}")


def apply_patch_list(path: Path, rel_label: str, patches: list[dict]) -> tuple[list[dict], str, str]:
    before = path.read_text("utf-8")
    before_sha = sha(path)
    text = before
    records: list[dict] = []
    try:
        for p in patches:
            already = p["marker"] in text
            if not already:
                count = text.count(p["old"])
                if count != 1:
                    raise RuntimeError(
                        f"{rel_label}: {p['id']} expected 1 match, found {count}"
                    )
                text = text.replace(p["old"], p["new"], 1)
            records.append(
                {
                    "file": rel_label,
                    "id": p["id"],
                    "description": p["description"],
                    "status": "already-applied" if already else "applied",
                }
            )
        if text != before:
            path.write_text(text, "utf-8")
        check_syntax(path)
    except Exception:
        path.write_text(before, "utf-8")
        raise
    return records, before_sha, sha(path)


def patch_html_csp() -> tuple[list[dict], dict[str, dict], list[str]]:
    records: list[dict] = []
    files_meta: dict[str, dict] = {}
    touched_rel: list[str] = []
    for name in HTML_FILES:
        path = RENDERER / name
        before = path.read_text("utf-8")
        before_sha = sha(path)
        text = before
        applied_any = False
        for old, new in CSP_REPLACEMENTS:
            if new in text:
                continue
            count = text.count(old)
            if count != 1:
                raise RuntimeError(f"{name}: CSP snippet expected 1 match, found {count}: {old[:60]}")
            text = text.replace(old, new, 1)
            applied_any = True
        if text != before:
            path.write_text(text, "utf-8")
        touched_rel.append(name)
        records.append(
            {
                "file": f"app/dist/renderer/{name}",
                "id": f"tighten-csp-{name}",
                "description": "Remove disabled Mira domains from img-src, media-src, and connect-src while preserving wss://mirachannel.mirasim.ai and https://mirasim.ai in connect-src.",
                "status": "applied" if applied_any else "already-applied",
            }
        )
        files_meta[f"app/dist/renderer/{name}"] = {
            "sha256_before": before_sha,
            "sha256_after": sha(path),
            "bytes_after": path.stat().st_size,
        }
    return records, files_meta, touched_rel


def update_integrity(rel_paths: list[str]) -> dict:
    data = json.loads(INTEGRITY.read_text("utf-8"))
    files = data["files"]
    updated = {}
    for rel in rel_paths:
        target = RENDERER / rel
        entry = {"size": target.stat().st_size, "sha256": sha(target)}
        files[rel] = entry
        updated[rel] = entry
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
    all_records: list[dict] = []
    files_meta: dict[str, dict] = {}
    touched_renderer_rel: list[str] = []

    # 1. Local server (server-main.cjs)
    srv_recs, srv_before, srv_after = apply_patch_list(
        SERVER_MAIN, "resources/server-main.cjs", SERVER_MAIN_PATCHES
    )
    all_records.extend(srv_recs)
    files_meta["resources/server-main.cjs"] = {
        "sha256_before": srv_before,
        "sha256_after": srv_after,
        "bytes_after": SERVER_MAIN.stat().st_size,
    }

    # 2. Legacy Electron shell (app/dist/main.cjs)
    main_recs, main_before, main_after = apply_patch_list(
        MAIN_CJS, "app/dist/main.cjs", MAIN_CJS_PATCHES
    )
    all_records.extend(main_recs)
    files_meta["app/dist/main.cjs"] = {
        "sha256_before": main_before,
        "sha256_after": main_after,
        "bytes_after": MAIN_CJS.stat().st_size,
    }

    # 3. Renderer JS bundles
    by_file: dict[str, list[dict]] = {}
    for p in RENDERER_JS_PATCHES:
        by_file.setdefault(p["file"], []).append(p)
    for filename, patches in by_file.items():
        target = ASSETS / filename
        recs, bsha, asha = apply_patch_list(
            target, f"app/dist/renderer/assets/{filename}", patches
        )
        all_records.extend(recs)
        touched_renderer_rel.append(f"assets/{filename}")
        files_meta[f"app/dist/renderer/assets/{filename}"] = {
            "sha256_before": bsha,
            "sha256_after": asha,
            "bytes_after": target.stat().st_size,
        }

    # 4. Renderer HTML CSP
    html_recs, html_meta, html_rels = patch_html_csp()
    all_records.extend(html_recs)
    files_meta.update(html_meta)
    touched_renderer_rel.extend(html_rels)

    # 5. Integrity manifest recalculation + full verification
    integrity_summary = update_integrity(touched_renderer_rel)

    report = {
        "purpose": "Disable 12 Mira cloud/website/auth/relay/feedback/update/gateway/PPE services in agicode-desktop while preserving remote pairing, docs-index, on-demand downloads, third-party connector OAuth, LAN pairing, and non-Mira external links.",
        "integrity": integrity_summary,
        "files": files_meta,
        "patches": all_records,
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "applied": sum(r["status"] == "applied" for r in all_records),
                "already_applied": sum(r["status"] == "already-applied" for r in all_records),
                "total": len(all_records),
                "integrity_verified_files": integrity_summary["verified_files"],
                "syntax_ok": True,
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
