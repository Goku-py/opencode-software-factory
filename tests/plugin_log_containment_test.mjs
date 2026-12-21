// Disposable-filesystem tests for Factory Runtime log containment.
// Director-run: node tests/plugin_log_containment_test.mjs
// Every fixture lives under the approved Temp base and is removed in finally.
// No live profile path is read or written.
import assert from "node:assert/strict";
import {
  existsSync, linkSync, mkdirSync, readFileSync, readdirSync,
  renameSync, rmSync, symlinkSync, unlinkSync, writeFileSync,
} from "node:fs";
import { join, resolve } from "node:path";
import { homedir, tmpdir } from "node:os";
import { openLogSink, projectKey, trustedStateBase } from "../.opencode/plugins/factory-runtime/index.js";
import factoryRuntime from "../.opencode/plugins/factory-runtime/index.js";

const root = join(tmpdir(), `factory-runtime-test-${process.pid}-${Date.now()}`);
const base = join(root, "state");
const project = join(root, "project");
const outside = join(root, "outside");
const notes = [];
let passed = 0;

function check(name, fn) {
  try {
    fn();
    passed += 1;
    console.log(`PASS ${name}`);
  } catch (error) {
    console.log(`FAIL ${name}`);
    throw error;
  }
}

function sentinel(name, value) {
  const path = join(outside, name);
  writeFileSync(path, value);
  return path;
}

function unchanged(path, value) {
  assert.equal(readFileSync(path, "utf8"), value);
}

function lines(path) {
  return existsSync(path) ? readFileSync(path, "utf8").split("\n").filter(Boolean) : [];
}

function expectedFile() {
  return join(base, "opencode", "factory-runtime", projectKey(project), "runtime-events.jsonl");
}

