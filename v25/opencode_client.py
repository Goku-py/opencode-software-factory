"""Launch OpenCode without passing model prompts through a Windows shell."""
import os
from pathlib import Path
import shutil
import subprocess


def executable():
    found = shutil.which("opencode")
    if not found:
        raise ValueError("OpenCode unavailable")
    path = Path(found)
    if os.name == "nt" and path.suffix.lower() in (".cmd", ".bat", ".ps1", ""):
        # npm's Windows shim points at this native binary. Never execute the
        # shim with untrusted arguments or fall back to shell=True.
        shim = Path(shutil.which("opencode.cmd") or found)
        native = shim.parent / "node_modules/@opencode/cli/bin/opencode.exe"
        if not native.is_file():
            raise ValueError("Native OpenCode executable unavailable; install a native executable")
        return str(native)
    if os.name == "nt" and path.suffix.lower() != ".exe":
        raise ValueError("Unsupported OpenCode launcher")
    return str(path)


def run_agent(root, env, agent, prompt, timeout=300):
    return subprocess.run(
        [executable(), "run", "--standalone", "--agent", agent, "--format", "json"],
        input=prompt, cwd=root, env=env, capture_output=True,
        text=True, encoding="utf8", timeout=timeout,
    )


def parse_events(output):
    import json
    texts, tools = [], []
    for line in output.splitlines():
        try:
            event = json.loads(line)
            part = event.get("part", {})
            if event.get("type") == "text" and isinstance(part.get("text"), str):
                texts.append(part["text"])
            if event.get("type") == "tool_use":
                state = part.get("state", {})
                entry = {"tool": part.get("tool"), "status": state.get("status")}
                inputs = state.get("input", {})
                if isinstance(inputs, dict):
                    for key in ("agent", "subagent_type", "name"):
                        if isinstance(inputs.get(key), str):
                            entry[key] = inputs[key]
                tools.append(entry)
        except (ValueError, AttributeError, TypeError):
            continue
    return texts, tools


def parse_review(texts, revision):
    import json
    decoder = json.JSONDecoder()
    for text in reversed(texts):
        for index, char in enumerate(text):
            if char != "{":
                continue
            try:
                value, _ = decoder.raw_decode(text[index:])
            except ValueError:
                continue
            if not isinstance(value, dict) or value.get("snapshot") != revision:
                continue
            evidence = value.get("evidence")
            findings = value.get("findings")
            approved = value.get("approved")
            if (not isinstance(evidence, str) or not evidence.strip()
                or not isinstance(findings, list)
                or any(not isinstance(f, dict) or not isinstance(f.get("finding"), str)
                       or not f["finding"].strip() for f in findings)
                or type(approved) is not bool or (approved and findings)
                or (not approved and not findings)):
                continue
            return value
    return None
