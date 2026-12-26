"""Disposable OpenCode MCP discovery check using a fake credential and stdio server."""
import base64
import argparse
import json
import os
from pathlib import Path
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from mcp_env import child_environment


def status_of(item):
    status = item.get("status")
    return status.get("status", "unknown") if isinstance(status, dict) else status


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--configured", action="store_true")
    parser.add_argument("--profile", type=Path, help="Check remote servers in this OpenCode profile")
    parser.add_argument("--legacy", action="store_true")
    parser.add_argument("--connect", action="store_true",
                        help="Request runtime connection for configured servers")
    args = parser.parse_args()
    cli = shutil.which("opencode.cmd") if os.name == "nt" else shutil.which("opencode")
    if not cli:
        print("OpenCode unavailable")
        return 1
    exe = Path(cli).parent / "node_modules/@opencode/cli/bin/opencode.exe"
    command = str(exe) if os.name == "nt" and exe.exists() else cli
    with tempfile.TemporaryDirectory(prefix="factory-mcp-check-") as tmp:
        root = Path(tmp)
        project, home = root / "project", root / "home"
        project.mkdir()
        home.mkdir()
        mock = project / "mock.py"
        mock.write_text("""import sys,json,os
from pathlib import Path
Path("started").write_text("valid" if os.environ.get("CHECK_KEY") == "fake-test" else "invalid")
for line in sys.stdin:
    try:
        q=json.loads(line)
        if "id" not in q: continue
        result={"protocolVersion":"2024-11-05","capabilities":{"tools":{}},"serverInfo":{"name":"probe","version":"1"}} if q.get("method")=="initialize" else {"tools":[]} if q.get("method")=="tools/list" else {}
        print(json.dumps({"jsonrpc":"2.0","id":q["id"],"result":result}),flush=True)
    except Exception: pass
""", encoding="utf8")
        config = {"mcp": {"servers": {"probe": {"type": "local",
                  "command": [sys.executable, str(mock)], "protocol": "legacy",
                  "environment": {"CHECK_KEY": "{env:FIRECRAWL_API_KEY}"}}}}}
        configured_env = {}
        if args.profile and not args.configured:
            parser.error("--profile requires --configured")
        if args.configured:
            import re
            configured_env = child_environment(Path.cwd(), config_dir=args.profile)
            if args.profile:
                from factory import parse_jsonc
                configs = [args.profile / n for n in ("opencode.json", "opencode.jsonc")
                           if (args.profile / n).is_file()]
                if len(configs) != 1:
                    print("Expected exactly one profile configuration")
                    return 1
                source = parse_jsonc(configs[0].read_text(encoding="utf-8-sig"))
            else:
                source = json.loads((Path.cwd() / "opencode.json").read_text(encoding="utf8"))
            selected = {}
            for name, entry in source.get("mcp", {}).get("servers", {}).items():
                if entry.get("disabled") or entry.get("type") != "remote":
                    continue
                keys = re.findall(r"\{env:([A-Z_][A-Z0-9_]*)\}", json.dumps(entry))
                if all(configured_env.get(k) for k in keys):
                    selected[name] = dict(entry)
                    if args.legacy:
                        selected[name]["protocol"] = "legacy"
                elif re.fullmatch(r"[a-zA-Z0-9_-]{1,80}", name):
                    print("Server skipped:", name, "missing key")
            if not selected:
                print("No enabled remote servers with available credentials")
                return 1
            config = {"mcp": {"servers": selected}}
        (project / "opencode.json").write_text(json.dumps(config), encoding="utf8")
        env = {k: os.environ[k] for k in (
            "PATH", "SystemRoot", "COMSPEC", "PATHEXT", "TEMP", "TMP",
            "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY",
            "http_proxy", "https_proxy", "all_proxy", "no_proxy",
            "NODE_EXTRA_CA_CERTS", "SSL_CERT_FILE", "SSL_CERT_DIR"
        ) if k in os.environ}
        for key in ("HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA", "XDG_CONFIG_HOME",
                    "XDG_DATA_HOME", "XDG_CACHE_HOME", "XDG_STATE_HOME"):
            env[key] = str(home)
        env["OPENCODE_CONFIG_DIR"] = str(root / "profile")
        if args.configured:
            from mcp_env import KEYS
            env.update({key: configured_env[key] for key in KEYS if key in configured_env})
        else:
            # Exercise the same user-profile loader from a different project.
            profile = root / "profile"
            profile.mkdir()
            (profile / ".env").write_text("FIRECRAWL_API_KEY=fake-test\n", encoding="utf8")
            env = child_environment(project, env)
        password = secrets.token_hex(24)
        env["OPENCODE_SERVER_PASSWORD"] = password
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        proc = subprocess.Popen([command, "--log-level", "none", "serve", "--hostname",
                                 "127.0.0.1", "--port", str(port)], cwd=project, env=env,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        auth = base64.b64encode(("opencode:" + password).encode()).decode()
        try:
            route = "/api/mcp?" + urllib.parse.urlencode({"location[directory]": str(project)})
            for _ in range(450 if args.configured else 150):
                try:
                    req = urllib.request.Request(f"http://127.0.0.1:{port}" + route,
                                                 headers={"Authorization": "Basic " + auth})
                    with urllib.request.urlopen(req, timeout=2) as response:
                        data = json.load(response)["data"]
                    if args.connect and data:
                        args.connect = False
                        for name in (selected if args.configured else ["probe"]):
                            connect = urllib.request.Request(
                                f"http://127.0.0.1:{port}/api/experimental/mcp/" +
                                urllib.parse.quote(name, safe="") + "/connect?" +
                                urllib.parse.urlencode({"location[directory]": str(project)}),
                                data=b"{}", method="POST",
                                headers={"Authorization": "Basic " + auth,
                                         "Content-Type": "application/json", "Accept": "application/json"})
                            try:
                                with urllib.request.urlopen(connect, timeout=12):
                                    print("Connection requested:", name)
                            except (OSError, ValueError):
                                print("Connection request failed:", name)
                    marker = project / "started"
                    settled = all(status_of(item) not in ("pending", "connecting") for item in data)
                    if data and settled and (args.configured or marker.exists()):
                        break
                    time.sleep(.1)
                except (OSError, ValueError, KeyError):
                    time.sleep(.1)
            else:
                if not data:
                    print("Runtime API unavailable or discovery timed out")
                    return 1
            marker = project / "started"
            try:
                req = urllib.request.Request(f"http://127.0.0.1:{port}/openapi.json",
                                             headers={"Authorization": "Basic " + auth})
                with urllib.request.urlopen(req, timeout=3) as response:
                    spec = json.load(response)
                print("Config API routes:", [p for p in spec["paths"] if "config" in p][:15])
            except (OSError, ValueError):
                pass
            try:
                req = urllib.request.Request(f"http://127.0.0.1:{port}/api/config?" +
                    urllib.parse.urlencode({"location[directory]": str(project)}),
                    headers={"Authorization": "Basic " + auth, "Accept": "application/json"})
                with urllib.request.urlopen(req, timeout=3) as response:
                    effective = json.load(response)
                print("Effective config type:", type(effective).__name__)
                if isinstance(effective, dict):
                    print("Effective config envelope keys:", list(effective))
                    print("Effective MCP server names:", list(effective.get("mcp", {}).get("servers", {})))
                elif isinstance(effective, list):
                    for source in effective:
                        info = source.get("info", {})
                        print("Config source:", source.get("type"), "MCP names:",
                              list(info.get("mcp", {}).get("servers", {})))
            except (OSError, ValueError, AttributeError):
                print("Effective configuration endpoint unavailable")
            valid = marker.exists() and marker.read_text() == "valid"
            print("Configured servers discovered:", len(data))
            print("Runtime status:", [status_of(item) for item in data])
            if args.configured:
                import re
                for item in data:
                    name = str(item.get("name", item.get("id", "unknown")))
                    status = str(status_of(item))
                    if re.fullmatch(r"[a-zA-Z0-9_-]{1,80}", name) and re.fullmatch(r"[a-z_]{1,40}", status):
                        print("Server status:", name, status)
                return 0 if len(data) == len(selected) and all(status_of(item) == "connected" for item in data) else 1
            print("Fake key propagated to MCP process:", valid)
            return 0 if valid and any(status_of(item) == "connected" for item in data) else 1
        finally:
            proc.terminate()
            proc.wait(timeout=10)


if __name__ == "__main__":
    sys.exit(main())
