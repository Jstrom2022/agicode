#!/usr/bin/env python3
"""Remove AgiCode platform sign-in UI, login gates, and feature locks from agicode-desktop.

All patches are explicit, single-match, and idempotence-checked. Only the active desktop
bundle under agicode-desktop/{app,resources} is modified; decompiled archives remain untouched.
Also recalculates app/dist/renderer/integrity.json and verifies JS syntax with node --check.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / "app"
RENDERER = APP / "dist" / "renderer"
ASSETS = RENDERER / "assets"
INTEGRITY = RENDERER / "integrity.json"
RESOURCES = ROOT / "resources"
REPORT = ROOT / "reports" / "login-removal-patch.json"

PATCHES = [
    # --- Existing base patches (kept for idempotence) ---
    {
        "file": "desktop-app-CJB1LVLE.js",
        "id": "skip-first-run-onboarding-login",
        "description": "Force rIe().showOnboarding=false so first launch never opens the sign-in wizard.",
        "old": 'm=n&&!u&&!l&&d==="flow"',
        "new": "m=!1",
        "marker": 'm=!1,f=p.useCallback(()=>{c(!0),o(),s&&r&&s.post({type:"setOnboardingSeen"',
    },
    {
        "file": "desktop-app-CJB1LVLE.js",
        "id": "remove-rail-account-signin-menu",
        "description": "Make the rail account/sign-in menu component $Pe render nothing.",
        "old": "function $Pe({client:e,t:s,onOpenConfig:n}){",
        "new": "function $Pe({client:e,t:s,onOpenConfig:n}){return null;",
        "marker": "function $Pe({client:e,t:s,onOpenConfig:n}){return null;",
    },
    {
        "file": "nav-history-keys-BscUUl4p.js",
        "id": "remove-access-reauth-wall",
        "description": "Make the full-screen sign-in/access wall dwt render nothing.",
        "old": "function dwt({access:e,onDismiss:n,...s}){",
        "new": "function dwt({access:e,onDismiss:n,...s}){return null;",
        "marker": "function dwt({access:e,onDismiss:n,...s}){return null;",
    },
    {
        "file": "nav-history-keys-BscUUl4p.js",
        "id": "remove-signin-panel",
        "description": "Make the AgiCode sign-in/account panel B2 render nothing in settings and other surfaces.",
        "old": "function B2({client:e,copy:n,locale:s,t:a,toast:r,quietReauth:o=!1,via:i}){",
        "new": "function B2({client:e,copy:n,locale:s,t:a,toast:r,quietReauth:o=!1,via:i}){return null;",
        "marker": "function B2({client:e,copy:n,locale:s,t:a,toast:r,quietReauth:o=!1,via:i}){return null;",
    },
    {
        "file": "nav-history-keys-BscUUl4p.js",
        "id": "remove-onboarding-wizard",
        "description": "Make the first-run sign-in wizard iwt render nothing even if invoked by another path.",
        "old": "function iwt({onDone:e,spaces:n,resume:s=!1,...a}){",
        "new": "function iwt({onDone:e,spaces:n,resume:s=!1,...a}){return null;",
        "marker": "function iwt({onDone:e,spaces:n,resume:s=!1,...a}){return null;",
    },
    # --- Extended global login gate & UI removal ---
    {
        "file": "triage-view-hint-C4eBsY2d.js",
        "id": "unlock-global-access-state-ax",
        "description": "Make aX(e) never return 'signin' or 'reauth', lifting all client-side login locks.",
        "old": 'function aX(e){return e?e.login?e.reauthRequired?"reauth":"open":"signin":"loading"}',
        "new": 'function aX(e){return e?"open":"loading"}',
        "marker": 'function aX(e){return e?"open":"loading"}',
    },
    {
        "file": "desktop-app-CJB1LVLE.js",
        "id": "unlock-settings-locked-sections-set",
        "description": "Clear uHe so Models and Usage settings tabs are never locked behind sign-in.",
        "old": 'uHe=new Set(["traffic","models"]);',
        "new": "uHe=new Set;",
        "marker": 'dHe=new Set(["appearance","credit","invite","log","network"]),uHe=new Set;',
    },
    {
        "file": "desktop-app-CJB1LVLE.js",
        "id": "replace-account-with-privacy-in-settings-nav",
        "description": "Remove 'account' from settings sidebar rHe and surface 'privacy' directly instead.",
        "old": 'rHe=["account","inbox","general","system"],bK=new Set(["extensions","computer-use","comms","linked"]),kK={account:"account",quota:"quota",privacy:"account",inbox:"inbox",linked:"account",',
        "new": 'rHe=["inbox","general","privacy","system"],bK=new Set(["extensions","computer-use","comms","linked"]),kK={account:"privacy",quota:"quota",privacy:"privacy",inbox:"inbox",linked:"privacy",',
        "marker": 'rHe=["inbox","general","privacy","system"],bK=new Set(["extensions","computer-use","comms","linked"]),kK={account:"privacy",quota:"quota",privacy:"privacy",',
    },
    {
        "file": "desktop-app-CJB1LVLE.js",
        "id": "unlink-privacy-parent-section",
        "description": "Remove privacy -> account parent mapping in ePe so Privacy renders as a top-level section.",
        "old": 'ePe={privacy:"account",linked:"account",updates:"system",',
        "new": 'ePe={linked:"privacy",updates:"system",',
        "marker": 'ePe={linked:"privacy",updates:"system",',
    },
    {
        "file": "desktop-app-CJB1LVLE.js",
        "id": "add-privacy-label-to-sidebar-map",
        "description": "Ensure sidebar label map PN includes privacy:'menu.privacy'.",
        "old": 'account:"menu.account",inbox:"menu.inbox",general:"menu.general",system:"menu.system"}',
        "new": 'account:"menu.account",privacy:"menu.privacy",inbox:"menu.inbox",general:"menu.general",system:"menu.system"}',
        "marker": 'account:"menu.account",privacy:"menu.privacy",inbox:"menu.inbox",general:"menu.general",system:"menu.system"}',
    },
    {
        "file": "desktop-app-CJB1LVLE.js",
        "id": "map-privacy-search-entry-to-privacy",
        "description": "Point account.privacy search entry to section 'privacy'.",
        "old": '{id:"account.privacy",section:"account",titleKey:"menu.privacy",',
        "new": '{id:"account.privacy",section:"privacy",titleKey:"menu.privacy",',
        "marker": '{id:"account.privacy",section:"privacy",titleKey:"menu.privacy",',
    },
    {
        "file": "desktop-app-CJB1LVLE.js",
        "id": "filter-account-entries-from-settings-search",
        "description": "Hide platform account/sign-out/billing/delete-account entries from settings search fU.",
        "old": 'function fU(e,s,n){return e.id==="system.agicodeQuickVoice"&&!rWe()?!1:xa(e.section,s)&&!(s&&e.cloudHidden)&&!(e.im&&n!==!0)}',
        "new": 'function fU(e,s,n){return(e.id==="account.identity"||e.id==="account.signOut"||e.id==="privacy.delete"||e.id==="account.seats"||e.id==="account.plans"||e.id==="account.redeem"||e.id==="account.credit"||e.section==="account")?!1:e.id==="system.agicodeQuickVoice"&&!rWe()?!1:xa(e.section,s)&&!(s&&e.cloudHidden)&&!(e.im&&n!==!0)}',
        "marker": 'e.id==="account.identity"||e.id==="account.signOut"||e.id==="privacy.delete"',
    },
    {
        "file": "desktop-app-CJB1LVLE.js",
        "id": "pair-guide-default-to-lan-code-view",
        "description": "Default mobile connect guide O4e directly to the login-free LAN QR/code view.",
        "old": 'const d=z(_=>_.locale),u=xA(d),m=It(_=>_.space?.title),f=(s||a?.cloudAttach?.phase==="on"?m:"")||(s?"":a?.machine),[x,h]=p.useState(!1),',
        "new": 'const d=z(_=>_.locale),u=xA(d),m=It(_=>_.space?.title),f=(s||a?.cloudAttach?.phase==="on"?m:"")||(s?"":a?.machine),[x,h]=p.useState(!0),',
        "marker": 'f=(s||a?.cloudAttach?.phase==="on"?m:"")||(s?"":a?.machine),[x,h]=p.useState(!0),',
    },
    {
        "file": "desktop-app-CJB1LVLE.js",
        "id": "pair-dialog-reveal-lan-qr-directly",
        "description": "Remove 'Sign in on phone' step from PairDeviceDialog (_8) and directly display login-free LAN QR/enrollment code.",
        "old": (
            'const N=t.jsx(D4e,{client:n,serverUrl:a,pair:o,publicHost:r,reveal:!!l,t:c,toast:d});'
            'if(l)return t.jsx(O4e,{guide:l,cloud:w,serverUrl:a,pair:o,newDevice:!!k,advanced:N,t:c,toast:d,onClose:s});'
            'const j=w||o?.remoteEnabled===!0||o?.cloudAttach?.enabled===!0&&o.cloudAttach.phase==="on",C=a?`${a}/mirachannel/qr?data=${encodeURIComponent(y3("pair"))}`:null;'
            'return t.jsxs(bt,{open:!0,onClose:s,ariaLabel:c("conn.pair.title"),size:"md",children:[t.jsx(Ct,{title:c("conn.pair.title"),description:c("conn.pair.lead"),onClose:s}),t.jsxs("div",{className:"flex flex-col gap-4","data-pair-device":k?"done":"steps",children:[t.jsxs("div",{className:"grid grid-cols-2 gap-4",children:[t.jsxs("div",{className:"flex flex-col items-center gap-2 rounded-[12px] border border-[var(--edge-subtle)] px-4 pb-4 pt-3.5","data-pair-step":"app",children:[t.jsx("span",{className:"self-start text-[13px] font-semibold text-fg",children:c("conn.pair.stepApp")}),t.jsx(L4e,{src:C,label:c("conn.pair.stepAppHint"),size:140})]}),t.jsxs("div",{className:"flex flex-col gap-2 rounded-[12px] border border-[var(--edge-subtle)] px-4 pb-4 pt-3.5","data-pair-step":j?"sign-in":"remote",children:[t.jsx("span",{className:"text-[13px] font-semibold text-fg",children:c("conn.pair.stepSignIn")}),t.jsx("span",{className:"text-[12px] leading-relaxed text-fg-3",children:x(w?"pair.cloudAccountLine":j?"pair.accountLine":"pair.accountOff")}),!j&&t.jsx("span",{className:"mt-1 flex",children:t.jsx(q,{variant:"primary",size:"sm",onClick:()=>{s(),Qu("personal")},"data-pair-attach":"",children:x("pair.turnOn")})})]})]}),t.jsx("div",{className:"flex h-5 items-center justify-center gap-2 text-[12px]","aria-live":"polite",children:k?t.jsx("span",{className:"font-medium text-[var(--th-ok)]","data-pair-device-arrived":k.name,children:c("conn.pair.connected").replace("{name}",k.name)}):t.jsxs(t.Fragment,{children:[t.jsx(_e,{}),t.jsx("span",{className:"text-fg-4",children:c("conn.pair.waiting")})]})}),!w&&t.jsxs("div",{className:"flex flex-col gap-2 border-t border-[var(--edge-subtle)] pt-3",children:[t.jsxs("button",{type:"button",onClick:()=>m(M=>!M),"aria-expanded":u,className:"flex items-center gap-1 self-start rounded px-1 py-1 text-[12px] text-fg-3 hover:bg-layer-hover","data-pair-advanced":u?"open":"closed",children:[t.jsx(wt,{className:u?"rotate-90":"",size:13,"aria-hidden":"true"}),x("pair.advanced")]}),u&&t.jsxs(t.Fragment,{children:[t.jsx("span",{className:"text-[12px] text-fg-3",children:x("pair.advancedHint")}),N]})]})]})]})'
        ),
        "new": (
            'const N=t.jsx(D4e,{client:n,serverUrl:a,pair:o,publicHost:r,reveal:!0,t:c,toast:d});'
            'if(l)return t.jsx(O4e,{guide:l,cloud:w,serverUrl:a,pair:o,newDevice:!!k,advanced:N,t:c,toast:d,onClose:s});'
            'return t.jsxs(bt,{open:!0,onClose:s,ariaLabel:c("conn.pair.title"),size:"md",children:[t.jsx(Ct,{title:c("conn.pair.title"),description:c("conn.pair.lead"),onClose:s}),t.jsxs("div",{className:"flex flex-col gap-4","data-pair-device":k?"done":"steps",children:[N,t.jsx("div",{className:"flex h-5 items-center justify-center gap-2 text-[12px]","aria-live":"polite",children:k?t.jsx("span",{className:"font-medium text-[var(--th-ok)]","data-pair-device-arrived":k.name,children:c("conn.pair.connected").replace("{name}",k.name)}):t.jsxs(t.Fragment,{children:[t.jsx(_e,{}),t.jsx("span",{className:"text-fg-4",children:c("conn.pair.waiting")})]})})]})]})'
        ),
        "marker": 'const N=t.jsx(D4e,{client:n,serverUrl:a,pair:o,publicHost:r,reveal:!0,t:c,toast:d});if(l)return t.jsx(O4e,',
    },
    {
        "file": "desktop-app-CJB1LVLE.js",
        "id": "hide-cloud-attach-card-o8",
        "description": "Hide login-gated cloud collaboration attach card O8 while keeping local LAN direct pairing intact.",
        "old": "function O8({client:e,pair:s,onManageMembers:n,onOverlay:a}){",
        "new": "function O8({client:e,pair:s,onManageMembers:n,onOverlay:a}){return null;",
        "marker": "function O8({client:e,pair:s,onManageMembers:n,onOverlay:a}){return null;",
    },
    {
        "file": "desktop-app-CJB1LVLE.js",
        "id": "hide-reauth-pill-ype",
        "description": "Make session reauth reminder pill YPe render nothing.",
        "old": "function YPe({t:e}){",
        "new": "function YPe({t:e}){return null;",
        "marker": "function YPe({t:e}){return null;",
    },
    {
        "file": "desktop-app-CJB1LVLE.js",
        "id": "hide-remote-login-sync-wall-jie",
        "description": "Make SSH/remote login-sync blocking wall JIe render nothing.",
        "old": "function JIe({localWsUrl:e,remoteAccess:s,t:n,locale:a,toast:o,onUseLocal:r,onDismiss:i,sshHostId:l}){",
        "new": "function JIe({localWsUrl:e,remoteAccess:s,t:n,locale:a,toast:o,onUseLocal:r,onDismiss:i,sshHostId:l}){return null;",
        "marker": "function JIe({localWsUrl:e,remoteAccess:s,t:n,locale:a,toast:o,onUseLocal:r,onDismiss:i,sshHostId:l}){return null;",
    },
    {
        "file": "desktop-app-CJB1LVLE.js",
        "id": "remove-sidebar-plus-account-jump",
        "description": "Prevent invite/sidebar actions from opening the removed 'account' settings tab.",
        "old": 'if(y==="signIn"){s(),Ce("settings.open","account");return}',
        "new": 'if(y==="signIn"){s();return}',
        "marker": 'if(y==="signIn"){s();return}',
    },
    {
        "file": "desktop-app-CJB1LVLE.js",
        "id": "remove-get-started-plus-benefits-account-jump",
        "description": "Hide get-started Plus benefits button that jumped to 'account' settings.",
        "old": 't.jsx("button",{type:"button",className:"block w-full truncate px-1.5 pb-1 text-left text-[11.5px] text-fg-4 hover:text-fg",title:ct,onClick:()=>{pe("benefits"),Ce("settings.open","account")},children:ct})',
        "new": "null",
        "marker": 'ge("p_net",o("m.gs.plus.net")),null]})',
    },
    {
        "file": "settings-modal-BPAHorAW.js",
        "id": "settings-modal-never-signed-out",
        "description": "Force U=!1 in SettingsModal Fa() so lock icons and locked placeholder pages never render.",
        "old": 'U=ys(n)==="signin",T=tt(n),',
        "new": "U=!1,T=tt(n),",
        "marker": "U=!1,T=tt(n),",
    },
    {
        "file": "settings-modal-BPAHorAW.js",
        "id": "settings-modal-add-privacy-icon",
        "description": "Register privacy icon in settings sidebar icon map ua.",
        "old": "account:e.jsx(Yt,{}),inbox:e.jsx(Wt,{}),general:e.jsx(Vt,{}),system:e.jsx(Gt,{})};",
        "new": "account:e.jsx(Yt,{}),privacy:e.jsx(et,{}),inbox:e.jsx(Wt,{}),general:e.jsx(Vt,{}),system:e.jsx(Gt,{})};",
        "marker": "account:e.jsx(Yt,{}),privacy:e.jsx(et,{}),inbox:e.jsx(Wt,{}),",
    },
    {
        "file": "settings-modal-BPAHorAW.js",
        "id": "settings-modal-redirect-account-to-privacy",
        "description": "Redirect any fallback 'account' section navigation directly to Privacy page Oa.",
        "old": 'case"account":return e.jsx(la,{...Q,hero:!1,onOpenPrivacy:()=>i("privacy"),doors:e.jsx(Ve,{sections:Mn,managed:T,t:s,onSection:i})});case"privacy":return e.jsx(Oa,{pageProps:Q,sharingPart:"links"});',
        "new": 'case"account":case"privacy":return e.jsx(Oa,{pageProps:Q,sharingPart:"links"});',
        "marker": 'case"account":case"privacy":return e.jsx(Oa,{pageProps:Q,sharingPart:"links"});',
    },
    {
        "file": "settings-modal-BPAHorAW.js",
        "id": "settings-modal-hide-signout-card-oa",
        "description": "Make sign-out card component oa render nothing.",
        "old": "function oa({client:t,t:n}){",
        "new": "function oa({client:t,t:n}){return null;",
        "marker": "function oa({client:t,t:n}){return null;",
    },
    {
        "file": "settings-modal-BPAHorAW.js",
        "id": "settings-modal-hide-leaderboard-login-ma",
        "description": "Make cloud leaderboard settings row ma render nothing so signed-out sign-in prompt never shows.",
        "old": "function ma({t,locale:n,onOpenSection:s}){",
        "new": "function ma({t,locale:n,onOpenSection:s}){return null;",
        "marker": "function ma({t,locale:n,onOpenSection:s}){return null;",
    },
    {
        "file": "settings-modal-BPAHorAW.js",
        "id": "settings-modal-hide-signed-out-model-improvement-ye",
        "description": "Hide account-only model improvement row Ye when no platform account exists.",
        "old": "function Ye({accountId:t,t:n,toast:s}){const a=Gn(t),",
        "new": "function Ye({accountId:t,t:n,toast:s}){if(!t)return null;const a=Gn(t),",
        "marker": "function Ye({accountId:t,t:n,toast:s}){if(!t)return null;const a=Gn(t),",
    },
    {
        "file": "aux-app-CR1sboZS.js",
        "id": "aux-app-remove-signin-gate",
        "description": "Remove sign-in blocking gate b=H(_(e)) from auxiliary standalone app windows.",
        "old": "const E=G(i=>i.state!==null),b=H(_(e)),p=$(j&&!b?t:null),",
        "new": "const E=G(i=>i.state!==null),b=!1,p=$(j&&!b?t:null),",
        "marker": "const E=G(i=>i.state!==null),b=!1,p=$(j&&!b?t:null),",
    },
    # --- Local server patches ---
    {
        "base": "resources",
        "file": "server-main.cjs",
        "id": "disable-platform-relay-feature",
        "description": "Force the server relay feature predicate Ti() to false; cloud/platform routing is disabled even if old settings request it.",
        "old": 'function Ti(){let a=xt("RELAY_FEATURE");return b4t(a)||b4t(xt("INTERNAL_FEATURES"))?true:!(iEc(a)||b4t(xt("PUBLIC_BUILD"))||b4t(xt("DISABLE_RELAY_FEATURE")))}',
        "new": "function Ti(){return!1}",
        "marker": "function Ti(){return!1}",
    },
    {
        "base": "resources",
        "file": "server-main.cjs",
        "id": "ignore-stored-platform-token-for-relay",
        "description": "Make Vo() ignore stored auth/manual relay tokens.",
        "old": 'function Vo(a){return a["failover"]["manualKey"]||a["auth"]?.["token"]||""}',
        "new": 'function Vo(a){return""}',
        "marker": 'function Vo(a){return""}',
    },
    {
        "base": "resources",
        "file": "server-main.cjs",
        "id": "ignore-stored-platform-account-token",
        "description": "Make Gu() report no stored AgiCode account token.",
        "old": 'function Gu(a){return a["auth"]?.["token"]||""}',
        "new": 'function Gu(a){return""}',
        "marker": 'function Gu(a){return""}',
    },
    {
        "base": "resources",
        "file": "server-main.cjs",
        "id": "hide-stored-account-from-relay-info",
        "description": "Make the relay info builder dfi ignore any previously stored auth record, so it reports login=null even with an old setting.json.",
        "old": 'let c=Ti(),d=qe(),f=d["auth"],g=f?Lo(f["token"]):null,',
        "new": "let c=Ti(),d=qe(),f=null,g=null,",
        "marker": "let c=Ti(),d=qe(),f=null,g=null,",
    },
    {
        "base": "resources",
        "file": "server-main.cjs",
        "id": "unlock-server-entitlement-d5t",
        "description": "Allow all local server feature entitlements (controlledSpace/Plus checks) without platform login.",
        "old": 'function d5t(a,b){if(!dgr["has"](a))return true;let c=PFe(b);return!hgr(b,c)||c?.["features"]["includes"](a)===true}',
        "new": "function d5t(a,b){return true}",
        "marker": "function d5t(a,b){return true}",
    },
    {
        "base": "resources",
        "file": "server-main.cjs",
        "id": "unlock-server-entitlement-u0i",
        "description": "Never flag local server features as tier-locked in U0i.",
        "old": 'function U0i(a,b){if(!dgr["has"](a))return false;let c=PFe(b);return pgr(b,c)&&c?.["features"]["includes"](a)!==true}',
        "new": "function U0i(a,b){return false}",
        "marker": "function U0i(a,b){return false}",
    },
    {
        "base": "resources",
        "file": "server-main.cjs",
        "id": "noop-server-relay-login-methods",
        "description": "Short-circuit relayLogin/relayEmailCode/relayEmailVerify so server never launches external auth browser flows.",
        "old": '["relayLogin"](a,b,c){return this["relay"]["login"](a,b,c)}["relayEmailCode"](a,b){return this["relay"]["loginEmailSend"](a,b)}["relayEmailVerify"](a,b,c){return this["relay"]["loginEmailVerify"](a,b,c)}',
        "new": '["relayLogin"](a,b,c){b?.({"phase":"idle"});return Promise.resolve()}["relayEmailCode"](a,b){b?.({"phase":"idle"});return Promise.resolve()}["relayEmailVerify"](a,b,c){c?.({"phase":"idle"});return Promise.resolve()}',
        "marker": '["relayLogin"](a,b,c){b?.({"phase":"idle"});return Promise.resolve()}["relayEmailCode"]',
    },
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def update_integrity(modified_renderer_files: list[str]) -> dict:
    data = json.loads(INTEGRITY.read_text("utf-8"))
    files = data.get("files", {})
    updated = {}
    for filename in modified_renderer_files:
        key = f"assets/{filename}"
        target = ASSETS / filename
        entry = {"size": target.stat().st_size, "sha256": sha(target)}
        files[key] = entry
        updated[key] = entry
    data["files"] = files
    INTEGRITY.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    # Verify every listed file in integrity.json matches disk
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
    records = []
    by_file: dict[tuple[str, str], list[dict]] = {}
    for p in PATCHES:
        by_file.setdefault((p.get("base", "app"), p["file"]), []).append(p)

    renderer_files_touched: list[str] = []
    backups: dict[Path, str] = {}

    try:
        for (base, filename), patches in by_file.items():
            path = (ASSETS if base == "app" else RESOURCES) / filename
            before = path.read_text("utf-8")
            backups[path] = before
            before_hash = sha(path)
            text = before
            for p in patches:
                old, new = p["old"], p["new"]
                already = p["marker"] in text
                if not already:
                    count_old = text.count(old)
                    if count_old != 1:
                        raise RuntimeError(
                            f"{filename}: {p['id']} expected exactly one target, found {count_old}"
                        )
                    text = text.replace(old, new, 1)
                records.append(
                    {
                        "file": filename,
                        "base": base,
                        "id": p["id"],
                        "description": p["description"],
                        "status": "already-applied" if already else "applied",
                    }
                )
            if text != before:
                path.write_text(text, "utf-8")
            # Syntax check every touched JS/CJS file
            check = subprocess.run(["node", "--check", str(path)], capture_output=True, text=True)
            if check.returncode != 0:
                raise RuntimeError(f"node --check failed for {filename}:\n{check.stderr}")
            if base == "app":
                renderer_files_touched.append(filename)
            print(filename, before_hash[:16], "->", sha(path)[:16], "(syntax ok)")
    except Exception:
        for p, orig in backups.items():
            p.write_text(orig, "utf-8")
        raise

    integrity_summary = update_integrity(renderer_files_touched)

    report = {
        "purpose": "Remove AgiCode platform sign-in UI, client-side login/reauth walls, settings locks, and server entitlement/login gates from agicode-desktop.",
        "scope": "Desktop renderer assets + local server + integrity.json. Local AI agent/CLI credentials, API keys, and LAN direct mobile pairing remain fully functional.",
        "integrity": integrity_summary,
        "files": {
            f"{base}/{'dist/renderer/assets/' if base == 'app' else ''}{f}": {
                "sha256_after": sha((ASSETS if base == "app" else RESOURCES) / f),
                "bytes_after": ((ASSETS if base == "app" else RESOURCES) / f).stat().st_size,
            }
            for base, f in by_file
        },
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
