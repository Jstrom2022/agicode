#!/usr/bin/env python3
"""Enable persistent system tray and hide-on-close behavior on Windows.

Aligns the Electron Windows desktop build with the native macOS menu-bar
lifecycle:
1. Force persistent tray icon ("show") and hide-to-tray on window close ("tray")
   on win32, ignoring legacy close-action.json / tray-icon.json overrides.
2. Restore the full s8 close-decision logic so closing the last window hides it
   to the tray instead of quitting, while explicit app quit (from tray menu)
   closes all windows and shuts down background services cleanly.
3. Enrich the tray menu & tooltip with local server status, dynamic Show/Hide
   AgiCode toggle, Settings, Restart Local Server, and Quit AgiCode, plus icon
   fallback paths and win32-safe Tray updates (skipping macOS-only setTitle).
4. Synchronize tray state on window show/hide/minimize/restore/closed and local
   server status transitions, and destroy the tray cleanly with a bounded
   shutdown timeout on quit/relaunch.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAIN = ROOT / "app" / "dist" / "main.cjs"
REPORT = ROOT / "reports" / "windows-tray-patch.json"

PATCHES: list[dict[str, object]] = [
    {
        "id": "tray-strings-and-menu-builder",
        "reason": "Add Show/Hide, Settings, Restart Local Server, and local server status strings and menu rows; skip macOS-only Tray.setTitle on win32.",
        "old": [
            (
                'var YV={"en":{"open":a=>"Open "+a,"liveOpen":"Open AgiCode Live (Double-tap \\u2325)","liveClose":"Close AgiCode Live","screenshot":"Take Screenshot","quit":a=>"Quit "+a,"usage":a=>"Usage: "+a,"idle":"No tasks running","tasks":a=>a===1?"1 task running":a+" tasks running","status":{"waiting":"Needs you","running":"Running","queued":"Queued"},"more":a=>a===1?"1 more session":a+" more sessions","untitled":"Untitled session"},"zh-CN":{"open":a=>"\\u6253\\u5F00 "+a,"liveOpen":"\\u6253\\u5F00 AgiCode Live\\uFF08\\u53CC\\u51FB \\u2325\\uFF09","liveClose":"\\u5173\\u95ED AgiCode Live","screenshot":"\\u622A\\u56FE","quit":a=>"\\u9000\\u51FA "+a,"usage":a=>"\\u7528\\u91CF\\uFF1A"+a,"idle":"\\u6CA1\\u6709\\u8FD0\\u884C\\u4E2D\\u7684\\u4EFB\\u52A1","tasks":a=>a+" \\u4E2A\\u4EFB\\u52A1\\u8FD0\\u884C\\u4E2D","status":{"waiting":"\\u7B49\\u4F60\\u5904\\u7406","running":"\\u8FD0\\u884C\\u4E2D","queued":"\\u6392\\u961F\\u4E2D"},"more":a=>"\\u8FD8\\u6709 "+a+" \\u4E2A\\u4F1A\\u8BDD","untitled":"\\u672A\\u547D\\u540D\\u4F1A\\u8BDD"}}'
            ),
        ],
        "new": (
            'var YV={"en":{"open":a=>"Open "+a,"show":a=>"Show "+a,"hide":a=>"Hide "+a,"settings":"Settings\\u2026","restartServer":"Restart Local Server","serverReady":a=>a?"Local server: Running (:"+a+")":"Local server: Running","serverStarting":"Local server: Starting\\u2026","serverRestarting":"Local server: Restarting\\u2026","serverError":"Local server: Error","serverStopped":"Local server: Stopped","liveOpen":"Open AgiCode Live (Double-tap \\u2325)","liveClose":"Close AgiCode Live","screenshot":"Take Screenshot","quit":a=>"Quit "+a,"usage":a=>"Usage: "+a,"idle":"No tasks running","tasks":a=>a===1?"1 task running":a+" tasks running","status":{"waiting":"Needs you","running":"Running","queued":"Queued"},"more":a=>a===1?"1 more session":a+" more sessions","untitled":"Untitled session"},"zh-CN":{"open":a=>"\\u6253\\u5F00 "+a,"show":a=>"\\u663E\\u793A "+a,"hide":a=>"\\u9690\\u85CF "+a,"settings":"\\u8BBE\\u7F6E\\u2026","restartServer":"\\u91CD\\u542F\\u672C\\u5730\\u670D\\u52A1","serverReady":a=>a?"\\u672C\\u5730\\u670D\\u52A1\\uFF1A\\u8FD0\\u884C\\u4E2D (:"+a+")":"\\u672C\\u5730\\u670D\\u52A1\\uFF1A\\u8FD0\\u884C\\u4E2D","serverStarting":"\\u672C\\u5730\\u670D\\u52A1\\uFF1A\\u542F\\u52A8\\u4E2D\\u2026","serverRestarting":"\\u672C\\u5730\\u670D\\u52A1\\uFF1A\\u91CD\\u542F\\u4E2D\\u2026","serverError":"\\u672C\\u5730\\u670D\\u52A1\\uFF1A\\u5F02\\u5E38","serverStopped":"\\u672C\\u5730\\u670D\\u52A1\\uFF1A\\u5DF2\\u505C\\u6B62","liveOpen":"\\u6253\\u5F00 AgiCode Live\\uFF08\\u53CC\\u51FB \\u2325\\uFF09","liveClose":"\\u5173\\u95ED AgiCode Live","screenshot":"\\u622A\\u56FE","quit":a=>"\\u9000\\u51FA "+a,"usage":a=>"\\u7528\\u91CF\\uFF1A"+a,"idle":"\\u6CA1\\u6709\\u8FD0\\u884C\\u4E2D\\u7684\\u4EFB\\u52A1","tasks":a=>a+" \\u4E2A\\u4EFB\\u52A1\\u8FD0\\u884C\\u4E2D","status":{"waiting":"\\u7B49\\u4F60\\u5904\\u7406","running":"\\u8FD0\\u884C\\u4E2D","queued":"\\u6392\\u961F\\u4E2D"},"more":a=>"\\u8FD8\\u6709 "+a+" \\u4E2A\\u4F1A\\u8BDD","untitled":"\\u672A\\u547D\\u540D\\u4F1A\\u8BDD"}}'
        ),
    },
    {
        "id": "tray-menu-layout-and-handlers",
        "reason": "Build tray menu rows with server status, Show/Hide toggle, Settings, Restart Local Server, and Quit; make Tray updates win32-safe.",
        "old": [
            (
                'function XM(b){let c=YV[b["locale"]??"en"],{sessions:d}=b,f=VV(b,c),g=b["usage"]?.["trim"](),h=d["slice"](0,8),k=[{"kind":"open","label":c["open"](b["appName"])},...b["live"]?[{"kind":"live","label":b["live"]["open"]?c["liveClose"]:c["liveOpen"]}]:[],...b["screenshot"]?[{"kind":"screenshot","label":c["screenshot"],"accelerator":b["screenshot"]["accelerator"]}]:[],{"kind":"separator"},{"kind":"info","label":f},...h["map"](u=>XV(u,c)),...d["length"]>h["length"]?[{"kind":"info","label":c["more"](d["length"]-h["length"])}]:[],...g&&d["length"]>0?[{"kind":"separator"}]:[],...g?[{"kind":"info","label":c["usage"](Ip(g))}]:[],{"kind":"separator"},{"kind":"quit","label":c["quit"](b["appName"])}],m=d["map"](u=>Eb(VM(u,c),32)),p=d["length"]>0?d["length"]:JM(b["running"]);return{"tooltip":e8(b["appName"]+" \\u2014 "+f,m,c,b["tooltipMax"]),"badge":p>0?String(p):"","rows":k}}var ZM=18;function n8(a){if(process["platform"]==="darwin")for(let b of a["templateIconPaths"]??[]){if(!b)continue;let c=Mo["nativeImage"]["createFromPath"](b);if(!c["isEmpty"]())return c["setTemplateImage"](true),c}for(let d of a["iconPaths"]){if(!d)continue;let f=Mo["nativeImage"]["createFromPath"](d);if(!f["isEmpty"]())return d["endsWith"](".ico")?f:f["resize"]({"width":ZM,"height":ZM})}return null}function r8(a,b){switch(a["kind"]){case"separator":return{"type":"separator"};case"info":return{"label":a["label"],"enabled":false};case"open":return{"label":a["label"],"click":()=>b["onOpen"]()};case"live":return{"label":a["label"],"click":()=>b["onLiveToggle"]?.()};case"quit":return{"label":a["label"],"click":()=>b["onQuit"]()};case"screenshot":return{"label":a["label"],...a["accelerator"]?{"accelerator":a["accelerator"],"registerAccelerator":false}:{},"click":()=>b["onScreenshot"]?.()};case"session":return{"label":a["label"],...a["hint"]?{"toolTip":a["hint"]}:{},"click":()=>b["onOpenSession"](a["id"])}}}function eP(a){let b=n8(a);if(!b)return null;try{let c=To(),d=new Mo["Tray"](b),f=false,g=null,h=k=>{if(f)return;let m=XM({"appName":c,"running":k["running"],"usage":k["usage"]?.["label"]??null,"sessions":k["sessions"]??[],"locale":k["locale"]??null,...k["live"]&&a["onLiveToggle"]?{"live":k["live"]}:{},...a["onScreenshot"]?{"screenshot":{"accelerator":a["screenshotAccelerator"]?.()??null}}:{},"tooltipMax":process["platform"]==="win32"?127:null}),p=JSON["stringify"](m["rows"]);m["tooltip"]!==g?.["tooltip"]&&d["setToolTip"](m["tooltip"]),m["badge"]!==g?.["badge"]&&d["setTitle"](m["badge"],{"fontType":"monospacedDigit"}),p!==g?.["menu"]&&d["setContextMenu"](Mo["Menu"]["buildFromTemplate"](m["rows"]["map"](w=>r8(w,a)))),g={"tooltip":m["tooltip"],"badge":m["badge"],"menu":p}};return d["on"]("click",()=>a["onOpen"]()),h({"running":0}),{"update":h,"destroy":()=>{f=true,d["destroy"]()}}}catch(k){return x("tray","unavailable: "+k["message"]),null}}'
            ),
        ],
        "new": (
            'function XM(b){let c=YV[b["locale"]??"en"]??YV["en"],{sessions:d}=b,f=VV(b,c),g=b["usage"]?.["trim"](),h=d["slice"](0,8),s=b["server"]?b["server"]["phase"]==="ready"?c["serverReady"](b["server"]["port"]):b["server"]["phase"]==="restarting"?c["serverRestarting"]:b["server"]["phase"]==="error"?c["serverError"]:b["server"]["phase"]==="stopped"?c["serverStopped"]:c["serverStarting"]:null,k=[...s?[{"kind":"info","label":s},{"kind":"separator"}]:[],b["canToggle"]?{"kind":"toggle","label":b["windowVisible"]?c["hide"](b["appName"]):c["show"](b["appName"])}:{"kind":"open","label":c["open"](b["appName"])},...b["hasSettings"]?[{"kind":"settings","label":c["settings"]}]:[],...b["hasRestartServer"]?[{"kind":"restartServer","label":c["restartServer"]}]:[],...b["live"]?[{"kind":"live","label":b["live"]["open"]?c["liveClose"]:c["liveOpen"]}]:[],...b["screenshot"]?[{"kind":"screenshot","label":c["screenshot"],"accelerator":b["screenshot"]["accelerator"]}]:[],{"kind":"separator"},{"kind":"info","label":f},...h["map"](u=>XV(u,c)),...d["length"]>h["length"]?[{"kind":"info","label":c["more"](d["length"]-h["length"])}]:[],...g&&d["length"]>0?[{"kind":"separator"}]:[],...g?[{"kind":"info","label":c["usage"](Ip(g))}]:[],{"kind":"separator"},{"kind":"quit","label":c["quit"](b["appName"])}],m=d["map"](u=>Eb(VM(u,c),32)),p=d["length"]>0?d["length"]:JM(b["running"]),q=s?s+" \\xB7 "+f:f;return{"tooltip":e8(b["appName"]+" \\u2014 "+q,m,c,b["tooltipMax"]),"badge":p>0?String(p):"","rows":k}}var ZM=18;function n8(a){if(process["platform"]==="darwin")for(let b of a["templateIconPaths"]??[]){if(!b)continue;let c=Mo["nativeImage"]["createFromPath"](b);if(!c["isEmpty"]())return c["setTemplateImage"](true),c}for(let d of a["iconPaths"]){if(!d)continue;let f=Mo["nativeImage"]["createFromPath"](d);if(!f["isEmpty"]())return d["endsWith"](".ico")?f:f["resize"]({"width":ZM,"height":ZM})}return null}function r8(a,b){switch(a["kind"]){case"separator":return{"type":"separator"};case"info":return{"label":a["label"],"enabled":false};case"open":return{"label":a["label"],"click":()=>b["onOpen"]()};case"toggle":return{"label":a["label"],"click":()=>b["onToggleWindow"]?b["onToggleWindow"]():b["onOpen"]()};case"settings":return{"label":a["label"],"click":()=>b["onOpenSettings"]?.()};case"restartServer":return{"label":a["label"],"click":()=>b["onRestartServer"]?.()};case"live":return{"label":a["label"],"click":()=>b["onLiveToggle"]?.()};case"quit":return{"label":a["label"],"click":()=>b["onQuit"]()};case"screenshot":return{"label":a["label"],...a["accelerator"]?{"accelerator":a["accelerator"],"registerAccelerator":false}:{},"click":()=>b["onScreenshot"]?.()};case"session":return{"label":a["label"],...a["hint"]?{"toolTip":a["hint"]}:{},"click":()=>b["onOpenSession"](a["id"])}}}function eP(a){let b=n8(a);if(!b)return null;try{let c=To(),d=new Mo["Tray"](b),f=false,g=null,h=k=>{if(f)return;let m=XM({"appName":c,"running":k["running"],"usage":k["usage"]?.["label"]??null,"sessions":k["sessions"]??[],"locale":k["locale"]??a["defaultLocale"]?.()??null,"server":k["server"]??null,"windowVisible":!!k["windowVisible"],"canToggle":typeof a["onToggleWindow"]=="function","hasSettings":typeof a["onOpenSettings"]=="function","hasRestartServer":typeof a["onRestartServer"]=="function",...k["live"]&&a["onLiveToggle"]?{"live":k["live"]}:{},...a["onScreenshot"]?{"screenshot":{"accelerator":a["screenshotAccelerator"]?.()??null}}:{},"tooltipMax":process["platform"]==="win32"?127:null}),p=JSON["stringify"](m["rows"]);m["tooltip"]!==g?.["tooltip"]&&d["setToolTip"](m["tooltip"]),process["platform"]==="darwin"&&m["badge"]!==g?.["badge"]&&d["setTitle"](m["badge"],{"fontType":"monospacedDigit"}),p!==g?.["menu"]&&d["setContextMenu"](Mo["Menu"]["buildFromTemplate"](m["rows"]["map"](w=>r8(w,a)))),g={"tooltip":m["tooltip"],"badge":m["badge"],"menu":p}};return d["on"]("click",()=>a["onOpen"]()),d["on"]("double-click",()=>a["onOpen"]()),h({"running":0,"locale":a["defaultLocale"]?.()??null}),{"update":h,"destroy":()=>{f=true,d["destroy"]()}}}catch(k){return x("tray","unavailable: "+k["message"]),null}}'
        ),
    },
    {
        "id": "force-win32-close-to-tray",
        "reason": "Force close action to 'tray' on win32 and restore full s8 close decision so closing the last window hides to tray while quitting closes cleanly.",
        "old": [
            (
                'function oP(a,b){try{let c=JSON["parse"](Cp["default"]["readFileSync"](xb["default"]["join"](a,rP),"utf8"));if(c?.["action"]==="tray"||c?.["action"]==="quit")return c["action"]}catch{}return o8(b)}function sP(a,b){Cp["default"]["mkdirSync"](a,{"recursive":true}),Cp["default"]["writeFileSync"](xb["default"]["join"](a,rP),JSON["stringify"]({"action":b},null,2)+"\\n")}function s8(a){return"close"}'
            ),
            (
                'function oP(a,b){try{let c=JSON["parse"](Cp["default"]["readFileSync"](xb["default"]["join"](a,rP),"utf8"));if(c?.["action"]==="tray"||c?.["action"]==="quit")return c["action"]}catch{}return o8(b)}function sP(a,b){Cp["default"]["mkdirSync"](a,{"recursive":true}),Cp["default"]["writeFileSync"](xb["default"]["join"](a,rP),JSON["stringify"]({"action":b},null,2)+"\\n")}function s8(a){return a["quitting"]||a["action"]!=="tray"||!a["trayReady"]||a["otherWindows"]>0?"close":a["fullScreen"]?"unfullscreen-then-hide":"hide"}'
            ),
        ],
        "new": (
            'function oP(a,b){if(b==="win32")return"tray";try{let c=JSON["parse"](Cp["default"]["readFileSync"](xb["default"]["join"](a,rP),"utf8"));if(c?.["action"]==="tray"||c?.["action"]==="quit")return c["action"]}catch{}return o8(b)}function sP(a,b){let c=process["platform"]==="win32"?"tray":b;Cp["default"]["mkdirSync"](a,{"recursive":true}),Cp["default"]["writeFileSync"](xb["default"]["join"](a,rP),JSON["stringify"]({"action":c},null,2)+"\\n")}function s8(a){return a["quitting"]||a["action"]!=="tray"||!a["trayReady"]||a["otherWindows"]>0?"close":a["fullScreen"]?"unfullscreen-then-hide":"hide"}'
        ),
    },
    {
        "id": "force-win32-tray-icon-show",
        "reason": "Force tray icon visibility preference to 'show' on win32 so the system tray icon is always resident.",
        "old": [
            (
                'function bL(a){try{let b=JSON["parse"](Zf["default"]["readFileSync"](Bk["default"]["join"](a,yL),"utf8"));if(b?.["icon"]==="show"||b?.["icon"]==="hide"||b?.["icon"]==="auto")return b["icon"]}catch{}return"auto"}function wL(a,b){Zf["default"]["mkdirSync"](a,{"recursive":true}),Zf["default"]["writeFileSync"](Bk["default"]["join"](a,yL),JSON["stringify"]({"icon":b},null,2)+"\\n")}'
            ),
        ],
        "new": (
            'function bL(a){if(process["platform"]==="win32")return"show";try{let b=JSON["parse"](Zf["default"]["readFileSync"](Bk["default"]["join"](a,yL),"utf8"));if(b?.["icon"]==="show"||b?.["icon"]==="hide"||b?.["icon"]==="auto")return b["icon"]}catch{}return"auto"}function wL(a,b){let c=process["platform"]==="win32"?"show":b;Zf["default"]["mkdirSync"](a,{"recursive":true}),Zf["default"]["writeFileSync"](Bk["default"]["join"](a,yL),JSON["stringify"]({"icon":c},null,2)+"\\n")}'
        ),
    },
    {
        "id": "tray-icon-fallback-paths",
        "reason": "Add local payload resources/ and assets/ icon fallback paths for dev and packaged win32 runs.",
        "old": [
            (
                'function q$(){return[...process["platform"]==="win32"?[process["resourcesPath"]?gt["default"]["join"](process["resourcesPath"],"icon.ico"):"",gt["default"]["join"](Ee,"entry","desktop","build","icon.ico")]:[],process["resourcesPath"]?gt["default"]["join"](process["resourcesPath"],"icon.png"):"",gt["default"]["join"](Ee,"entry","desktop","build","icon.png")]}'
            ),
        ],
        "new": (
            'function q$(){return[...process["platform"]==="win32"?[process["resourcesPath"]?gt["default"]["join"](process["resourcesPath"],"icon.ico"):"",gt["default"]["join"](q,"..","..","resources","icon.ico"),gt["default"]["join"](q,"..","..","assets","icon.ico"),gt["default"]["join"](Ee,"entry","desktop","build","icon.ico")]:[],process["resourcesPath"]?gt["default"]["join"](process["resourcesPath"],"icon.png"):"",gt["default"]["join"](q,"..","..","resources","icon.png"),gt["default"]["join"](q,"..","..","assets","icon.png"),gt["default"]["join"](Ee,"entry","desktop","build","icon.png")]}'
        ),
    },
    {
        "id": "tray-state-and-actions",
        "reason": "Pass locale, server status, and windowVisible in rr() and wire Show/Hide, Settings, and Restart Local Server callbacks in F$().",
        "old": [
            (
                'function rr(){let a=null;for(let b of QS["values"]())a=b;return{"running":$S,"usage":a?{"label":a}:null,"live":Ht?.["isEnabled"]?{"open":Ht["isOpen"]}:null,...jS}}function K$(a,b){let c=rr()["usage"]?.["label"]??null;QS["delete"](a),b&&QS["set"](a,b),(rr()["usage"]?.["label"]??null)!==c&&We?.["update"](rr())}rB(a=>{let b=a?.["busy"]??0;b!==$S&&($S=b,We?.["update"](rr()))});function F$(){let a=eg(Sm(),aa());a&&!We?(We=eP({"templateIconPaths":$7(),"iconPaths":q$(),"onOpen":Wt,"onOpenSession":b=>{nr?.["open"](b)||Wt()},"onQuit":()=>C["app"]["quit"](),"onScreenshot":()=>void Jo("copy",null),"screenshotAccelerator":()=>sa?.["accelerator"]()??null,...qS?{"onLiveToggle":()=>Ht?.["toggleFromMenu"]()}:{}}),km=!We,We?.["update"](rr())):!a&&We&&(We["destroy"](),We=null)}'
            ),
        ],
        "new": (
            'function rr(){let a=null;for(let b of QS["values"]())a=b;return{"running":$S,"usage":a?{"label":a}:null,"live":Ht?.["isEnabled"]?{"open":Ht["isOpen"]}:null,...jS,"locale":jS["locale"]??ss(),"server":Y?.["status"]?.()??null,"windowVisible":te["all"]()["some"](b=>!b["isDestroyed"]()&&b["isVisible"]()&&!b["isMinimized"]())}}function K$(a,b){let c=rr()["usage"]?.["label"]??null;QS["delete"](a),b&&QS["set"](a,b),(rr()["usage"]?.["label"]??null)!==c&&We?.["update"](rr())}rB(a=>{let b=a?.["busy"]??0;b!==$S&&($S=b,We?.["update"](rr()))});function F$(){let a=eg(Sm(),aa());a&&!We?(We=eP({"templateIconPaths":$7(),"iconPaths":q$(),"defaultLocale":ss,"onOpen":Wt,"onToggleWindow":()=>{let b=te["all"]()["filter"](c=>!c["isDestroyed"]()&&c["isVisible"]()&&!c["isMinimized"]());if(b["length"]===0){Wt();return}for(let c of b){let d=()=>{c["isDestroyed"]()||(c["hide"](),We?.["update"](rr()))};c["isFullScreen"]()?(c["once"]("leave-full-screen",d),c["setFullScreen"](false)):d()}},"onOpenSettings":()=>{Wt(),J$("settings")},"onRestartServer":()=>{void Y?.["restart"]()?.["catch"](()=>{})},"onOpenSession":b=>{nr?.["open"](b)||Wt()},"onQuit":()=>C["app"]["quit"](),"onScreenshot":()=>void Jo("copy",null),"screenshotAccelerator":()=>sa?.["accelerator"]()??null,...qS?{"onLiveToggle":()=>Ht?.["toggleFromMenu"]()}:{}}),km=!We,We?.["update"](rr())):!a&&We&&(We["destroy"](),We=null)}'
        ),
    },
    {
        "id": "window-visibility-tray-sync",
        "reason": "Refresh tray menu Show/Hide label when main window hides to tray, shows, minimizes, restores, or closes.",
        "old": [
            (
                'iP(h,{"action":aa,"trayReady":()=>!!We,"quitting":()=>ie||jr,"otherWindows":()=>te["all"]()["filter"](B=>B!==h&&!B["isDestroyed"]()&&(B["isVisible"]()||B["isMinimized"]()))["length"]})'
            ),
        ],
        "new": (
            'iP(h,{"action":aa,"trayReady":()=>!!We,"quitting":()=>ie||jr,"otherWindows":()=>te["all"]()["filter"](B=>B!==h&&!B["isDestroyed"]()&&(B["isVisible"]()||B["isMinimized"]()))["length"],"onHidden":()=>We?.["update"](rr())}),(()=>{let B=()=>We?.["update"](rr());h["on"]("show",B),h["on"]("hide",B),h["on"]("minimize",B),h["on"]("restore",B),h["on"]("closed",B)})()'
        ),
    },
    {
        "id": "server-status-tray-sync",
        "reason": "Refresh tray server status and tooltip whenever local server status changes.",
        "old": [
            (
                'Y["on"]("status",b=>{Kc?.["noteServer"](b,Y?.["processId"]()??null),b["phase"]==="error"&&P$(b["error"])&&$$("server could not load the runtime"),ym(y["serverStatus"],b)})'
            ),
        ],
        "new": (
            'Y["on"]("status",b=>{Kc?.["noteServer"](b,Y?.["processId"]()??null),b["phase"]==="error"&&P$(b["error"])&&$$("server could not load the runtime"),ym(y["serverStatus"],b),We?.["update"](rr())})'
        ),
    },
    {
        "id": "relaunch-destroy-tray",
        "reason": "Destroy tray icon cleanly before exiting on relaunch to prevent stale Windows tray icons.",
        "old": [
            (
                'if(ie||!Y&&!Be&&!an){ie=true,C["app"]["exit"](0);return}ie=true,hm?.["close"](),Kc?.["flushHour"]()'
            ),
        ],
        "new": (
            'if(We?.["destroy"](),We=null,ie||!Y&&!Be&&!an){ie=true,C["app"]["exit"](0);return}ie=true,hm?.["close"](),Kc?.["flushHour"]()'
        ),
    },
    {
        "id": "quit-destroy-tray-and-bounded-shutdown",
        "reason": "Destroy tray icon on real app quit (before-quit and will-quit) and bound async service shutdown with a 10s timeout so quitting from tray never hangs.",
        "old": [
            (
                'C["app"]["on"]("before-quit",a=>{if(jr=true,!ie&&qn()){a["preventDefault"](),ki(Ie())["then"](b=>{b?C["app"]["quit"]():jr=false});return}G$(),!(ie||!Y&&!Be&&!an)&&(a["preventDefault"](),ie=true,hm?.["close"](),Kc?.["flushHour"](),Promise["all"]([Y?.["stop"]()??Promise["resolve"](),Be?.["stop"]()??Promise["resolve"](),an?.["dispose"]()??Promise["resolve"](),Gc?.["dispose"]()??Promise["resolve"](),Wc?.["close"]()??Promise["resolve"]()])["finally"](()=>C["app"]["quit"]()))})'
            ),
        ],
        "new": (
            'C["app"]["on"]("will-quit",()=>{We?.["destroy"](),We=null}),C["app"]["on"]("before-quit",a=>{if(jr=true,!ie&&qn()){a["preventDefault"](),ki(Ie())["then"](b=>{b?C["app"]["quit"]():jr=false});return}G$(),We?.["destroy"](),We=null,!(ie||!Y&&!Be&&!an)&&(a["preventDefault"](),ie=true,hm?.["close"](),Kc?.["flushHour"](),(()=>{let b,c=Promise["all"]([Y?.["stop"]()??Promise["resolve"](),Be?.["stop"]()??Promise["resolve"](),an?.["dispose"]()??Promise["resolve"](),Gc?.["dispose"]()??Promise["resolve"](),Wc?.["close"]()??Promise["resolve"]()]);return Promise["race"]([c,new Promise(d=>{b=setTimeout(d,1e4),b["unref"]?.()})])["finally"](()=>{clearTimeout(b)})})()["finally"](()=>C["app"]["quit"]()))})'
        ),
    },
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    original_bytes = MAIN.read_bytes()
    before = hashlib.sha256(original_bytes).hexdigest()
    text = original_bytes.decode("utf-8")

    results: list[dict[str, str]] = []
    changed = False

    for patch in PATCHES:
        pid = str(patch["id"])
        new_text = str(patch["new"])
        old_variants = list(patch["old"])  # type: ignore[arg-type]

        if new_text in text:
            results.append(
                {
                    "id": pid,
                    "status": "already-applied",
                    "reason": str(patch["reason"]),
                }
            )
            continue

        matched_old = None
        for candidate in old_variants:
            count = text.count(candidate)
            if count == 1:
                matched_old = candidate
                break
            if count > 1:
                raise RuntimeError(f"patch {pid}: expected 1 match, found {count}")

        if matched_old is None:
            raise RuntimeError(f"patch {pid}: anchor not found in {MAIN}")

        text = text.replace(matched_old, new_text, 1)
        changed = True
        results.append(
            {
                "id": pid,
                "status": "applied",
                "reason": str(patch["reason"]),
            }
        )

    if changed:
        MAIN.write_text(text, encoding="utf-8")
        check = subprocess.run(
            ["node", "--check", str(MAIN)],
            capture_output=True,
            text=True,
        )
        if check.returncode != 0:
            MAIN.write_bytes(original_bytes)
            raise RuntimeError(
                f"node --check failed after patching; rolled back:\n{check.stderr or check.stdout}"
            )

    report = {
        "file": "app/dist/main.cjs",
        "sha256_before": before,
        "sha256_after": sha(MAIN),
        "bytes_after": MAIN.stat().st_size,
        "patches": results,
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
