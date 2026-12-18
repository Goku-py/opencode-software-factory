// Factory Runtime plugin (V19) — delegation/evidence event logging.
// Logs ONLY: timestamp, event kind, tool name, session id, status. Never tool inputs,
// results, prompt text, or secrets. All failures are swallowed: a logging plugin
// must never break tool execution. Local plugins under .opencode/plugins/ load automatically.
//
// Destination containment (security remediation): the log is written under the user's
// OpenCode state directory, never under the project working directory, so project
// content cannot redirect it. The file is opened once with O_APPEND and every later
// write goes through that descriptor: replacing the path afterwards cannot redirect
// writes. At open time each path component below the state root is refused if it is a
// symlink, junction/reparse point or resolves elsewhere; the opened descriptor must be
// the regular, non-hardlinked file at the expected path. Any failure disables logging,
// with no fallback into the project tree.
import { closeSync, fstatSync, lstatSync, mkdirSync, openSync, realpathSync, writeSync } from "node:fs";
import { createHash } from "node:crypto";
import { homedir } from "node:os";
import { join, resolve, sep } from "node:path";

const MAX_EVENTS = 10000;
const LOG_FILE = "runtime-events.jsonl";

function statOrNull(path) {
  try {
    return lstatSync(path);
  } catch (error) {
    if (error.code === "ENOENT") return null;
    throw error;
  }
}

function assertRealDir(path) {
  const stats = statOrNull(path);
  if (!stats || stats.isSymbolicLink() || !stats.isDirectory()) {
    throw new Error("unsafe log directory");
  }
  if (resolve(realpathSync(path)) !== resolve(path)) {
    throw new Error("redirected log directory");
  }
}

// Operator-level base: XDG state home when set, else the conventional per-user
// state directory. Project content cannot set these; they are launch environment.
export function trustedStateBase(env = process.env) {
  const xdg = env.XDG_STATE_HOME;
  if (typeof xdg === "string" && xdg.trim() && xdg.length < 4096 && !xdg.includes("\0")) {
    return resolve(xdg);
  }
  return resolve(join(homedir(), ".local", "state"));
}

// Project path only contributes this fixed-width hex name; no project text can
// traverse or escape the log tree.
export function projectKey(projectDir) {
  return createHash("sha256").update(resolve(projectDir)).digest("hex").slice(0, 16);
}

function disabled() {
  return { enabled: false, file: null, write() {}, close() {} };
}

export function openLogSink({ baseDir, projectDir } = {}) {
  try {
    const project = realpathSync(resolve(projectDir ?? process.cwd()));
    const nominated = resolve(baseDir ?? trustedStateBase());
    const nominatedStats = lstatSync(nominated);
    if (nominatedStats.isSymbolicLink() || !nominatedStats.isDirectory()) return disabled();
    const base = realpathSync(nominated);
    const projectPrefix = project.endsWith(sep) ? project : project + sep;
    if (base === project || base.startsWith(projectPrefix)) return disabled();
    let dir = base;
    for (const part of ["opencode", "factory-runtime", projectKey(project)]) {
      dir = join(dir, part);
      if (!statOrNull(dir)) mkdirSync(dir, { mode: 0o700 });
      assertRealDir(dir);
    }
    const file = join(dir, LOG_FILE);
    const existing = statOrNull(file);
    if (existing && (existing.isSymbolicLink() || !existing.isFile() || existing.nlink > 1)) {
      return disabled();
    }
    const fd = openSync(file, "a", 0o600);
    try {
      const opened = fstatSync(fd);
      const atPath = lstatSync(file);
      const sameFile = opened.isFile() && opened.nlink <= 1 && atPath.isFile() &&
        !atPath.isSymbolicLink() &&
        (!opened.ino || !atPath.ino || opened.ino === atPath.ino) &&
        (!opened.dev || !atPath.dev || opened.dev === atPath.dev) &&
        // Post-open recheck: a component swapped to a link during open
        // changes this directory's realpath, which the identity check above
        // (resolved through the same directory) could not see.
        realpathSync(dir) === dir;
      if (!sameFile) {
        closeSync(fd);
        return disabled();
      }
      let written = 0;
      return {
        enabled: true,
        file,
        write(entry) {
          try {
            if (written >= MAX_EVENTS) return;
            writeSync(fd, JSON.stringify({ ts: new Date().toISOString(), ...entry }) + "\n");
            written += 1;
          } catch (_) {
            // never throw from a hook
          }
        },
        close() {
          try {
            closeSync(fd);
          } catch (_) {}
        },
      };
    } catch (_) {
      try {
        closeSync(fd);
      } catch (_) {}
      return disabled();
    }
  } catch (_) {
    return disabled();
  }
}

export default {
  id: "factory-runtime",
  async setup(ctx) {
    const sink = openLogSink({ projectDir: ctx?.location?.directory ?? process.cwd() });
    const log = (entry) => sink.write(entry);
    let toolLogged = 0;
    try {
      await ctx.tool.hook("execute.after", (event) => {
        try {
          if (++toolLogged > MAX_EVENTS) return; // cap tool-event volume (L5)
          log({
            kind: "tool",
            tool: String(event.tool ?? "unknown").slice(0, 80),
            status: String(event.status ?? "unknown").slice(0, 40),
            sessionID: (event.sessionID ?? event.properties?.sessionID) ? String(event.sessionID ?? event.properties.sessionID).slice(0, 80) : undefined,
          });
        } catch (_) {}
      });
    } catch (_) {}
    try {
      await ctx.session.hook("fork", (event) => {
        try {
          const raw = event?.sessionID ?? event?.properties?.sessionID;
          log({ kind: "session.fork", sessionID: raw ? String(raw).slice(0, 80) : undefined });
        } catch (_) {}
      });
    } catch (_) {}
    const controller = new AbortController();
    let logged = 0;
    const sessionIDOf = (e) => {
      const raw = e?.sessionID ?? e?.properties?.sessionID ?? e?.session?.id;
      return raw ? String(raw).slice(0, 80) : undefined;
    };
    try {
      void (async () => {
        try {
          const types = ["session.created", "session.updated", "session.deleted", "session.tool.called", "session.forked"];
          for await (const event of ctx.event.subscribe({ types, signal: controller.signal })) {
            try {
              if (++logged > MAX_EVENTS) return; // hard cap against unbounded growth (M6)
              const t = String(event?.type ?? "");
              if (t.startsWith("session")) log({ kind: "event", type: t.slice(0, 80), sessionID: sessionIDOf(event) });
            } catch (_) {}
          }
        } catch (_) {}
      })();
    } catch (_) {}
    return () => {
      try {
        controller.abort();
      } catch (_) {}
      sink.close();
    };
  },
};
