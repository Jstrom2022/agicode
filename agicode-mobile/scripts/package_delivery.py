#!/usr/bin/env python3
"""Create a portable source+artifacts archive of agicode-mobile.

Excludes multi-gigabyte, regenerable toolchains/dependency stores and Android
intermediates that make Windows Explorer compression fail or stall:
  toolchain/, app/node_modules/, app/android/.gradle/, app/android/build/,
  app/android/app/build/, any nested build/ or .gradle/ under app/.
"""
from __future__ import annotations

import hashlib
import json
import os
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WS = ROOT.parent
OUT = WS / "agicode-mobile-source-and-artifacts.zip"
README_NAME = "agicode-mobile-source-and-artifacts/PACKAGE_README.txt"
README = """agicode-mobile 源码归档

本归档包含：
  README.md / IOS_BUILD.md / reports / scripts
  app 的源码与必要资源（dist、android 源码、ios 工程与 CapApp-SPM/Vendor）

为便于压缩/解压，已排除可重新生成的大体积内容：
  toolchain/、artifacts/
  app/node_modules/、app/ios/App/.derivedData/
  app/android/.gradle/、app/android/.kotlin/、app/android/build/、app/android/app/build/

需要重新构建时，请参考 README.md 与 IOS_BUILD.md。
"""

EXCLUDE_TOP = {"toolchain", "artifacts"}
EXCLUDE_DIR_NAMES = {"node_modules", ".gradle", ".kotlin", ".derivedData", "build", ".cxx", "__pycache__"}


def excluded(rel: Path) -> bool:
    parts = rel.parts
    if not parts:
        return True
    if parts[0] in EXCLUDE_TOP:
        return True
    if len(parts) > 1 and parts[0] == "app" and any(p in EXCLUDE_DIR_NAMES for p in parts[1:]):
        return True
    return False


def main() -> int:
    t0 = time.time()
    files = []
    for dirpath, dirnames, filenames in os.walk(ROOT, followlinks=False):
        d = Path(dirpath)
        rel_dir = d.relative_to(ROOT)
        dirnames[:] = [n for n in dirnames if not excluded(rel_dir / n)]
        for name in filenames:
            p = d / name
            rel = p.relative_to(ROOT)
            if not excluded(rel) and p.is_file() and not p.is_symlink():
                files.append((p, rel))
    files.sort(key=lambda x: x[1].as_posix().lower())
    tmp = OUT.with_suffix(".zip.part")
    if tmp.exists():
        tmp.unlink()
    total = 0
    count = 0
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True) as z:
        z.writestr(README_NAME, README)
        for p, rel in files:
            arcname = "agicode-mobile-source-and-artifacts/" + rel.as_posix()
            z.write(p, arcname)
            total += p.stat().st_size
            count += 1
            if count % 2000 == 0:
                print(f"  archived {count} files, {total/1048576:.0f} MiB input, {time.time()-t0:.1f}s", flush=True)
    tmp.rename(OUT)
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    report = {
        "archive": str(OUT),
        "files_including_readme": count + 1,
        "uncompressed_bytes_of_payload": total,
        "archive_bytes": OUT.stat().st_size,
        "sha256": digest,
        "seconds": round(time.time() - t0, 1),
        "excluded_top_level": sorted(EXCLUDE_TOP),
        "excluded_dir_names_under_app": sorted(EXCLUDE_DIR_NAMES),
    }
    (ROOT / "reports" / "delivery-archive.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
