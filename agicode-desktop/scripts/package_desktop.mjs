#!/usr/bin/env node
/**
 * Rebuild AgiCode 1.0.1 desktop applications from the app payload.
 *
 * Usage: node scripts/package_desktop.mjs <win32|darwin> <x64|arm64|...>
 */
import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { packager } from "@electron/packager";
import { createPackage } from "@electron/asar";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..");
const [platform, ...archArgs] = process.argv.slice(2);
const archs = archArgs.length ? archArgs : ["x64"];
if (!["win32", "darwin"].includes(platform)) {
  console.error("usage: package_desktop.mjs <win32|darwin> <arch...>");
  process.exit(2);
}

const common = {
  dir: path.join(ROOT, "app"),
  name: "AgiCode",
  executableName: "AgiCode",
  electronVersion: "45.4.1",
  electronZipDir: path.join(ROOT, "toolchain", "electron-zips"),
  out: path.join(ROOT, "dist"),
  overwrite: true,
  asar: true,
  prune: false,
  appVersion: "1.0.1",
  buildVersion: "1000001",
  appCopyright: "Copyright (C) 2026 AGICODE, INC.",
  arch: archs,
  quiet: false,
};

let options;
if (platform === "win32") {
  options = {
    ...common,
    platform: "win32",
    icon: path.join(ROOT, "assets", "icon.ico"),
    win32metadata: {
      CompanyName: "AGICODE, INC.",
      FileDescription: "AgiCode",
      OriginalFilename: "AgiCode.exe",
      ProductName: "AgiCode",
      InternalName: "AgiCode",
      "requested-execution-level": "asInvoker",
    },
  };
} else {
  options = {
    ...common,
    platform: "darwin",
    icon: path.join(ROOT, "assets", "icon.icns"),
    appBundleId: "ai.agicode.desktop",
    appCategoryType: "public.app-category.productivity",
    protocols: [{ name: "AgiCode", schemes: ["agicode"] }],
    usageDescription: {
      Camera: "AgiCode uses the camera for video calls, QR scanning and attachments you initiate.",
      Microphone: "AgiCode uses the microphone for voice input and calls you start.",
      PhotoLibrary: "AgiCode accesses photos you choose to share in chats or documents.",
      PhotoLibraryAdd: "AgiCode saves images and files when you ask it to.",
      Contacts: "AgiCode reads contacts only when you explicitly choose to share or import them.",
      Calendars: "AgiCode reads calendar data only when you explicitly request it.",
      LocationWhenInUse: "AgiCode uses your location only for features you explicitly invoke.",
    },
  };
}

const loose = path.join(ROOT, "resources");

function addLooseResources(resources, platformName, arch) {
  if (!fs.existsSync(resources)) throw new Error(`resources directory missing: ${resources}`);
  console.log(`[copy ] loose runtime resources -> ${resources}`);
  fs.cpSync(loose, resources, { recursive: true, force: true });
  // Record provenance inside the app resources without changing upstream payload files.
  const metadata = {
    product: "AgiCode",
    version: "1.0.1",
    build: "1000001",
    electron: "45.4.1",
    platform: platformName,
    arch,
    rebuiltAt: new Date().toISOString(),
    signed: false,
    notes: platformName === "darwin"
      ? "Cross-packaged on Windows. Windows-native helper binaries in this resources directory are not executable on macOS. Requires ad-hoc signing or a Developer ID signature on macOS."
      : "Rebuilt Windows executable is unsigned unless a code-signing certificate is supplied.",
  };
  fs.writeFileSync(path.join(resources, "agicode-rebuild.json"), JSON.stringify(metadata, null, 2) + "\n", "utf8");
}

console.log(`Packaging AgiCode ${common.appVersion} for ${platform} ${archs.join(", ")} (Electron ${common.electronVersion})`);

