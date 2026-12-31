#!/usr/bin/env python3
"""Build macOS x64/arm64 AgiCode.app bundles as ZIP archives on Windows.

Electron Packager refuses cross-packaging darwin without Windows symlink
privileges. We transform the official Electron darwin ZIP directly, preserving
its 14 Unix symlink entries, replacing Info.plist/icon, injecting app.asar and
the loose AgiCode runtime resources. The result is ready for ad-hoc/Developer ID
signing on macOS.
"""
from __future__ import annotations

import hashlib
import json
import plistlib
import stat
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ZIPS = ROOT / "toolchain" / "electron-zips"
ART = ROOT / "artifacts"
ART.mkdir(parents=True, exist_ok=True)
APP_ASAR = ROOT / "dist" / "AgiCode-win32-x64" / "resources" / "app.asar"
LOOSE = ROOT / "resources"
ICON = ROOT / "assets" / "icon.icns"
PREFIX_OLD = "Electron.app/"
PREFIX_NEW = "AgiCode.app/"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def zinfo(name: str, mode: int, dt: tuple[int, ...]) -> zipfile.ZipInfo:
    zi = zipfile.ZipInfo(name, date_time=dt)
    zi.create_system = 3  # Unix, so external_attr carries POSIX mode / symlink bits.
    zi.external_attr = (mode & 0xFFFF) << 16
    zi.compress_type = zipfile.ZIP_DEFLATED
    return zi


def build(arch: str) -> Path:
    src = ZIPS / f"electron-v45.4.1-darwin-{arch}.zip"
    out = ART / f"AgiCode-1.0.1-darwin-{arch}.zip"
    if not APP_ASAR.exists():
        raise FileNotFoundError("run Windows packaging first to produce app.asar")
    dt = (2026, 12, 28, 0, 0, 0)
    t0 = time.time()
    count = 0
    symlinks = 0
    print(f"[build] {arch}: {src.name} -> {out.name}", flush=True)
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(out, "w", allowZip64=True) as zout:
        info = plistlib.loads(zin.read(PREFIX_OLD + "Contents/Info.plist"))
        info.update(
            {
                "CFBundleDisplayName": "AgiCode",
                "CFBundleName": "AgiCode",
                "CFBundleIdentifier": "ai.agicode.desktop",
                "CFBundleShortVersionString": "1.0.1",
                "CFBundleVersion": "1000001",
                "LSApplicationCategoryType": "public.app-category.productivity",
                "NSHumanReadableCopyright": "Copyright © 2026 AGICODE, INC.",
                "CFBundleURLTypes": [
                    {
                        "CFBundleURLName": "AgiCode",
                        "CFBundleTypeRole": "Editor",
                        "CFBundleURLSchemes": ["agicode"],
                    }
                ],
                "NSCameraUsageDescription": "AgiCode uses the camera for video calls, QR scanning and attachments you initiate.",
                "NSMicrophoneUsageDescription": "AgiCode uses the microphone for voice input and calls you start.",
                "NSPhotoLibraryUsageDescription": "AgiCode accesses photos you choose to share in chats or documents.",
                "NSPhotoLibraryAddUsageDescription": "AgiCode saves images and files when you ask it to.",
                "NSContactsUsageDescription": "AgiCode reads contacts only when you explicitly choose to share or import them.",
                "NSCalendarsUsageDescription": "AgiCode reads calendar data only when you explicitly request it.",
                "NSLocationWhenInUseUsageDescription": "AgiCode uses your location only for features you explicitly invoke.",
            }
        )
        # Stock value covers Electron's default_app.asar, which is not our app.
        info.pop("ElectronAsarIntegrity", None)
        new_plist = plistlib.dumps(info, fmt=plistlib.FMT_XML, sort_keys=True)

        for item in zin.infolist():
            old = item.filename
            if old in (PREFIX_OLD + "Contents/Info.plist", PREFIX_OLD + "Contents/Resources/electron.icns"):
                continue
            # Outer bundle seal becomes invalid after adding our payload; drop it so
            # macOS reports an unsigned app that can be ad-hoc signed cleanly.
            if old.startswith(PREFIX_OLD + "Contents/_CodeSignature/"):
                continue
            new = PREFIX_NEW + old[len(PREFIX_OLD) :] if old.startswith(PREFIX_OLD) else old
            data = zin.read(item)
            mode = (item.external_attr >> 16) & 0xFFFF
            if stat.S_ISLNK(mode):
                symlinks += 1
            zi = zinfo(new, mode, item.date_time)
            zi.internal_attr = item.internal_attr
            zout.writestr(zi, data)
            count += 1

        def add_bytes(name: str, data: bytes, mode: int = 0o100644) -> None:
            zout.writestr(zinfo(PREFIX_NEW + "Contents/Resources/" + name, mode, dt), data)

        zout.writestr(zinfo(PREFIX_NEW + "Contents/Info.plist", 0o100644, dt), new_plist)
        zout.writestr(zinfo(PREFIX_NEW + "Contents/Resources/electron.icns", 0o100644, dt), ICON.read_bytes())
        zout.writestr(zinfo(PREFIX_NEW + "Contents/Resources/app.asar", 0o100644, dt), APP_ASAR.read_bytes())

        for p in sorted(LOOSE.rglob("*")):
            if p.is_file():
                add_bytes(p.relative_to(LOOSE).as_posix(), p.read_bytes())

        metadata = {
            "product": "AgiCode",
            "version": "1.0.1",
            "build": "1000001",
            "electron": "45.4.1",
            "platform": "darwin",
            "arch": arch,
            "signed": False,
            "notes": "Cross-packaged on Windows from official Electron darwin runtime. Windows-native helper binaries under Contents/Resources are inert on macOS. Run macos-sign-and-run.sh on macOS to clear quarantine and ad-hoc sign.",
        }
        add_bytes("agicode-rebuild.json", (json.dumps(metadata, indent=2) + "\n").encode())

        # Add a helper script at archive root for first launch on macOS.
        helper = """#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
APP="AgiCode.app"
if [ ! -d "$APP" ]; then echo "AgiCode.app not found beside this script"; exit 1; fi
echo "Removing quarantine attributes..."
xattr -dr com.apple.quarantine "$APP" 2>/dev/null || true
echo "Ad-hoc signing AgiCode.app (deep)..."
codesign --force --deep --sign - "$APP"
codesign --verify --deep --strict --verbose=2 "$APP"
echo "Signature valid. Opening AgiCode..."
open "$APP"
"""
        zi = zinfo("macos-sign-and-run.sh", 0o100755, dt)
        zout.writestr(zi, helper.encode())

    print(f"[done ] {arch}: entries={count} symlinks={symlinks} size={out.stat().st_size:,} sha256={sha(out.read_bytes())} ({time.time()-t0:.1f}s)", flush=True)
    return out


if __name__ == "__main__":
    for a in (sys.argv[1:] or ["x64", "arm64"]):
        build(a)
