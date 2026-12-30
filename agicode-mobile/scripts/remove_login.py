#!/usr/bin/env python3
"""Remove AgiCode platform sign-in UI and client-side login gates from agicode-mobile/app/dist.

All patches are explicit, single-match, and idempotence-checked. Only the active bundle
under agicode-mobile/app/dist is modified; decompiled archives remain untouched.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUNDLE = ROOT / "app" / "dist" / "assets" / "index-BEhxys8r.js"
REPORT = ROOT / "reports" / "login-removal-patch.json"

PATCHES = [
    {
        "id": "kkr-allow-boot-connect-without-login",
        "description": "Allow boot-time auto-connection to already-paired local hosts without platform sign-in.",
        "old": 'v=F&&l?Ebs({host:F,read:()=>A.read(),commit:y=>{A.write(y),E?.(y),eh(e,y)},gatewaySession:s7t(e),personalGrant:MDs(e),...o?{installId:o}:{}}):null;',
        "new": 'v=F?Ebs({host:F,read:()=>A.read(),commit:y=>{A.write(y),E?.(y),eh(e,y)},gatewaySession:s7t(e),personalGrant:MDs(e),...o?{installId:o}:{}}):null;',
        "marker": 'v=F?Ebs({host:F,read:()=>A.read(),commit:y=>{A.write(y),E?.(y),eh(e,y)},gatewaySession:s7t(e),personalGrant:MDs(e),...o?{installId:o}:{}}):null;',
    },
    {
        "id": "xwr-allow-switch-host-without-login",
        "description": "Remove !m.current login gate in host switching/connecting callback P.",
        "old": 'ge&&m.current&&m3n("switch"),!ge||!m.current){b.current=null,x(null),zet(null);return}',
        "new": 'ge&&m.current&&m3n("switch"),!ge){b.current=null,x(null),zet(null);return}',
        "marker": 'ge&&m.current&&m3n("switch"),!ge){b.current=null,x(null),zet(null);return}',
    },
    {
        "id": "xwr-allow-deeplink-pair-without-login",
        "description": "Allow agicode:// deep-link pairing codes without requiring platform sign-in first.",
        "old": 'if(!m.current){X.getState().toast(D("mobile.pair.signInFirst"),!1);return}',
        "new": 'if(!1){X.getState().toast(D("mobile.pair.signInFirst"),!1);return}',
        "marker": 'if(!1){X.getState().toast(D("mobile.pair.signInFirst"),!1);return}',
    },
    {
        "id": "xwr-render-pair-home-no-login-wall",
        "description": "Bypass full-screen login wall iat in XWr and go directly to code/QR pairing zCs or main chat Zqr.",
        "old": (
            'let ve;return h?!K||!g?ve=s.jsx(Yqe,{...ie,pairing:!0,children:w?s.jsx(iat,{t:D,kv:n,deviceName:xw(),onPaired:U,onUseCode:()=>k(!1)}):s.jsx(zCs,{t:D,onPaired:U,onUseAccount:()=>k(!0)})})'
            ':g.client?ve=s.jsx(Zqr,{t:D,locale:y,kv:n,onUnreached:ce,onDirectory:xe,active:K,client:g.client,hosts:c,onSwitchHost:$,onForgetHost:q,onRenameHost:G,onCloudTitle:ee,onAddPair:z,onHeal:W,cache:r,notifyPrefs:S,onNotifyPref:N,updatePrefs:T,onUpdatePref:R,updater:L},F)'
            ':ve=s.jsx(Yqe,{...ie,pairing:!1,children:({repair:re})=>s.jsx("div",{className:"m-safe-top m-safe-bottom flex h-full items-center justify-center px-6",children:s.jsxs("div",{className:"m-group w-full max-w-sm p-5 text-center","data-mobile-unavailable":g.needsUpdate?"needs-update":"failed",children:[s.jsx("div",{className:"m-headline font-semibold text-fg",children:D("mobile.err.unavailableTitle")}),s.jsxs("div",{className:"m-body mt-2 text-fg-3",children:[D(g.needsUpdate?"mobile.pair.err.needs-update":"mobile.err.unavailableDesc"),g.detail?s.jsx("span",{className:"m-mono mt-1 block text-fg-5",children:g.detail}):null]}),s.jsxs("div",{className:"mt-4 flex items-center justify-center gap-2",children:[g.needsUpdate&&s.jsx(ae,{variant:"primary",size:"sm",onClick:re,children:D("mobile.err.repair")}),s.jsx(ae,{variant:"danger",size:"sm",onClick:()=>q(K.id),children:D("mobile.settings.forget")})]})]})})})'
            ':ve=s.jsx(Yqe,{...ie,hosts:Gj,activeHostId:null,machines:!1,pairing:!0,children:s.jsx(iat,{t:D,kv:n,deviceName:xw(),onPaired:U,onUseCode:()=>k(!1)})}),'
        ),
        "new": (
            'let ve;return !K||!g?ve=s.jsx(Yqe,{...ie,pairing:!0,children:s.jsx(zCs,{t:D,onPaired:U})})'
            ':g.client?ve=s.jsx(Zqr,{t:D,locale:y,kv:n,onUnreached:ce,onDirectory:xe,active:K,client:g.client,hosts:c,onSwitchHost:$,onForgetHost:q,onRenameHost:G,onCloudTitle:ee,onAddPair:z,onHeal:W,cache:r,notifyPrefs:S,onNotifyPref:N,updatePrefs:T,onUpdatePref:R,updater:L},F)'
            ':ve=s.jsx(Yqe,{...ie,pairing:!1,children:({repair:re})=>s.jsx("div",{className:"m-safe-top m-safe-bottom flex h-full items-center justify-center px-6",children:s.jsxs("div",{className:"m-group w-full max-w-sm p-5 text-center","data-mobile-unavailable":g.needsUpdate?"needs-update":"failed",children:[s.jsx("div",{className:"m-headline font-semibold text-fg",children:D("mobile.err.unavailableTitle")}),s.jsxs("div",{className:"m-body mt-2 text-fg-3",children:[D(g.needsUpdate?"mobile.pair.err.needs-update":"mobile.err.unavailableDesc"),g.detail?s.jsx("span",{className:"m-mono mt-1 block text-fg-5",children:g.detail}):null]}),s.jsxs("div",{className:"mt-4 flex items-center justify-center gap-2",children:[g.needsUpdate&&s.jsx(ae,{variant:"primary",size:"sm",onClick:re,children:D("mobile.err.repair")}),s.jsx(ae,{variant:"danger",size:"sm",onClick:()=>q(K.id),children:D("mobile.settings.forget")})]})]})})}),'
        ),
        "marker": 'let ve;return !K||!g?ve=s.jsx(Yqe,{...ie,pairing:!0,children:s.jsx(zCs,{t:D,onPaired:U})})',
    },
    {
        "id": "qcs-always-render-code-pairing-sheet",
        "description": "Always render code/QR pairing sheet zCs (without onUseAccount) regardless of sheet route.",
        "old": 'const h=d!=="code"?s.jsx(iat,{t:e,kv:t,deviceName:xw(),asSheet:!0,purpose:d==="account"?"spaces":d,onClose:i,onUseCode:()=>r("code"),onPaired:async f=>{await u(f),(a??i)()}}):s.jsx(zCs,{t:e,asSheet:!0,onClose:i,onPaired:u,onUseAccount:o?i:()=>r("account"),onSuccess:a??i});',
        "new": 'const h=s.jsx(zCs,{t:e,asSheet:!0,onClose:i,onPaired:u,onSuccess:a??i});',
        "marker": 'const h=s.jsx(zCs,{t:e,asSheet:!0,onClose:i,onPaired:u,onSuccess:a??i});',
    },
    {
        "id": "yqe-strip-account-pair-prop",
        "description": "Do not pass onAccountPair from shell wrapper Yqe into settings drawer sWr.",
        "old": 'onAddPair:C.open("code"),onAccountPair:a?()=>v(!1):C.open("account"),kv:l,',
        "new": 'onAddPair:C.open("code"),onAccountPair:void 0,kv:l,',
        "marker": 'onAddPair:C.open("code"),onAccountPair:void 0,kv:l,',
    },
    {
        "id": "disable-iat-login-screen",
        "description": "Make platform sign-in screen component iat render nothing as a fallback guard.",
        "old": 'function iat({t:e,kv:t,deviceName:n,onPaired:u,onUseCode:a,asSheet:o=!1,purpose:r="spaces",onClose:i}){',
        "new": 'function iat({t:e,kv:t,deviceName:n,onPaired:u,onUseCode:a,asSheet:o=!1,purpose:r="spaces",onClose:i}){return null;',
        "marker": 'function iat({t:e,kv:t,deviceName:n,onPaired:u,onUseCode:a,asSheet:o=!1,purpose:r="spaces",onClose:i}){return null;',
    },
    {
        "id": "disable-s9s-account-card",
        "description": "Hide platform account/sign-in card S9s in settings drawers and root pages.",
        "old": 'function S9s({t:e,state:t,onOpen:n,onSignIn:u}){',
        "new": 'function S9s({t:e,state:t,onOpen:n,onSignIn:u}){return null;',
        "marker": 'function S9s({t:e,state:t,onOpen:n,onSignIn:u}){return null;',
    },
    {
        "id": "disable-gys-cloud-signin-card",
        "description": "Hide cloud sign-in card Gys in host lists and machine switchers.",
        "old": 'function Gys({t:e,onSignIn:t}){',
        "new": 'function Gys({t:e,onSignIn:t}){return null;',
        "marker": 'function Gys({t:e,onSignIn:t}){return null;',
    },
    {
        "id": "j9r-replace-signin-action-with-switch",
        "description": "Replace signed-out sign-in CTA in disconnect error card j9r with switch machine action.",
        "old": 's.jsx(ae,{variant:"primary",size:"lg",className:lh,onClick:k?l:c,children:u(k?"mobile.err.signIn":"mobile.err.switchMachine")})',
        "new": 's.jsx(ae,{variant:"primary",size:"lg",className:lh,onClick:c,children:u("mobile.err.switchMachine")})',
        "marker": 's.jsx(ae,{variant:"primary",size:"lg",className:lh,onClick:c,children:u("mobile.err.switchMachine")})',
    },
    {
        "id": "bzr-hide-cloud-linked-entry",
        "description": "Hide cloud-only Linked Accounts row in connected settings root Bzr.",
        "old": 'onClick:()=>n.push("agents"),hook:"agents"}),s.jsx(ui,{glyph:s.jsx(Hc,{...Ig}),label:t("mobile.linked.title"),onClick:()=>n.push("linked"),hook:"linked"}),s.jsx(ui,{glyph:s.jsx(tg,{...Ig}),',
        "new": 'onClick:()=>n.push("agents"),hook:"agents"}),null,s.jsx(ui,{glyph:s.jsx(tg,{...Ig}),',
        "marker": 'onClick:()=>n.push("agents"),hook:"agents"}),null,s.jsx(ui,{glyph:s.jsx(tg,{...Ig}),',
    },
    {
        "id": "bzr-hide-labs-leaderboard-entry",
        "description": "Hide Labs row in connected settings root Bzr since it only hosts the cloud leaderboard.",
        "old": 'onClick:()=>n.push("appearance"),hook:"appearance"}),s.jsx(ui,{glyph:s.jsx(eEe,{...Ig}),label:t("mobile.settings.labs"),onClick:()=>n.push("labs"),hook:"labs"})]}),',
        "new": 'onClick:()=>n.push("appearance"),hook:"appearance"}),null]}),',
        "marker": 'onClick:()=>n.push("appearance"),hook:"appearance"}),null]}),',
    },
    {
        "id": "for-strip-signin-callback",
        "description": "Do not propagate onSignIn button handlers inside FOr/xOr/bOr/fOr linked-account views.",
        "old": 'function FOr({t:e,client:t,onSignIn:n}){return s.jsxs("div",{className:"flex flex-col",children:[s.jsx("p",{className:"m-sub truncate px-1 text-fg-4",title:e("mobile.linked.intro"),children:e("mobile.linked.intro")}),s.jsx(xOr,{t:e,onSignIn:n}),s.jsx(bOr,{t:e,client:t,onSignIn:n}),s.jsxs("div",{className:lvt,children:[s.jsx(sr,{children:e("mobile.linked.other")}),s.jsx(ys,{children:s.jsx(fOr,{t:e,onSignIn:n})})]})]})}',
        "new": 'function FOr({t:e,client:t}){return s.jsxs("div",{className:"flex flex-col",children:[s.jsx("p",{className:"m-sub truncate px-1 text-fg-4",title:e("mobile.linked.intro"),children:e("mobile.linked.intro")}),s.jsx(xOr,{t:e}),s.jsx(bOr,{t:e,client:t}),s.jsxs("div",{className:lvt,children:[s.jsx(sr,{children:e("mobile.linked.other")}),s.jsx(ys,{children:s.jsx(fOr,{t:e})})]})]})}',
        "marker": 'function FOr({t:e,client:t}){return s.jsxs("div",{className:"flex flex-col",children:[s.jsx("p",{className:"m-sub truncate px-1 text-fg-4",title:e("mobile.linked.intro"),children:e("mobile.linked.intro")}),s.jsx(xOr,{t:e}),s.jsx(bOr,{t:e,client:t}),',
    },
    {
        "id": "l9s-hide-signed-out-model-improvement",
        "description": "Only render account-bound model improvement toggle in privacy settings L9s when an account exists.",
        "old": 'return s.jsxs(s.Fragment,{children:[s.jsxs(ys,{children:[s.jsxs(En,{children:[s.jsxs("span",{className:"min-w-0 flex-1",children:[s.jsxs("span",{className:"m-headline flex flex-wrap items-center gap-1.5 text-fg",children:[s.jsx("span",{children:e("privacy.modelImprovement")})',
        "new": 'return s.jsxs(s.Fragment,{children:[s.jsxs(ys,{children:[d&&s.jsxs(En,{children:[s.jsxs("span",{className:"min-w-0 flex-1",children:[s.jsxs("span",{className:"m-headline flex flex-wrap items-center gap-1.5 text-fg",children:[s.jsx("span",{children:e("privacy.modelImprovement")})',
        "marker": 'return s.jsxs(s.Fragment,{children:[s.jsxs(ys,{children:[d&&s.jsxs(En,{children:[s.jsxs("span",{className:"min-w-0 flex-1",children:[s.jsxs("span",{className:"m-headline flex flex-wrap items-center gap-1.5 text-fg",children:[s.jsx("span",{children:e("privacy.modelImprovement")})',
    },
    {
        "id": "disable-elr-leaderboard",
        "description": "Disable cloud leaderboard settings block ELr.",
        "old": 'function ELr({t:e,locale:t,lbSource:n}){',
        "new": 'function ELr({t:e,locale:t,lbSource:n}){return null;',
        "marker": 'function ELr({t:e,locale:t,lbSource:n}){return null;',
    },
    {
        "id": "disable-iwr-migration-dialog",
        "description": "Disable legacy account migration dialog IWr.",
        "old": 'function IWr({kv:e,t,retired:n=!1}){',
        "new": 'function IWr({kv:e,t,retired:n=!1}){return null;',
        "marker": 'function IWr({kv:e,t,retired:n=!1}){return null;',
    },
    {
        "id": "disable-hwr-cloud-notices",
        "description": "Disable cloud notices fetcher/banner HWr to avoid unnecessary relay.mirasim.ai/notices requests.",
        "old": 'function HWr({kv:e,locale:t,readyForExisting:n=!1,onboarding:u=!1,accountCreatedAt:a=null}){',
        "new": 'function HWr({kv:e,locale:t,readyForExisting:n=!1,onboarding:u=!1,accountCreatedAt:a=null}){return null;',
        "marker": 'function HWr({kv:e,locale:t,readyForExisting:n=!1,onboarding:u=!1,accountCreatedAt:a=null}){return null;',
    },
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    before = BUNDLE.read_text("utf-8")
    before_hash = sha(BUNDLE)
    text = before
    records = []

    for p in PATCHES:
        old, new, marker = p["old"], p["new"], p["marker"]
        already = marker in text
        if not already:
            count_old = text.count(old)
            if count_old != 1:
                raise RuntimeError(f"{BUNDLE.name}: {p['id']} expected exactly 1 match, found {count_old}")
            text = text.replace(old, new, 1)
        records.append(
            {
                "id": p["id"],
                "description": p["description"],
                "status": "already-applied" if already else "applied",
            }
        )

    if text != before:
        BUNDLE.write_text(text, "utf-8")

    # Verify JS syntax with node --check
    check = subprocess.run(["node", "--check", str(BUNDLE)], capture_output=True, text=True)
    if check.returncode != 0:
        BUNDLE.write_text(before, "utf-8")
        raise RuntimeError(f"node --check failed; reverted bundle:\n{check.stderr}")

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    report = {
        "purpose": "Remove AgiCode platform sign-in screens, login gates, and cloud login prompts from agicode-mobile.",
        "bundle": {
            "path": str(BUNDLE.relative_to(ROOT)),
            "sha256_before": before_hash,
            "sha256_after": sha(BUNDLE),
            "bytes_after": BUNDLE.stat().st_size,
            "syntax_check": "ok",
        },
        "patches": records,
    }
    REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{BUNDLE.name}: {before_hash[:16]} -> {sha(BUNDLE)[:16]} (syntax ok)")
    print(json.dumps({"applied": sum(r["status"] == "applied" for r in records), "already_applied": sum(r["status"] == "already-applied" for r in records), "total": len(records)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
