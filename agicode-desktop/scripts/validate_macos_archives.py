#!/usr/bin/env python3
"""Static validation of the cross-packaged macOS x64/arm64 AgiCode.app archives."""
from __future__ import annotations

import hashlib
import json
import plistlib
import stat
import struct
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ART = ROOT / "artifacts"
LOOSE = ROOT / "resources"
APP_ASAR = ROOT / "dist" / "AgiCode-win32-x64" / "resources" / "app.asar"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    asar_hash = sha(APP_ASAR.read_bytes())
    report = {"appAsarSha256": asar_hash, "platformBuildPerformed": False, "archives": {}}
    ok_all = True
    for arch, expected_cpu in (("x64", 0x01000007), ("arm64", 0x0100000C)):
        p = ART / f"AgiCode-1.0.1-darwin-{arch}.zip"
        with zipfile.ZipFile(p) as z:
            bad = z.testzip()
            infos = z.infolist()
            names = set(z.namelist())
            info = plistlib.loads(z.read("AgiCode.app/Contents/Info.plist"))
            links = []
            for i in infos:
                mode = (i.external_attr >> 16) & 0xFFFF
                if stat.S_ISLNK(mode):
                    links.append({"path": i.filename, "target": z.read(i).decode("utf-8")})
            machos = {}
            for name in ("AgiCode.app/Contents/MacOS/Electron", "AgiCode.app/Contents/Frameworks/Electron Framework.framework/Versions/A/Electron Framework"):
                b = z.read(name)
                magic, cputype = struct.unpack_from("<II", b, 0)
                machos[name] = {"magic": hex(magic), "cpuType": hex(cputype), "size": len(b), "matchesArch": cputype == expected_cpu}
            asar_in_zip = z.read("AgiCode.app/Contents/Resources/app.asar")
            loose_results = []
            for src in sorted(LOOSE.rglob("*")):
                if not src.is_file():
                    continue
                rel = src.relative_to(LOOSE).as_posix()
                entry = "AgiCode.app/Contents/Resources/" + rel
                loose_results.append({"path": rel, "presentAndEqual": entry in names and sha(z.read(entry)) == sha(src.read_bytes())})
            helper_mode = (z.getinfo("macos-sign-and-run.sh").external_attr >> 16) & 0xFFFF
            result = {
                "archive": p.name,
                "size": p.stat().st_size,
                "sha256": sha(p.read_bytes()),
                "zipIntegrityOk": bad is None,
                "entryCount": len(infos),
                "infoPlist": {
                    "CFBundleDisplayName": info.get("CFBundleDisplayName"),
                    "CFBundleName": info.get("CFBundleName"),
                    "CFBundleExecutable": info.get("CFBundleExecutable"),
                    "CFBundleIdentifier": info.get("CFBundleIdentifier"),
                    "CFBundleShortVersionString": info.get("CFBundleShortVersionString"),
                    "CFBundleVersion": info.get("CFBundleVersion"),
                    "CFBundleIconFile": info.get("CFBundleIconFile"),
                    "LSMinimumSystemVersion": info.get("LSMinimumSystemVersion"),
                    "URLSchemes": info.get("CFBundleURLTypes", [{}])[0].get("CFBundleURLSchemes", []),
                    "hasStaleElectronAsarIntegrity": "ElectronAsarIntegrity" in info,
                },
                "symlinks": links,
                "symlinkCount": len(links),
                "macho": machos,
                "appAsarSize": len(asar_in_zip),
                "appAsarMatchesWindowsBuild": sha(asar_in_zip) == asar_hash,
                "iconMagic": z.read("AgiCode.app/Contents/Resources/electron.icns")[:4].decode("ascii"),
                "oldElectronAppPrefixEntries": sum(1 for n in names if n.startswith("Electron.app")),
                "outerCodeSignatureEntries": sum(1 for n in names if n.startswith("AgiCode.app/Contents/_CodeSignature/")),
                "helperScriptExecutable": bool(helper_mode & 0o111),
                "looseResourceCount": len(loose_results),
                "allLooseResourcesMatchOriginal": all(x["presentAndEqual"] for x in loose_results),
                "looseMismatches": [x["path"] for x in loose_results if not x["presentAndEqual"]],
                "signed": False,
            }
            ok = (
                result["zipIntegrityOk"]
                and result["symlinkCount"] == 14
                and all(x["matchesArch"] for x in machos.values())
                and result["appAsarMatchesWindowsBuild"]
                and result["allLooseResourcesMatchOriginal"]
                and result["oldElectronAppPrefixEntries"] == 0
                and result["outerCodeSignatureEntries"] == 0
                and result["helperScriptExecutable"]
                and result["infoPlist"]["CFBundleDisplayName"] == "AgiCode"
                and result["infoPlist"]["CFBundleShortVersionString"] == "1.0.1"
                and not result["infoPlist"]["hasStaleElectronAsarIntegrity"]
            )
            result["structureValid"] = ok
            ok_all = ok_all and ok
            report["archives"][arch] = result
    report["allArchivesValid"] = ok_all
    report["limitations"] = [
        "Cannot compile, launch, codesign or notarize macOS binaries on Windows.",
        "The outer bundle signature was removed after injecting resources; run macos-sign-and-run.sh on macOS to ad-hoc sign or sign with a Developer ID.",
        "Resources/native and other helper executables originate from the Windows build; macOS-specific native helpers are absent.",
    ]
    out = ROOT / "reports" / "macos-archives-validation.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if ok_all else 1


if __name__ == "__main__":
    raise SystemExit(main())
