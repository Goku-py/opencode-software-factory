"""Load an optional local dotenv file into a child process environment."""
import os
from pathlib import Path
import re

KEYS = ("FIRECRAWL_API_KEY", "CONTEXT7_API_KEY", "GITHUB_TOKEN")


def standard_config_directory(environ=None):
    env = os.environ if environ is None else environ
    base = Path(env["XDG_CONFIG_HOME"]) if env.get("XDG_CONFIG_HOME") else Path.home() / ".config"
    return (base / "opencode").absolute()


def legacy_override(environ=None):
    env = os.environ if environ is None else environ
    override = env.get("OPENCODE_CONFIG_DIR")
    if not override:
        return False
    legacy = standard_config_directory(env).with_name("opencode-v24")
    return os.path.normcase(os.path.abspath(override)) == os.path.normcase(str(legacy))


def config_directory(environ=None):
    env = os.environ if environ is None else environ
    if legacy_override(env):
        return standard_config_directory(env)
    if env.get("OPENCODE_CONFIG_DIR"):
        return Path(env["OPENCODE_CONFIG_DIR"]).absolute()
    return standard_config_directory(env)


def env_path(environ=None, config_dir=None):
    return (Path(config_dir) if config_dir is not None else config_directory(environ)) / ".env"


def child_environment(root, environ=None, config_dir=None):
    env = dict(os.environ if environ is None else environ)
    if legacy_override(env):
        env["OPENCODE_CONFIG_DIR"] = str(standard_config_directory(env))
    # Project .env files are deliberately never loaded. The root argument is
    # retained for callers that also use it as the OpenCode working directory.
    path = env_path(env, config_dir)
    if not path.exists():
        return env
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 65536:
        raise ValueError("Unsafe .env file")
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        key, sep, value = line.partition("=")
        key, value = key.strip(), value.strip()
        if not sep or not re.fullmatch(r"[A-Z_][A-Z0-9_]*", key):
            raise ValueError("Invalid .env entry")
        if key not in KEYS:
            continue
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        if value:
            env.setdefault(key, value)
    return env


def key_status(env):
    return {key: ("missing" if not env.get(key) else
                  "unresolved" if "{" in env[key] or value_placeholder(env[key]) else "present")
            for key in KEYS}


def value_placeholder(value):
    return value.startswith("$") or value in ("changeme", "YOUR_API_KEY")
