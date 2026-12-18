# Phase 12C CLI path-gate diagnostic contract

Owner of test code: QA Lead (`tests/` only). Director owns this contract, read-only live baselines,
integration runs, `CLI_PATH_GATE_ROOT_CAUSE.md` and `PHASE_12C_REPORT.md`. The normative migration
acceptance catalogue remains `fixtures/phase4/architecture/MIGRATION_CONTRACT.md` A-M1..A-M25;
this file cannot weaken or replace those assertions.

1. Run a **separate minimal reproduction** before changing the full migration harness. Create a
   fresh private Temp home/cwd/config/data/state/cache per run, no real config or credentials, and
   remove it in `finally`. Compare exact command forms under the **same environment**:
   installed Windows `.cmd` shim invoked as the existing harness does; the underlying installed
   `.exe` if it exists; documented `debug paths config` with and without `--standalone`; installed
   `debug paths --help` only under sandbox. No `opencode run`, `mcp list`, `debug config` or model
   selection. Never use the live service. The path-only command must be shown to avoid starting a
   server/DB before accepting a no-standalone form (OpenCode v2.5.1 docs say it does not).
2. Capture safe argument tokens, actual executable type/version, exit code, **allowlisted stderr
   error class and exact recognized rejected option only**, stdout path containment classification,
   cwd classification, and named inherited/overridden env *keys* (not values). Never print raw
   command output, credential-bearing config, paths with user names or all environment variables.
   Record whether an invocation failed at process launch, timed out, or returned an error.
3. Successful path-only form: config path exactly equals Temp home/.config/opencode, and every
   relevant reported path is inside Temp. If any category cannot be isolated, stop fail-closed;
   investigate the platform-specific mapping, not a skip. Mutation: point the *disposable*
   XDG_CONFIG_HOME at another Temp directory outside this run's sandbox and prove the same
   containment checker refuses it; neither path may be live. Verify no writes outside sandbox
   except the deliberately created mutation directory, and only after baseline hashes.
4. QA implements the bounded diagnostic code and harness fix **only after director demonstrates
   cause from actual diagnostic output**. QA does not execute self-authored test scripts. Director
   runs them and records exact exits. At most two focused correction attempts per newly observed
   failure; stop rather than route around a denied tool/shell rule.
5. A-M17..A-M21, MCP/plugin initialization, Stage 5 EM retirement and model historical equality
   do not pass merely because paths pass. No live config write, model-state write, push, publish,
   tag, real remote, or global install is authorized.
