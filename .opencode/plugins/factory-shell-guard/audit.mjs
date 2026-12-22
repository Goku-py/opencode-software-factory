// Post-execution audit helpers for the shell guard (detective control).
//
// Pure functions only: classification, porcelain parsing and bounding. The
// hook wiring and file IO live in index.js so this module can be exercised by
// a deterministic harness without a runtime session.

export const DEFAULT_EXEMPT_SEGMENTS = new Set([
  "node_modules", ".pytest_cache", "__pycache__", ".venv", "venv", "dist", "build",
  ".mypy_cache", ".ruff_cache", "coverage", ".cache",
]);
export const DEFAULT_EXEMPT_SUFFIXES = [".pyc", ".pyo"];

export function splitSegments(value) {
  return String(value).replace(/\\/g, "/").split("/").filter((s) => s && s !== ".");
}

export function isExempt(path, exemptSegments = DEFAULT_EXEMPT_SEGMENTS,
                        exemptSuffixes = DEFAULT_EXEMPT_SUFFIXES) {
  const segments = splitSegments(path).map((s) => s.toLowerCase());
  if (segments.some((s) => exemptSegments.has(s))) return true;
  const name = segments[segments.length - 1] || "";
  return exemptSuffixes.some((suffix) => name.endsWith(suffix));
}

// A path is owned when an owned area appears as a contiguous run of segments
// anywhere in it: the multi-repo form repo-b/frontend/x belongs to frontend.
export function ownedBy(path, writePaths) {
  const segments = splitSegments(path).map((s) => s.toLowerCase());
  for (const area of writePaths || []) {
    const base = splitSegments(String(area).replace(/\*+$/, "")).map((s) => s.toLowerCase());
    if (!base.length) continue;
    for (let i = 0; i + base.length <= segments.length; i += 1) {
      if (base.every((part, j) => segments[i + j] === part)) return true;
    }
  }
  return false;
}

export function classifyChanges(paths, writePaths, exempt = isExempt) {
  const result = { ok: [], exempt: [], violations: [] };
  for (const path of paths) {
    if (exempt(path)) result.exempt.push(path);
    else if (ownedBy(path, writePaths)) result.ok.push(path);
    else result.violations.push(path);
  }
  return result;
}

// Parse `git status --porcelain -z` (NUL separated). A rename/copy record is
// followed by the original path as its own field.
export function parsePorcelainZ(text) {
  const out = [];
  let renamed = false;
  for (const part of String(text).split("\0")) {
    if (!part) continue;
    const match = /^(..) (.+)$/.exec(part);
    if (match) {
      out.push({ status: match[1], path: match[2] });
      renamed = match[1][0] === "R" || match[1][0] === "C";
    } else if (renamed) {
      out.push({ status: "R", path: part });
      renamed = false;
    }
  }
  return out;
}

// Bounded list: never return more than `max`, and say when it was cut.
export function bounded(items, max) {
  const list = Array.from(items);
  return { items: list.slice(0, max), truncated: list.length > max, total: list.length };
}

// --- guard decisions -------------------------------------------------------
// Pure pieces of the shell guard, so the harness can prove them without a
// runtime session: CLI resolution, the enforce/inert split and the veto result.

export function resolveCliPath(candidates, exists) {
  for (const candidate of candidates || []) {
    if (candidate && exists(candidate)) return candidate;
  }
  return null;
}

// Misconfiguration (no CLI, or not a factory project) is INERT. Only a genuine
// runtime failure once enforcing is a DENY.
export function guardMode({ cliFound, factoryProject }) {
  return cliFound && factoryProject ? "enforce" : "inert";
}

export function vetoEffect({ spawnError = false, timedOut = false, exitCode = 0 } = {}) {
  if (spawnError || timedOut) return "deny";
  return exitCode === 0 ? "permit" : "deny"; // 3, 2 and anything unexpected
}

export function unavailableEvent(tried, project, max = 200) {
  return {
    kind: "shell.guard.unavailable",
    status: "inert",
    reason: "no factory shell-check CLI on a known path",
    project: String(project || "").slice(0, max),
    tried: Array.from(tried || []).slice(0, 10).map((path) => String(path).slice(0, max)),
  };
}
