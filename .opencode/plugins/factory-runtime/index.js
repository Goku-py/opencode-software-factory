// Factory Runtime plugin (V19 Phase 6) — delegation/evidence event logging.
// Logs ONLY: timestamp, event kind, tool name, session id, status. Never tool inputs,
// results, prompt text, or secrets. All failures are swallowed: a logging plugin
// must never break tool execution. Local plugins under .opencode/plugins/ load automatically.
import { appendFileSync, mkdirSync } from "node:fs";
import { join } from "node:path";

function log(ctx, entry) {
  try {
    const dir = join(ctx.location.directory, "evidence");
    mkdirSync(dir, { recursive: true });
    appendFileSync(join(dir, "runtime-events.jsonl"), JSON.stringify({ ts: new Date().toISOString(), ...entry }) + "\n");
  } catch (_) {
    // never throw from a hook
  }
}

export default {
  id: "factory-runtime",
  async setup(ctx) {
    let toolLogged = 0;
    try {
      await ctx.tool.hook("execute.after", (event) => {
        try {
          if (++toolLogged > 10000) return; // cap tool-event volume (L5)
          log(ctx, {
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
          log(ctx, { kind: "session.fork", sessionID: raw ? String(raw).slice(0, 80) : undefined });
        } catch (_) {}
      });
    } catch (_) {}
    const controller = new AbortController();
    let logged = 0;
    const MAX_EVENTS = 10000;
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
              if (t.startsWith("session")) log(ctx, { kind: "event", type: t.slice(0, 80), sessionID: sessionIDOf(event) });
            } catch (_) {}
          }
        } catch (_) {}
      })();
    } catch (_) {}
    return () => { try { controller.abort(); } catch (_) {} };
  },
};
