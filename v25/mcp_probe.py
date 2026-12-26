"""Opt-in MCP initialization diagnostics. Never return response bodies or tokens."""
import json
import re
import urllib.error
import urllib.request
from urllib.parse import urlsplit


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def probe(entry, env):
    if entry.get("disabled"):
        return "disabled"
    if entry.get("type") != "remote":
        return "local runtime discovery unverified"
    url = entry.get("url", "")
    if urlsplit(url).scheme != "https":
        return "unsupported URL"
    headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    for name, value in entry.get("headers", {}).items():
        missing = []
        def replace(match):
            key = match.group(1)
            if not env.get(key):
                missing.append(key)
            return env.get(key, "")
        value = re.sub(r"\{env:([A-Z_][A-Z0-9_]*)\}", replace, value)
        if missing:
            return "missing key"
        if "{env:" in value or "\r" in value or "\n" in value:
            return "unresolved substitution"
        headers[name] = value
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                       "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                                  "clientInfo": {"name": "factory-doctor", "version": "25"}}}).encode()
    try:
        req = urllib.request.Request(url, data=body, headers=headers, method="POST")
        with urllib.request.build_opener(NoRedirect).open(req, timeout=8) as response:
            content = response.read(65536)
            if response.headers.get_content_type() == "text/event-stream":
                content = next((line[5:].strip() for line in content.splitlines()
                                if line.startswith(b"data:") and b'"id"' in line), b"")
            result = json.loads(content)
            return "connected" if "result" in result and "protocolVersion" in result["result"] else "protocol failure"
    except urllib.error.HTTPError as error:
        status = "authentication failed" if error.code in (401, 403) else "HTTP failure"
        error.close()
        return status
    except (OSError, ValueError, TypeError):
        return "connectivity or protocol failure"
