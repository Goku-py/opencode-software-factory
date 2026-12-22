#!/usr/bin/env python3
"""Single resolver for the V22 configuration layout.

No script hardcodes a configuration path: it asks this module.

  config/source/     authored inputs (versions, catalog, inventories, registry, dependencies)
  config/generated/  reproducible outputs (template permissions, routing, component manifest)
  config/policy/     policy documents
  config/schema/     JSON schemas for the policy documents
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG_DIR = ROOT / "config"
SOURCE_DIR = CONFIG_DIR / "source"
GENERATED_DIR = CONFIG_DIR / "generated"
POLICY_DIR = CONFIG_DIR / "policy"
SCHEMA_DIR = CONFIG_DIR / "schema"


def source(name: str) -> Path:
    return SOURCE_DIR / name


def generated(name: str) -> Path:
    return GENERATED_DIR / name


def policy(name: str) -> Path:
    return POLICY_DIR / name


def schema(name: str) -> Path:
    return SCHEMA_DIR / name