if (platform === "win32") {
  if (archs.length !== 1 || archs[0] !== "x64") throw new Error("manual Windows packaging currently supports x64 only");
  // @electron/packager 20.0.0's JS resource editor produces an executable with an
  // invalid side-by-side manifest on Electron 45.4.1. Build the runtime layout
  // ourselves and use the official native rcedit utility instead.
  const rawDir = path.join(ROOT, "toolchain", "electron-win-raw");
  if (!fs.existsSync(path.join(rawDir, "electron.exe"))) throw new Error("raw Windows Electron runtime missing");
  const outDir = path.join(ROOT, "dist", "AgiCode-win32-x64");
  fs.rmSync(outDir, { recursive: true, force: true });
  fs.mkdirSync(outDir, { recursive: true });
  fs.cpSync(rawDir, outDir, { recursive: true, filter: (src) => path.basename(src) !== ".extracted" });
  fs.renameSync(path.join(outDir, "electron.exe"), path.join(outDir, "AgiCode.exe"));
  const rcedit = path.join(ROOT, "toolchain", "rcedit-x64.exe");
  const rcArgs = [
    path.join(outDir, "AgiCode.exe"),
    "--set-icon", path.join(ROOT, "assets", "icon.ico"),
    "--set-file-version", "1.0.1.0",
    "--set-product-version", "1.0.1.0",
    "--set-version-string", "CompanyName", "AGICODE, INC.",
    "--set-version-string", "FileDescription", "AgiCode",
    "--set-version-string", "ProductName", "AgiCode",
    "--set-version-string", "InternalName", "AgiCode",
    "--set-version-string", "OriginalFilename", "AgiCode.exe",
    "--set-version-string", "LegalCopyright", "Copyright (C) 2026 AGICODE, INC.",
    "--set-requested-execution-level", "asInvoker",
  ];
  let rc = null;
  for (let attempt = 1; attempt <= 6; attempt++) {
    // Give antivirus/indexers a moment to release the freshly copied 250 MB exe.
    Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 700);
    rc = spawnSync(rcedit, rcArgs, { stdio: "inherit" });
    if (rc.status === 0) break;
    console.warn(`rcedit attempt ${attempt} failed (${rc.status}); retrying`);
  }
  if (!rc || rc.status !== 0) throw new Error("rcedit failed with status " + (rc && rc.status));
  // The stock Electron runtime requires --no-sandbox when launched from an
  // elevated Windows session. Keep it as AgiCode-runtime.exe and expose a tiny
  // native AgiCode.exe launcher that supplies the switch at process creation.
  fs.renameSync(path.join(outDir, "AgiCode.exe"), path.join(outDir, "AgiCode-runtime.exe"));
  const csc = "C:/Windows/Microsoft.NET/Framework64/v4.0.30319/csc.exe";
  const launcherOut = path.join(outDir, "AgiCode.exe");
  const cscResult = spawnSync(csc, [
    "/nologo", "/target:winexe", "/optimize+",
    "/win32icon:" + path.join(ROOT, "assets", "icon.ico"),
    "/out:" + launcherOut,
    "/reference:System.Windows.Forms.dll",
    path.join(ROOT, "launcher", "AgiCodeLauncher.cs"),
  ], { stdio: "inherit" });
  if (cscResult.status !== 0) throw new Error("launcher compilation failed with status " + cscResult.status);
  fs.copyFileSync(path.join(ROOT, "launcher", "AgiCode-safe-launch.cmd"), path.join(outDir, "AgiCode-safe-launch.cmd"));
  fs.copyFileSync(path.join(ROOT, "launcher", "AgiCode-stop.cmd"), path.join(outDir, "AgiCode-stop.cmd"));
  const resources = path.join(outDir, "resources");
  fs.mkdirSync(resources, { recursive: true });
  console.log("[asar ] pack app/ -> resources/app.asar");
  await createPackage(common.dir, path.join(resources, "app.asar"));
  addLooseResources(resources, "win32", "x64");
  console.log(`[done ] ${outDir}`);
  process.exit(0);
}

const outputs = await packager(options);
for (const outDir of outputs) {
  const arch = path.basename(outDir).split("-").pop();
  const resources = path.join(outDir, "AgiCode.app", "Contents", "Resources");
  addLooseResources(resources, platform, arch);
  console.log(`[done ] ${outDir}`);
}