try {
  mkdirSync(base, { recursive: true });
  mkdirSync(project, { recursive: true });
  mkdirSync(outside, { recursive: true });

  check("normal creation and append through one sink", () => {
    const sink = openLogSink({ baseDir: base, projectDir: project });
    assert.equal(sink.enabled, true);
    sink.write({ kind: "tool", tool: "read", status: "ok", sessionID: "ses_test" });
    sink.write({ kind: "event", type: "session.created", sessionID: "ses_test" });
    sink.close();
    const entries = lines(sink.file).map((line) => JSON.parse(line));
    assert.equal(entries.length, 2);
    assert.deepEqual(Object.keys(entries[0]).sort(), ["kind", "sessionID", "status", "tool", "ts"]);
    assert.match(entries[0].ts, /^\d{4}-\d{2}-\d{2}T/);
  });

  check("append across a second sink keeps prior entries", () => {
    const sink = openLogSink({ baseDir: base, projectDir: project });
    assert.equal(sink.enabled, true);
    sink.write({ kind: "event", type: "session.updated" });
    sink.close();
    assert.equal(lines(sink.file).length, 3);
  });

  check("project-controlled evidence symlink or junction is never used", () => {
    const target = sentinel("project-evidence-sentinel.txt", "keep");
    const evidence = join(project, "evidence");
    try {
      symlinkSync(outside, evidence, "junction");
    } catch (error) {
      notes.push(`symlink/junction creation unavailable: ${error.code}`);
      return;
    }
    const sink = openLogSink({ baseDir: base, projectDir: project });
    assert.equal(sink.enabled, true);
    sink.write({ kind: "tool", tool: "shell" });
    sink.close();
    unchanged(target, "keep");
    assert.equal(existsSync(join(outside, "runtime-events.jsonl")), false);
  });

  check("junction in the trusted log tree disables logging", () => {
    const rotated = join(root, "state-junction");
    const redirected = join(root, "redirected");
    mkdirSync(redirected, { recursive: true });
    symlinkSync(redirected, rotated, "junction");
    const target = sentinel("junction-sentinel.txt", "keep-junction");
    const sink = openLogSink({ baseDir: rotated, projectDir: project });
    assert.equal(sink.enabled, false);
    sink.write({ kind: "tool", tool: "shell" });
    unchanged(target, "keep-junction");
    assert.equal(existsSync(join(redirected, "opencode")), false);
  });

  check("hardlinked log file disables logging and sentinel is unchanged", () => {
    const target = sentinel("hardlink-sentinel.txt", "keep-hardlink");
    const file = expectedFile();
    mkdirSync(join(file, ".."), { recursive: true });
    if (existsSync(file)) unlinkSync(file);
    linkSync(target, file);
    const sink = openLogSink({ baseDir: base, projectDir: project });
    assert.equal(sink.enabled, false);
    sink.write({ kind: "tool", tool: "shell" });
    sink.close();
    unchanged(target, "keep-hardlink");
    unlinkSync(file);
  });

  check("project-controlled traversal cannot choose the log path", () => {
    const nested = join(project, "..", "project", "child");
    assert.match(projectKey(nested), /^[a-f0-9]{16}$/);
    mkdirSync(join(root, "sibling"), { recursive: true });
    const sink = openLogSink({ baseDir: base, projectDir: join(project, "..", "sibling") });
    assert.equal(sink.enabled, true);
    assert.ok(sink.file.startsWith(base));
    assert.match(sink.file.split(/[\\/]/).at(-2), /^[a-f0-9]{16}$/);
    sink.close();
  });

  check("state base inside the project is refused", () => {
    const inside = join(project, "state");
    mkdirSync(inside, { recursive: true });
    const sink = openLogSink({ baseDir: inside, projectDir: project });
    assert.equal(sink.enabled, false);
    assert.equal(existsSync(join(inside, "opencode")), false);
  });

  check("path swap after open cannot redirect writes (descriptor is pinned)", () => {
    const sink = openLogSink({ baseDir: base, projectDir: project });
    assert.equal(sink.enabled, true);
    const moved = sink.file + ".moved";
    renameSync(sink.file, moved);
    const decoy = sentinel("swap-decoy.txt", "keep-swap");
    writeFileSync(sink.file, "");
    sink.write({ kind: "tool", tool: "after-swap" });
    sink.close();
    unchanged(decoy, "keep-swap");
    assert.equal(lines(sink.file).length, 0);
    assert.ok(lines(moved).some((line) => line.includes("after-swap")));
  });

  check("initialization failure disables logging without throwing", () => {
    const fileAsBase = join(root, "not-a-dir");
    writeFileSync(fileAsBase, "x");
    const sink = openLogSink({ baseDir: fileAsBase, projectDir: project });
    assert.equal(sink.enabled, false);
    assert.doesNotThrow(() => { sink.write({ kind: "tool" }); sink.close(); });
  });

  check("default state base is absolute and outside this project", () => {
    const resolved = trustedStateBase({ XDG_STATE_HOME: "" });
    assert.ok(resolved.length > 0);
    assert.notEqual(resolved, project);
  });

  check("XDG_STATE_HOME override is honored as operator input", () => {
    const override = join(root, "override-state");
    mkdirSync(override, { recursive: true });
    assert.equal(trustedStateBase({ XDG_STATE_HOME: override }), override);
  });

  check("junction at a component below the state root disables logging", () => {
    const isolated = join(root, "component-base");
    mkdirSync(isolated, { recursive: true });
    const redirected = join(root, "component-redirect");
    mkdirSync(redirected, { recursive: true });
    symlinkSync(redirected, join(isolated, "opencode"), "junction");
    const sink = openLogSink({ baseDir: isolated, projectDir: project });
    assert.equal(sink.enabled, false);
    sink.write({ kind: "tool" });
    assert.equal(existsSync(join(redirected, "factory-runtime")), false);
  });

  check("non-file or symlinked log file disables logging and target is unchanged", () => {
    const file = expectedFile();
    mkdirSync(join(file, ".."), { recursive: true });
    if (existsSync(file)) unlinkSync(file);
    try {
      const target = sentinel("file-symlink-sentinel.txt", "keep-file-link");
      symlinkSync(target, file);
      const sink = openLogSink({ baseDir: base, projectDir: project });
      assert.equal(sink.enabled, false);
      sink.write({ kind: "tool" });
      unchanged(target, "keep-file-link");
      unlinkSync(file);
    } catch (error) {
      if (error.code !== "EPERM") throw error;
      // Windows file-symlink creation needs a privilege this host lacks
      // (directory junctions above are the supported probe).
      notes.push("file symlink creation unavailable: EPERM");
      mkdirSync(file);
      const sink = openLogSink({ baseDir: base, projectDir: project });
      assert.equal(sink.enabled, false);
      sink.write({ kind: "tool" });
      assert.deepEqual(readdirSync(file), []);
      rmSync(file, { recursive: true });
    }
  });

  check("project alias cannot smuggle the state base inside the project", () => {
    const alias = join(root, "project-alias");
    symlinkSync(project, alias, "junction");
    const inside = join(project, "aliased-state");
    mkdirSync(inside, { recursive: true });
    const sink = openLogSink({ baseDir: join(alias, "aliased-state"), projectDir: alias });
    assert.equal(sink.enabled, false);
  });

  check("hostile XDG values fall back or stay absolute", () => {
    const withNul = trustedStateBase({ XDG_STATE_HOME: `bad${String.fromCharCode(0)}path` });
    assert.ok(!withNul.includes(String.fromCharCode(0)));
    assert.equal(trustedStateBase({ XDG_STATE_HOME: "relative-dir" }), resolve("relative-dir"));
    assert.equal(trustedStateBase({ XDG_STATE_HOME: "x".repeat(5000) }),
      resolve(join(homedir(), ".local", "state")));
  });

  // --- hook layer: supported hooks only, malformed events, bounded fields, size cap ---
  const hookBase = join(root, "hook-state");
  mkdirSync(hookBase, { recursive: true });
  const previousXdg = process.env.XDG_STATE_HOME;
  process.env.XDG_STATE_HOME = hookBase;
  const toolCallbacks = [];
  const forkCallbacks = [];
  const fakeCtx = {
    location: { directory: project },
    tool: { hook: async (name, cb) => { toolCallbacks.push(cb); } },
    session: { hook: async (name, cb) => { forkCallbacks.push(cb); } },
    event: { subscribe: async function* () { return; } },
  };
  const dispose = await factoryRuntime.setup(fakeCtx);
  check("plugin registers the supported hook callbacks", () => {
    assert.equal(toolCallbacks.length, 1);
    assert.equal(forkCallbacks.length, 1);
  });
  check("malformed tool events never throw", () => {
    for (const event of [{}, { tool: 123, status: null }, { properties: {} },
                         { tool: "x".repeat(500), status: "y".repeat(500),
                           sessionID: "z".repeat(500), agentID: "a".repeat(500),
                           secret: "SHOULD-NOT-BE-LOGGED" }]) {
      assert.doesNotThrow(() => toolCallbacks[0](event));
    }
  });
  check("malformed session events never throw", () => {
    assert.doesNotThrow(() => forkCallbacks[0]({}));
    assert.doesNotThrow(() => forkCallbacks[0]({ sessionID: 42 }));
  });
  for (let i = 0; i < 10050; i += 1) toolCallbacks[0]({ tool: "read", status: "ok" });
  dispose();
  if (previousXdg === undefined) delete process.env.XDG_STATE_HOME;
  else process.env.XDG_STATE_HOME = previousXdg;
  check("log is capped and carries only bounded metadata (no payload text)", () => {
    const hookLines = lines(join(hookBase, "opencode", "factory-runtime",
      projectKey(project), "runtime-events.jsonl"));
    assert.ok(hookLines.length > 0 && hookLines.length <= 10000, `lines=${hookLines.length}`);
    const text = hookLines.join("\n");
    assert.ok(!text.includes("SHOULD-NOT-BE-LOGGED"));
    for (const line of hookLines) {
      const entry = JSON.parse(line);
      assert.ok(Object.keys(entry).every((key) =>
        ["ts", "kind", "tool", "status", "sessionID", "agent", "type"].includes(key)));
      for (const value of Object.values(entry)) {
        if (typeof value === "string" && !/^\d{4}-\d{2}-\d{2}T/.test(value)) {
          assert.ok(value.length <= 80, `unbounded field: ${value.length}`);
        }
      }
    }
  });

  console.log(`SUMMARY PASS ${passed} NOTE ${notes.length}${notes.length ? " " + notes.join("; ") : ""}`);
} finally {
  rmSync(root, { recursive: true, force: true });
  if (existsSync(root)) {
    console.log("FAIL cleanup");
    process.exitCode = 1;
  } else {
    console.log("PASS temp cleanup");
  }
}
