#!/usr/bin/env python3
"""The one loader for the factory's version identity.

Reads config/source/versions.json, requires the identity keys, checks that the VERSION
file mirrors the installer version, and checks that the release artifact name is
exactly configuration + installer. Nothing else in scripts/ or config/ should
spell a configuration or installer version.

Usage: python scripts/version_info.py
Exit 0 = consistent, 1 = missing key or mismatched VERSION/artifact.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from config_paths import ROOT, source

VERSIONS = source("versions.json")
VERSION_FILE = ROOT / "VERSION"
REQUIRED = ("configuration", "installer", "artifact")


def _doc() -> dict:
    data = json.loads(VERSIONS.read_text(encoding="utf-8"))
    missing = [key for key in REQUIRED if not str(data.get(key) or "").strip()]
    if missing:
        raise ValueError(f"config/source/versions.json is missing required keys: {missing}")
    mirrored = VERSION_FILE.read_text(encoding="utf-8").strip()
    if mirrored != data["installer"]:
        raise ValueError(f"VERSION {mirrored!r} does not mirror installer {data['installer']!r}")
    composed = f"opencode-software-factory-{data['configuration']}-{data['installer']}"
    if data["artifact"] != composed:
        raise ValueError(f"artifact {data['artifact']!r} != configuration + installer {composed!r}")
    return data


def configuration() -> str:
    return _doc()["configuration"]


def installer() -> str:
    return _doc()["installer"]


def artifact() -> str:
    return _doc()["artifact"]


def main() -> int:
    try:
        doc = _doc()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"FAIL  {exc}")
        return 1
    print(f"configuration={doc['configuration']}")
    print(f"installer={doc['installer']}")
    print(f"artifact={doc['artifact']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
