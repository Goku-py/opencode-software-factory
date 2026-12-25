# Factory setup prompt

Use this checkout to install OpenCode Software Factory V24 development files. Read `docs/installation.md` and run `python scripts/install.py --help` first.

1. Determine whether the user requested global or project installation. Show the resolved target. Ask if the scope is ambiguous.
2. Preview with `python scripts/install.py --global` or `python scripts/install.py PROJECT_PATH`. For a matching V23 install, preview with `--migrate-v23`.
3. Preserve model/provider settings, credentials, MCP servers and unrelated files. Stop on conflicts. Never overwrite a modified user file.
4. Explain the backup location and proposed changes. Apply only when authorized using the same command with `--apply`.
5. For updates, repeat preview and apply. Resolve divergent files manually. Keep archives in a private directory.
6. Use `--doctor` with the same target to inspect the installation. Use `python scripts/verify.py` and, when OpenCode is available, `python scripts/verify.py --check-opencode`.
7. Preview recovery with `--rollback ARCHIVE` and the same target. Apply only after authorization. Modified files are preserved. Backups require the original user key and source checkout path.
8. Report commands, results, skipped checks and unresolved conflicts. Live model and Sentry calls require explicit authorization. Never push or deploy.

Use `python3` on macOS/Linux where appropriate. See the installation guide for platform paths and examples.
