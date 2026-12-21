# Factory repository instructions

- Use factory-director as the primary orchestrator and the configured specialists
  for substantial independent work. Launch ready children without waiting for
  earlier children to finish. Keep write scopes disjoint.
- Evaluate, implement, test, repair and recheck autonomously. Ask the user for
  approval before deletion or when plan approval is requested. Auto-accept
  does not count as user approval.
- Keep credentials out of logs and source control. Do not publish, deploy, push
  or merge without explicit authorization.
- Do not modify the live global OpenCode profile during development. Test
  installers with a separate target and preserve the selected model/provider.
- Run `python scripts/verify.py` and report actual results and blockers.
- Keep generated files and private backups out of source control.
