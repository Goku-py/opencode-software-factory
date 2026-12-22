// Deterministic harness for the shell guard's pure decisions.
// Run: node .opencode/plugins/factory-shell-guard/selftest.mjs
import assert from "node:assert/strict";

import { guardMode, resolveCliPath, unavailableEvent, vetoEffect } from "./audit.mjs";

const results = [];

function check(name, fn) {
  try {
    fn();
    results.push(`PASS ${name}`);
  } catch (error) {
    results.push(`FAIL ${name}: ${error.message}`);
    process.exitCode = 1;
  }
}

check("CLI present -> enforce; exit 3 denies, exit 0 permits", () => {
  const cli = resolveCliPath(["missing", "found"], (candidate) => candidate === "found");
  assert.equal(cli, "found");
  assert.equal(guardMode({ cliFound: Boolean(cli), factoryProject: true }), "enforce");
  assert.equal(vetoEffect({ exitCode: 3 }), "deny");
  assert.equal(vetoEffect({ exitCode: 0 }), "permit");
});

check("CLI absent -> inert and one bounded event", () => {
  const cli = resolveCliPath(["a", "b"], () => false);
  assert.equal(cli, null);
  assert.equal(guardMode({ cliFound: false, factoryProject: true }), "inert");
  const event = unavailableEvent(["a", "b"], "project");
  assert.equal(event.kind, "shell.guard.unavailable");
  assert.equal(event.status, "inert");
  assert.deepEqual(event.tried, ["a", "b"]);
});

check("outside a factory project -> inert even with a CLI", () => {
  assert.equal(guardMode({ cliFound: true, factoryProject: false }), "inert");
});

check("CLI error, timeout or exit 2 -> fail closed", () => {
  assert.equal(vetoEffect({ spawnError: true }), "deny");
  assert.equal(vetoEffect({ timedOut: true }), "deny");
  assert.equal(vetoEffect({ exitCode: 2 }), "deny");
});

console.log(results.join("\n"));
