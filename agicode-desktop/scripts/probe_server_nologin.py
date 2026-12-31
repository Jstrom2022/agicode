#!/usr/bin/env python3
"""Verify the patched local AgiCode server in local mode with no login.

Scenario 1: brand-new empty AGICODE_HOME.
Scenario 2: a pre-seeded legacy setting.json containing a fake AgiCode auth token,
            refresh token and failover/manual relay key. The patched build must
            still report relay.mode=local and login=null, block relayLogin, and
            allow login-free LAN pairing (getAgiCodechannelPair + mintEnrollmentCode).
"""
from __future__ import annotations

import json
import os
import platform
import shutil
import socket
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SMOKE = ROOT / "smoke-nologin"
HOME = SMOKE / "home"
WORK = SMOKE / "work"
REPORT = ROOT / "reports" / "server-nologin-probe.json"
NODE = os.environ.get("AGICODE_NODE") or shutil.which("node") or "node"
PORT = 49391
TOKEN = "local-probe-token"


def stop_proc(proc: subprocess.Popen) -> None:
    if proc.poll() is not None:
        return
    if platform.system() == "Windows":
        subprocess.run(["taskkill.exe", "/PID", str(proc.pid), "/T", "/F"], capture_output=True)
    else:
        proc.terminate()
    try:
        proc.wait(timeout=5)
    except Exception:
        proc.kill()
        try:
            proc.wait(timeout=3)
        except Exception:
            pass


def run_probe(label: str, env: dict, server_entry: Path) -> dict:
    out_path, err_path = SMOKE / f"{label}.stdout.log", SMOKE / f"{label}.stderr.log"
    result = {"serverStarted": False, "probe": None}
    with out_path.open("wb") as out, err_path.open("wb") as err:
        proc = subprocess.Popen(
            [NODE, str(server_entry), "serve", "--port", str(PORT), "--host", "127.0.0.1"],
            cwd=HOME,
            env=env,
            stdout=out,
            stderr=err,
        )
        try:
            deadline = time.time() + 20
            while time.time() < deadline:
                try:
                    with socket.create_connection(("127.0.0.1", PORT), timeout=0.3):
                        result["serverStarted"] = True
                        break
                except OSError:
                    time.sleep(0.2)
            if result["serverStarted"]:
                probe = subprocess.run(
                    [NODE, str(ROOT / "scripts" / "probe_ws_nologin.cjs"), str(PORT), TOKEN],
                    capture_output=True,
                    text=True,
                    timeout=15,
                )
                result["probeExit"] = probe.returncode
                try:
                    result["probe"] = json.loads(probe.stdout)
                except Exception:
                    result["probeStdout"] = probe.stdout[-2000:]
                    result["probeStderr"] = probe.stderr[-2000:]
        finally:
            stop_proc(proc)
    result["stdoutTail"] = out_path.read_text("utf-8", errors="replace")[-2500:]
    result["stderrTail"] = err_path.read_text("utf-8", errors="replace")[-2500:]
    probe_data = result.get("probe") or {}
    login_blocked = probe_data.get("relayLoginBlocked")
    result["success"] = bool(
        result["serverStarted"]
        and probe_data.get("connected")
        and probe_data.get("relayMode") == "local"
        and probe_data.get("relay", {}).get("login") in (None, {})
        and probe_data.get("relay", {}).get("enabled") is False
        and (login_blocked is None or (login_blocked.get("phase") == "idle" and not login_blocked.get("url")))
        and bool((probe_data.get("pair") or {}).get("hasNodeId"))
        and bool((probe_data.get("enrollment") or {}).get("hasCode"))
    )
    return result


def main() -> int:
    if SMOKE.exists():
        shutil.rmtree(SMOKE)
    HOME.mkdir(parents=True)
    WORK.mkdir(parents=True)
    server_entry = ROOT / "resources" / "server.cjs"
    env = dict(os.environ)
    env.pop("ELECTRON_RUN_AS_NODE", None)
    env.update(
        AGICODE_HOME=str(HOME),
        AGICODE_LOCAL_TOKEN=TOKEN,
        AGICODE_APP_VERSION="1.0.1",
        AGICODE_WORKDIR=str(WORK),
    )
    report = {"serverEntry": str(server_entry), "freshHome": run_probe("fresh", env, server_entry)}
    report["homeFilesAfterFresh"] = sorted(
        str(p.relative_to(HOME)) for p in HOME.rglob("*") if p.is_file()
    )

    # Seed a legacy account + cloud/manual relay configuration.
    setting_path = HOME / "setting.json"
    setting = json.loads(setting_path.read_text("utf-8"))
    setting["auth"] = {
        "token": "legacy.fake.platform-access-token",
        "refreshToken": "legacy.fake.refresh-token",
        "exp": 4102444800,
        "userId": "legacy-user-123",
        "name": "Legacy User",
    }
    setting["failover"] = {"enabled": True, "manualKey": "legacy-manual-relay-key"}
    setting_path.write_text(json.dumps(setting, indent=2), "utf-8")
    report["seededLegacyLogin"] = run_probe("seeded", env, server_entry)
    report["success"] = bool(report["freshHome"]["success"] and report["seededLegacyLogin"]["success"])
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    summary = {
        "success": report["success"],
        "freshHome": {
            "success": report["freshHome"]["success"],
            "relayMode": report["freshHome"].get("probe", {}).get("relayMode"),
            "relay": report["freshHome"].get("probe", {}).get("relay"),
            "pair": report["freshHome"].get("probe", {}).get("pair"),
            "enrollment": report["freshHome"].get("probe", {}).get("enrollment"),
            "relayLoginBlocked": report["freshHome"].get("probe", {}).get("relayLoginBlocked"),
        },
        "seededLegacyLogin": {
            "success": report["seededLegacyLogin"]["success"],
            "relayMode": report["seededLegacyLogin"].get("probe", {}).get("relayMode"),
            "relay": report["seededLegacyLogin"].get("probe", {}).get("relay"),
            "pair": report["seededLegacyLogin"].get("probe", {}).get("pair"),
            "enrollment": report["seededLegacyLogin"].get("probe", {}).get("enrollment"),
            "relayLoginBlocked": report["seededLegacyLogin"].get("probe", {}).get("relayLoginBlocked"),
        },
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    shutil.rmtree(SMOKE, ignore_errors=True)
    return 0 if report["success"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
