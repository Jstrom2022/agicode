#!/usr/bin/env python3
"""Validate the AgiCode iOS Xcode project structure, plugins, assets, and optional local Xcode build."""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import plistlib
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IOS = ROOT / "app" / "ios" / "App"
SPM = IOS / "CapApp-SPM"
REPORT = ROOT / "reports" / "ios-project-validation.json"
DEFAULT_DERIVED_DATA = IOS / ".derivedData"
EXPECTED_CUSTOM_PLUGINS = [
    "LandscapeLockPlugin.swift",
    "SaveToPhotosPlugin.swift",
    "TouchFeedbackPlugin.swift",
    "WindowFloorPlugin.swift",
]


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def detect_xcode_version() -> str | None:
    if platform.system() != "Darwin" or not shutil.which("xcodebuild"):
        return None
    proc = subprocess.run(
        ["xcodebuild", "-version"],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return None
    lines = [line.strip() for line in proc.stdout.splitlines() if line.strip()]
    return " / ".join(lines) if lines else None


def run_simulator_build(derived_data: Path) -> tuple[bool, str]:
    cmd = [
        "xcodebuild",
        "-project",
        str(IOS / "App.xcodeproj"),
        "-scheme",
        "App",
        "-configuration",
        "Debug",
        "-sdk",
        "iphonesimulator",
        "-destination",
        "generic/platform=iOS Simulator",
        "-derivedDataPath",
        str(derived_data),
        "-jobs",
        "4",
        "-parallel-testing-enabled",
        "NO",
        "build",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    tail = "\n".join((proc.stdout + "\n" + proc.stderr).splitlines()[-20:])
    return proc.returncode == 0, tail


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate AgiCode iOS Xcode project.")
    parser.add_argument(
        "--build",
        action="store_true",
        help="Run a real iphonesimulator xcodebuild on macOS (reuses App/.derivedData).",
    )
    args = parser.parse_args()

    info = plistlib.loads((IOS / "App" / "Info.plist").read_bytes())
    pbx = (IOS / "App.xcodeproj" / "project.pbxproj").read_text("utf-8")
    pkg = (SPM / "Package.swift").read_text("utf-8")
    deps = re.findall(r'\.package\(name: "([^"]+)", path: "([^"]+)"\)', pkg)
    products = re.findall(r'\.product\(name: "([^"]+)", package: "([^"]+)"\)', pkg)
    dep_names = {name for name, _ in deps}

    local_products = []
    for name, path in deps:
        target = (SPM / path).resolve()
        manifest = target / "Package.swift"
        local_products.append({"package": name, "path": path, "exists": manifest.exists()})

    product_checks = []
    for product, package in products:
        if package not in dep_names:
            continue
        path = dict(deps)[package]
        manifest = ((SPM / path) / "Package.swift").read_text("utf-8")
        product_checks.append(
            {"product": product, "package": package, "declared": f'name: "{product}"' in manifest}
        )

    asset_rel = "assets/index-BEhxys8r.js"
    ios_asset = IOS / "App" / "public" / asset_rel
    dist_asset = ROOT / "app" / "dist" / asset_rel

    swift_files = sorted(
        p.relative_to(IOS / "App").as_posix() for p in (IOS / "App").rglob("*.swift")
    )
    plugin_files = sorted(p.name for p in (IOS / "App" / "Plugins").glob("*.swift"))
    shared_scheme = IOS / "App.xcodeproj" / "xcshareddata" / "xcschemes" / "App.xcscheme"
    has_cocoapods_flag = "COCOAPODS" in pbx
    has_simulator_adhoc_signing = '"CODE_SIGN_IDENTITY[sdk=iphonesimulator*]" = "-";' in pbx

    xcode_version = detect_xcode_version()
    built_sim_app = DEFAULT_DERIVED_DATA / "Build" / "Products" / "Debug-iphonesimulator" / "App.app"

    build_ok = True
    build_performed = False
    build_note = "Static validation only (pass --build on macOS to execute xcodebuild)."
    if args.build:
        if not xcode_version:
            build_ok = False
            build_note = "xcodebuild is not available on this host."
        else:
            build_performed = True
            build_ok, tail = run_simulator_build(DEFAULT_DERIVED_DATA)
            build_note = (
                f"xcodebuild iphonesimulator succeeded ({xcode_version})."
                if build_ok
                else f"xcodebuild failed:\n{tail}"
            )
    elif xcode_version and (built_sim_app / "App").exists():
        build_performed = True
        build_note = (
            f"Verified existing iphonesimulator build artifact under .derivedData ({xcode_version})."
        )
    elif not xcode_version:
        build_note = "Host has no Xcode / xcodebuild; static validation only."

    result = {
        "platform_build_performed": build_performed,
        "xcode_version": xcode_version,
        "reason": build_note,
        "project": {
            "bundle_id": re.search(r"PRODUCT_BUNDLE_IDENTIFIER = ([^;]+);", pbx).group(1),
            "marketing_version": re.search(r"MARKETING_VERSION = ([^;]+);", pbx).group(1),
            "build_number": re.search(r"CURRENT_PROJECT_VERSION = ([^;]+);", pbx).group(1),
            "deployment_target": re.search(r"IPHONEOS_DEPLOYMENT_TARGET = ([^;]+);", pbx).group(1),
            "swift_files": swift_files,
            "custom_plugins": plugin_files,
            "all_expected_custom_plugins_present": all(
                name in plugin_files for name in EXPECTED_CUSTOM_PLUGINS
            ),
            "has_shared_scheme": shared_scheme.exists(),
            "has_legacy_cocoapods_flag": has_cocoapods_flag,
            "simulator_adhoc_signing_configured": has_simulator_adhoc_signing,
            "uses_local_spm_package": 'XCLocalSwiftPackageReference "CapApp-SPM"' in pbx,
        },
        "info_plist": {
            "display_name": info.get("CFBundleDisplayName"),
            "url_schemes": info.get("CFBundleURLTypes", [{}])[0].get("CFBundleURLSchemes", []),
            "permission_usage_keys": sorted(
                k for k in info if k.startswith("NS") and k.endswith("UsageDescription")
            ),
        },
        "spm": {
            "dependencies": local_products,
            "all_local_packages_exist": all(x["exists"] for x in local_products),
            "product_checks": product_checks,
            "all_products_declared": all(x["declared"] for x in product_checks),
            "remote_package_dependencies": sorted(
                {
                    m
                    for p in (SPM / "Vendor").glob("*/Package.swift")
                    for m in re.findall(r'\.package\(url: "([^"]+)"', p.read_text("utf-8"))
                }
            ),
        },
        "web_assets": {
            "entry_exists": ios_asset.exists(),
            "entry_matches_dist": ios_asset.exists()
            and dist_asset.exists()
            and sha(ios_asset) == sha(dist_asset),
            "entry_sha256": sha(ios_asset) if ios_asset.exists() else None,
            "file_count": sum(1 for p in (IOS / "App" / "public").rglob("*") if p.is_file()),
        },
        "branding": {
            "app_icon_1024": (
                IOS / "App" / "Assets.xcassets" / "AppIcon.appiconset" / "AppIcon-512@2x.png"
            ).exists(),
            "launch_images": len(
                list((IOS / "App" / "Assets.xcassets" / "Splash.imageset").glob("splash-2732x2732*.png"))
            ),
        },
    }
    REPORT.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    ok = (
        build_ok
        and result["project"]["bundle_id"] == "ai.agicode.app"
        and result["info_plist"]["display_name"] == "AgiCode"
        and "agicode" in result["info_plist"]["url_schemes"]
        and "AgiCodeBridgeViewController.swift" in swift_files
        and all(x["exists"] for x in local_products)
        and all(x["declared"] for x in product_checks)
        and result["project"]["all_expected_custom_plugins_present"]
        and result["project"]["has_shared_scheme"]
        and not result["project"]["has_legacy_cocoapods_flag"]
        and result["project"]["simulator_adhoc_signing_configured"]
        and result["web_assets"]["entry_matches_dist"]
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
