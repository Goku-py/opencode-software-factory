# OpenCode Software Factory

**V24.0.0-dev** preserves the 25-agent roster and adds a preview-first global/project installer, scoped dispatch runtime and project-local engineering services. This is a development build. Real model dispatch, live integrations and independent release review remain unverified.

## Start here

Use Python 3.11+, Node.js and OpenCode. The isolated runtime checks were run with OpenCode 2.6.7 on Windows. OpenCode, the factory and the installer have separate versions.

From this checkout in PowerShell

~~~powershell
python scripts/install.py --global
python scripts/install.py --global --apply
python scripts/install.py C:\path\to\project
python scripts/install.py C:\path\to\project --apply
python scripts/verify.py
python scripts/verify.py --check-opencode
~~~

For macOS/Linux use `python3` and a POSIX project path. Choose either installation scope, or install both when the project needs a local copy. Preview does not write. Apply changes the selected profile or project and creates a private recovery archive. Review the displayed target and archive first.

See the [installation and recovery guide](docs/installation.md), [runtime guide](docs/runtime.md), [capability audit](docs/v24-audit.md), [verification report](docs/v24-verification.md) and [canonical setup prompt](prompt.md). Existing V23 design documents remain historical references.

See [harness operations](docs/harness.md) and [version control and delivery](docs/version-control.md) for optional integrations and release controls.

## Development

The checkout's root OpenCode configuration and generated agent files retain the V23 development profile. The V24 installer packages its own dispatcher and runtime into the selected target. No command installs global software or changes the selected model or provider automatically.

The project uses the Python standard library for its core services. Browser checks and Gitleaks are optional. Live Sentry and model calls require explicit opt-in.
