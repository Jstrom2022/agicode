#!/usr/bin/env python3
"""Generate opaque iOS AppIcon and square dark launch images from AgiCode's brand assets."""
from __future__ import annotations

import os
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
WS = ROOT.parent
ICON = Path(
    os.environ.get(
        "AGICODE_ICON_SRC",
        str(WS / "agicode-desktop" / "macos" / "AgiCode" / "Assets.xcassets" / "AppIcon.appiconset" / "icon_1024.png"),
    )
)
SPLASH = Path(
    os.environ.get(
        "AGICODE_SPLASH_SRC",
        str(ROOT / "app" / "android" / "app" / "src" / "main" / "res" / "drawable-port-xxxhdpi" / "splash.png"),
    )
)
IOS = ROOT / "app" / "ios" / "App" / "App" / "Assets.xcassets"


def main() -> int:
    icon = Image.open(ICON).convert("RGBA")
    if icon.size != (1024, 1024):
        icon = icon.resize((1024, 1024), Image.Resampling.LANCZOS)
    # App Store icons must be opaque. The source has transparent rounded corners;
    # composite onto AgiCode's warm paper tone so the artwork fills the square cleanly.
    bg = Image.new("RGBA", (1024, 1024), (248, 246, 242, 255))
    bg.alpha_composite(icon)
    out_icon = IOS / "AppIcon.appiconset" / "AppIcon-512@2x.png"
    bg.convert("RGB").save(out_icon, "PNG", optimize=True)
    print("wrote", out_icon, out_icon.stat().st_size)

    src = Image.open(SPLASH).convert("RGB")
    dark = src.getpixel((0, 0))
    scale = 2732 / src.height
    resized = src.resize((round(src.width * scale), 2732), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (2732, 2732), dark)
    canvas.paste(resized, ((2732 - resized.width) // 2, 0))
    for name in ("splash-2732x2732.png", "splash-2732x2732-1.png", "splash-2732x2732-2.png"):
        out = IOS / "Splash.imageset" / name
        canvas.save(out, "PNG", optimize=True)
        print("wrote", out, out.stat().st_size)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
