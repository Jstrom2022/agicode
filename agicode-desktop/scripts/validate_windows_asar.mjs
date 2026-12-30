#!/usr/bin/env node
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";
import { extractFile, getRawHeader } from "@electron/asar";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const APP = path.join(ROOT, "app");
const OUT = path.join(ROOT, "dist", "AgiCode-win32-x64");
const ASAR = path.join(OUT, "resources", "app.asar");
const LOOSE = path.join(ROOT, "resources");
const sha = (data) => crypto.createHash("sha256").update(data).digest("hex");

const header = getRawHeader(ASAR);
const files = [];
function walk(node, prefix = "") {
  for (const [name, item] of Object.entries(node.files)) {
    const rel = prefix ? prefix + "/" + name : name;
    if (item.files) walk(item, rel);
    else if (!item.link) files.push(rel);
  }
}
walk(header.header);
const mismatches = [];
for (const rel of files) {
  const packed = extractFile(ASAR, rel.replaceAll("/", path.sep));
  const source = fs.readFileSync(path.join(APP, ...rel.split("/")));
  if (sha(packed) !== sha(source)) mismatches.push(rel);
}
const pkg = JSON.parse(extractFile(ASAR, "package.json").toString("utf8"));
const looseChecks = [];
for (const p of fs.readdirSync(LOOSE, { recursive: true, withFileTypes: true })) {
  if (!p.isFile()) continue;
  const rel = path.relative(LOOSE, path.join(p.parentPath, p.name)).replaceAll("\\", "/");
  const target = path.join(OUT, "resources", ...rel.split("/"));
  const ok = fs.existsSync(target) && sha(fs.readFileSync(target)) === sha(fs.readFileSync(path.join(LOOSE, ...rel.split("/"))));
  looseChecks.push({ path: rel, matches: ok });
}
const report = {
  asar: {
    path: "dist/AgiCode-win32-x64/resources/app.asar",
    size: fs.statSync(ASAR).size,
    sha256: sha(fs.readFileSync(ASAR)),
    packedFileCount: files.length,
    sourceFileCount: fs.readdirSync(APP, { recursive: true, withFileTypes: true }).filter((x) => x.isFile()).length,
    mismatches,
    allPackedFilesMatchSource: mismatches.length === 0,
    package: pkg,
  },
  looseResources: {
    count: looseChecks.length,
    allMatchPayloadResources: looseChecks.every((x) => x.matches),
    mismatches: looseChecks.filter((x) => !x.matches),
  },
  launcher: {
    path: "dist/AgiCode-win32-x64/AgiCode.exe",
    size: fs.statSync(path.join(OUT, "AgiCode.exe")).size,
    sha256: sha(fs.readFileSync(path.join(OUT, "AgiCode.exe"))),
  },
  runtime: {
    path: "dist/AgiCode-win32-x64/AgiCode-runtime.exe",
    size: fs.statSync(path.join(OUT, "AgiCode-runtime.exe")).size,
    sha256: sha(fs.readFileSync(path.join(OUT, "AgiCode-runtime.exe"))),
  },
};
const reportPath = path.join(ROOT, "reports", "windows-app-validation.json");
fs.mkdirSync(path.dirname(reportPath), { recursive: true });
fs.writeFileSync(reportPath, JSON.stringify(report, null, 2) + "\n");
console.log(JSON.stringify(report, null, 2));
if (mismatches.length || !report.looseResources.allMatchPayloadResources || files.length !== report.asar.sourceFileCount) process.exitCode = 1;
