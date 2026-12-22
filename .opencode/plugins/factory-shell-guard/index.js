// Factory Shell Guard - deny-only pre-execution veto for shell writes.
//
// Registers the `execute.before` tool hook and, for shell/bash tool calls only,
// runs scripts/factory_shell_check.py with the command on STDIN. The CLI exits
// 0 (permit), 3 (deny) or 2 (usage/input error).
//
// Two failure modes, deliberately different:
//   MISCONFIGURATION = INERT + LOUD. No shell-check CLI can be found, or the
//     directory is not a factory project. The guard permits everything and logs
//     one bounded `shell.guard.unavailable` event with the paths it tried. A
//     missing file must never brick a profile.
//   RUNTIME FAILURE = DENY. Once a CLI is found and the project is a factory
//     project, a timeout, a spawn error, exit 3 or exit 2 from the CLI is a
//     deny (fail closed).
//
// CLI resolution is layout-aware and uses the first existing file:
//   $FACTORY_SHELL_CHECK,
//   <project>/scripts/factory_shell_check.py,
//   <repo>/scripts/factory_shell_check.py (plugin three levels down),
//   <profile>/scripts/factory_shell_check.py (installed profile).
//
// Runtime API status (probed against the installed opencode 2.6.5 binary):
//   VERIFIED   the hook name `execute.before` exists (also `execute.after`,
//              already used by factory-runtime).
//   VERIFIED   the shell tool is identified as `shell` (the binary carries
//              `kind="shell"`) and a shell call carries a `command`.
//   UNVERIFIED the event property path for the tool name and command
//              (`args.command` vs `input.command` vs `properties...`) and the
//              exact rejection shape (throwing vs a returned directive). The
//              readers below accept the plausible shapes defensively and the
//              hook throws to reject, the fail-closed choice.
//
// It never logs the command, the environment or file contents - only bounded
// metadata (status, agent id, paths and hashes).
import { execFileSync, spawn } from "node:child_process";
import { createHash } from "node:crypto";
import { closeSync, existsSync, lstatSync, openSync, readFileSync, readSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

import { openLogSink } from "../factory-runtime/index.js";
import { bounded as boundedList, classifyChanges, guardMode, parsePorcelainZ,
         resolveCliPath, unavailableEvent } from "./audit.mjs";

const HERE = dirname(fileURLToPath(import.meta.url));
const CATALOG = resolve(HERE, "..", "..", "..", "config", "source", "agent-catalog.json");
const PATHS_POLICY = resolve(HERE, "..", "..", "..", "config", "policy", "paths.json");
const PYTHON = process.env.FACTORY_PYTHON || "python";
const TIMEOUT_MS = 10000;
const MAX_CAPTURE = 4096;
// Post-execution audit bounds: cheap, bounded and fail-open by construction.
const AUDIT_MAX_PATHS = 400;
const AUDIT_MAX_FILE_BYTES = 64 * 1024;
const AUDIT_MAX_TOTAL_BYTES = 2 * 1024 * 1024;
const AUDIT_GIT_TIMEOUT_MS = 5000;
const AUDIT_MAX_EVENT_PATHS = 50;


function cliCandidates(projectDir) {
  return [
    process.env.FACTORY_SHELL_CHECK,
    resolve(projectDir, "scripts", "factory_shell_check.py"),
    resolve(HERE, "..", "..", "..", "scripts", "factory_shell_check.py"),
    resolve(HERE, "..", "..", "scripts", "factory_shell_check.py"),
  ].filter(Boolean);
}


// A global install must not police unrelated directories: enforce only when the
// project actually carries the factory policy or the shell-check CLI.
function isFactoryProject(projectDir) {
  return existsSync(resolve(projectDir, "config", "policy"))
    || existsSync(resolve(projectDir, "scripts", "factory_shell_check.py"));
}

function firstString(...values) {
  return values.find((value) => typeof value === "string" && value.length > 0);
}

function toolName(event) {
  return firstString(event?.tool, event?.toolName, event?.name,
    event?.properties?.tool, event?.properties?.toolName);
}

function agentId(event) {
  return firstString(event?.agentID, event?.agent, event?.agentId,
    event?.properties?.agentID, event?.properties?.agent);
}

function commandOf(event) {
  return firstString(event?.args?.command, event?.arguments?.command,
    event?.input?.command, event?.command, event?.properties?.args?.command,
    event?.properties?.input?.command, event?.properties?.command);
}

function isShellTool(name) {
  return typeof name === "string" && ["shell", "bash"].includes(name.toLowerCase());
}

function sanitize(text) {
  return String(text || "").replace(/[\u0000-\u001f\u007f]+/g, " ").trim().slice(0, 300);
}

// Resolve (never reject the promise): true = permit, false = deny.
function runGuard(command, agent, cliPath) {
  return new Promise((resolveGuard) => {
    let child;
    try {
      child = spawn(PYTHON, [cliPath, "--agent", agent], {
        stdio: ["pipe", "pipe", "pipe"],
        windowsHide: true,
      });
    } catch (_) {
      resolveGuard({ permit: false, message: "shell guard could not start" });
      return;
    }
    let stdout = "";
    let settled = false;
    const finish = (result) => {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      resolveGuard(result);
    };
    const timer = setTimeout(() => {
      try {
        child.kill();
      } catch (_) {}
      finish({ permit: false, message: "shell guard timed out" });
    }, TIMEOUT_MS);
    child.on("error", () => finish({ permit: false, message: "shell guard could not run" }));
    child.stdout.on("data", (chunk) => {
      if (stdout.length < MAX_CAPTURE) stdout += chunk.toString("utf8");
    });
    child.stderr.on("data", () => {}); // never surface stderr
    child.on("close", (code) => {
      if (code === 0) finish({ permit: true });
      else if (code === 3) finish({ permit: false, message: sanitize(stdout) || "shell write denied" });
      else finish({ permit: false, message: "shell guard could not verify the command" });
    });
    try {
      child.stdin.end(String(command));
    } catch (_) {
      finish({ permit: false, message: "shell guard could not pass the command" });
    }
  });
}

// --- post-execution audit --------------------------------------------------
// Detective only: it records, never deletes and never blocks. Every failure is
// caught and logged as a bounded event.

const pendingByKey = new Map();
const pendingByBase = new Map();
let sequence = 0;

// String truncation for log fields. Distinct from audit.mjs bounded(), which
// bounds a list and returns {items, truncated, total}.
function clip(value, max = 80) {
  if (value === undefined || value === null) return undefined;
  return String(value).slice(0, max);
}

function safeCode(error) {
  return clip(error?.code || error?.name || "error", 40);
}

function explicitCallId(event) {
  return firstString(event?.callID, event?.callId, event?.toolCallID,
    event?.properties?.callID, event?.properties?.callId);
}

function baseKey(event) {
  const session = firstString(event?.sessionID, event?.properties?.sessionID) || "session";
  return `${session}:${toolName(event) || "tool"}`;
}

function prunePending() {
  const cutoff = Date.now() - 5 * 60 * 1000;
  for (const [key, record] of pendingByKey) {
    if (record.ts < cutoff) pendingByKey.delete(key);
  }
  while (pendingByKey.size > 200) pendingByKey.delete(pendingByKey.keys().next().value);
}

function rememberBefore(event, snapshot) {
  const id = explicitCallId(event);
  const base = baseKey(event);
  const key = id ? `id:${id}` : `${base}#${sequence++}`;
  pendingByKey.set(key, { key, base, ts: Date.now(), snapshot });
  if (!id) {
    const queue = pendingByBase.get(base) || [];
    queue.push(key);
    pendingByBase.set(base, queue);
  }
  prunePending();
}

function takeBefore(event) {
  const id = explicitCallId(event);
  if (id) {
    const key = `id:${id}`;
    const record = pendingByKey.get(key) || null;
    pendingByKey.delete(key);
    return record;
  }
  const base = baseKey(event);
  const queue = pendingByBase.get(base) || [];
  const key = queue.shift();
  if (!key) return null;
  const record = pendingByKey.get(key) || null;
  pendingByKey.delete(key);
  return record;
}

function writePathsFor(agent) {
  try {
    const doc = JSON.parse(readFileSync(CATALOG, "utf8"));
    const entry = (doc.agents || []).find((a) => a.id === agent);
    return entry ? entry.write_paths || [] : null;
  } catch (_) {
    return null;
  }
}

function sensitiveRoots() {
  try {
    const doc = JSON.parse(readFileSync(PATHS_POLICY, "utf8"));
    const roots = new Set();
    for (const entry of doc.sensitive_paths || []) {
      for (const pattern of entry.patterns || []) {
        const prefix = String(pattern).split(/[*?[]/)[0].replace(/\/+$/, "");
        if (prefix) roots.add(prefix);
      }
    }
    return [...roots];
  } catch (_) {
    return [];
  }
}

function hashFile(cwd, rel, maxRead) {
  const abs = resolve(cwd, rel);
  const stats = lstatSync(abs);
  if (!stats.isFile()) {
    return { path: rel, type: stats.isDirectory() ? "dir" : "other", size: stats.size,
             mtimeMs: Math.trunc(stats.mtimeMs) };
  }
  const want = Math.min(stats.size, AUDIT_MAX_FILE_BYTES, Math.max(0, maxRead));
  const fd = openSync(abs, "r");
  try {
    const buffer = Buffer.alloc(want);
    const read = want ? readSync(fd, buffer, 0, want, 0) : 0;
    return { path: rel, hash: createHash("sha256").update(buffer.subarray(0, read)).digest("hex"),
             size: stats.size, truncated: stats.size > read, read };
  } finally {
    closeSync(fd);
  }
}

function statRoot(cwd, rel) {
  try {
    const stats = lstatSync(resolve(cwd, rel));
    return { path: rel, type: stats.isDirectory() ? "dir" : stats.isFile() ? "file" : "other",
             size: stats.size, mtimeMs: Math.trunc(stats.mtimeMs) };
  } catch (_) {
    return { path: rel, missing: true };
  }
}

function takeSnapshot(cwd, agent) {
  const snapshot = { files: new Map(), roots: new Map(), notes: [] };
  let paths = [];
  try {
    const text = execFileSync("git", ["status", "--porcelain", "-z", "--ignored=matching"], {
      cwd, timeout: AUDIT_GIT_TIMEOUT_MS, maxBuffer: AUDIT_MAX_TOTAL_BYTES,
      encoding: "utf8", windowsHide: true,
    });
    paths = parsePorcelainZ(text).map((entry) => entry.path);
  } catch (error) {
    snapshot.notes.push(`git status failed: ${safeCode(error)}`);
    return snapshot;
  }
  const limited = boundedList(paths, AUDIT_MAX_PATHS);
  if (limited.truncated) snapshot.notes.push(`paths truncated to ${AUDIT_MAX_PATHS} of ${limited.total}`);
  let spent = 0;
  for (const rel of limited.items) {
    if (spent >= AUDIT_MAX_TOTAL_BYTES) {
      snapshot.notes.push("snapshot byte budget reached");
      break;
    }
    try {
      const info = hashFile(cwd, rel, AUDIT_MAX_TOTAL_BYTES - spent);
      spent += info.read || 0;
      snapshot.files.set(rel, info);
    } catch (_) {
      snapshot.files.set(rel, { path: rel, missing: true });
    }
  }
  const roots = boundedList([...new Set([...sensitiveRoots(), ...(writePathsFor(agent) || [])])], 100);
  if (roots.truncated) snapshot.notes.push(`roots truncated to 100 of ${roots.total}`);
  for (const root of roots.items) snapshot.roots.set(root, statRoot(cwd, root));
  return snapshot;
}

function diffSnapshots(before, after) {
  const changed = new Set();
  for (const key of new Set([...before.files.keys(), ...after.files.keys()])) {
    const a = before.files.get(key);
    const b = after.files.get(key);
    if (!a || !b || a.hash !== b.hash || a.type !== b.type || a.missing !== b.missing) changed.add(key);
  }
  for (const [key, b] of after.roots) {
    const a = before.roots.get(key);
    if (!a || a.missing !== b.missing || a.mtimeMs !== b.mtimeMs || a.size !== b.size) changed.add(key);
  }
  return { paths: [...changed], notes: [...before.notes, ...after.notes] };
}

function describePath(after, path) {
  const info = after.files.get(path) || after.roots.get(path) || {};
  return { path, hash: info.hash || null, size: info.size ?? null, truncated: Boolean(info.truncated) };
}

export default {
  id: "factory-shell-guard",
  async setup(ctx) {
    const projectDir = ctx?.location?.directory ?? process.cwd();
    const sink = openLogSink({ projectDir });
    const log = (entry) => {
      try {
        sink.write(entry);
      } catch (_) {}
    };
    const tried = cliCandidates(projectDir);
    const cli = resolveCliPath(tried, existsSync);
    const mode = guardMode({ cliFound: Boolean(cli), factoryProject: isFactoryProject(projectDir) });
    if (mode === "inert") {
      // Misconfiguration is inert and loud, never a blanket deny.
      log(unavailableEvent(tried, projectDir));
    } else {
      await ctx.tool.hook("execute.before", async (event) => {
        if (!isShellTool(toolName(event))) return;
        const command = commandOf(event);
        const agent = agentId(event);
        if (typeof command !== "string" || !agent) {
          throw new Error("shell write denied: the shell guard could not identify the command or agent");
        }
        const result = await runGuard(command, agent, cli);
        if (!result.permit) throw new Error(result.message);
      });
    }

    // Post-execution audit: records writes the veto could not see. Fail-open.
    await ctx.tool.hook("execute.before", async (event) => {
      try {
        if (!isShellTool(toolName(event))) return;
        const agent = agentId(event);
        if (!agent) {
          log({ kind: "shell.audit", status: "skipped", reason: "no agent in event" });
          return;
        }
        rememberBefore(event, takeSnapshot(projectDir, agent));
      } catch (error) {
        log({ kind: "shell.audit", status: "failed", phase: "before", error: safeCode(error) });
      }
    });
    await ctx.tool.hook("execute.after", async (event) => {
      try {
        if (!isShellTool(toolName(event))) return;
        const agent = agentId(event);
        const record = takeBefore(event);
        if (!record) {
          log({ kind: "shell.audit", status: "skipped",
                reason: "no matching pre-execution snapshot", agent: clip(agent) });
          return;
        }
        if (!agent) {
          log({ kind: "shell.audit", status: "skipped", reason: "no agent in event", call: record.key });
          return;
        }
        const writePaths = writePathsFor(agent);
        if (writePaths === null) {
          log({ kind: "shell.audit", status: "skipped", reason: "unknown agent",
                agent: clip(agent), call: record.key });
          return;
        }
        const after = takeSnapshot(projectDir, agent);
        const diff = diffSnapshots(record.snapshot, after);
        const classified = classifyChanges(diff.paths, writePaths);
        const limited = diff.notes.some((n) => n.includes("truncated") || n.includes("budget"));
        log({ kind: "shell.audit", status: "summary", agent: clip(agent), call: record.key,
              ok: classified.ok.length, exempt: classified.exempt.length,
              violations: classified.violations.length, bounded: limited });
        for (const path of classified.violations.slice(0, AUDIT_MAX_EVENT_PATHS)) {
          log({ kind: "shell.audit", status: "violation", agent: clip(agent),
                call: record.key, path: describePath(after, path) });
        }
        if (classified.violations.length > AUDIT_MAX_EVENT_PATHS) {
          log({ kind: "shell.audit", status: "violation-truncated", agent: clip(agent),
                call: record.key, omitted: classified.violations.length - AUDIT_MAX_EVENT_PATHS });
        }
        for (const note of diff.notes.slice(0, 5)) {
          log({ kind: "shell.audit", status: "bounded", note: clip(note, 120) });
        }
      } catch (error) {
        log({ kind: "shell.audit", status: "failed", phase: "after", error: safeCode(error) });
      }
    });
  },
};
