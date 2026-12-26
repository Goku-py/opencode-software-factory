import fs from "node:fs";
import path from "node:path";
// verify.py copies this probe to .opencode/plugins and the plugin fixture to .opencode/fixtures.
import guard from "../fixtures/v24-dispatch.js";

function exactMessage(error) {
  return error instanceof Error ? error.message : String(error);
}

async function assertEditDenied(ctx, hooks, sessionID, resource, label) {
  let error;
  try {
    await ctx.permission.assert({ sessionID, agent: "coder", action: "edit", resources: [resource] });
  } catch (caught) {
    error = caught;
  }
  if (!error) throw new Error(`${label} edit permission unexpectedly allowed`);
  const message = exactMessage(error);
  if (message !== "Permission denied: edit" && message !== "Factory edits require an active canonical scoped grant.")
    throw new Error(`${label} edit failed without a permission denial: ${message}`);
  await assertPolicyDenial(hooks, sessionID, "edit", resource,
    "Factory edits require an active canonical scoped grant.", label);
}

async function assertPolicyDenial(hooks, sessionID, action, resource, expectedMessage, label) {
  const hook = hooks.find(item => item.eventName === "evaluate");
  if (!hook) throw new Error("V24 permission evaluate hook was not registered");
  const event = { action, resources: [resource], sessionID, effect: "allow", message: "" };
  await hook.handler(event);
  if (event.effect !== "deny" || event.message !== expectedMessage)
    throw new Error(`${label} V24 policy callback did not deny: ${event.message}`);
}

async function requireWriteRejected(write, input, context, description) {
  let error;
  try {
    await write.execute(input, context);
  } catch (caught) {
    error = caught;
  }
  if (!error) throw new Error(`${description} unexpectedly allowed`);
  const expected = `Unable to write ${input.path}`;
  const message = error instanceof Error ? error.message : String(error);
  if (message !== expected) throw new Error(`${description} failed for an unexpected reason: ${message}`);
}

export default {
  id: "v24-runtime-probe",
  async setup(ctx) {
    const root = ctx.location.directory;
    const result = { checks: [] };
    try {
      const probeHooks = [];
      let denyChildEdit = false;
      const session = new Proxy(ctx.session, {
        get(target, key) {
          if (key === "prompt") return async input => { result.child = input.sessionID; };
          if (key === "create" && denyChildEdit) return async input => target.create({
            ...input, permissions: [...input.permissions, { action: "edit", resource: "*", effect: "deny" }]
          });
          const value = Reflect.get(target, key);
          return typeof value === "function" ? value.bind(target) : value;
        },
      });
      const permission = new Proxy(ctx.permission, {
        get(target, key) {
          if (key === "hook") return (eventName, handler) => {
            probeHooks.push({ eventName, handler });
            return target.hook(eventName, handler);
          };
          const value = Reflect.get(target, key);
          return typeof value === "function" ? value.bind(target) : value;
        },
      });
      const wrapped = new Proxy(ctx, {
        get(target, key) {
          if (key === "session") return session;
          if (key === "permission") return permission;
          return Reflect.get(target, key);
        },
      });
      await guard.setup(wrapped);
      const parent = await ctx.session.create({ agent: "orchestrator", title: "V24 isolated probe",
        permissions: [{ action: "v24_dispatch", resource: "*", effect: "allow" }] });
      const tools = await ctx.tool.list();
      const dispatch = tools.find(tool => tool.id === "v24_dispatch");
      const write = tools.find(tool => tool.id === "write");
      if (!dispatch || !write) throw new Error("Required tools unavailable");
      const toolContext = { sessionID: parent.id, agent: "orchestrator", messageID: "probe",
        id: "probe", progress: async () => {}, signal: new AbortController().signal };
      await ctx.permission.assert({ sessionID: parent.id, agent: "orchestrator", action: "v24_dispatch", resources: ["v24_dispatch"] });
      result.checks.push("orchestrator permission allowed");
      await dispatch.execute({ task: "T1" }, toolContext);
      if (!result.child) throw new Error("No child session");
      const childContext = { ...toolContext, sessionID: result.child, agent: "coder" };
      await write.execute({ path: "assigned/file.py", content: "assigned" }, childContext);
      if (fs.readFileSync(root + "/assigned/file.py", "utf8") !== "assigned") throw new Error("Assigned write missing");
      result.checks.push("assigned write allowed");
      await assertEditDenied(ctx, probeHooks, result.child, "assigned/sibling.py", "Sibling");
      await requireWriteRejected(write, { path: "assigned/sibling.py", content: "forbidden" },
        childContext, "Sibling write");
      if (fs.existsSync(root + "/assigned/sibling.py")) throw new Error("Sibling write left a file");
      result.checks.push("sibling permission.assert denied; V24 edit callback evaluated as deny; built-in write rejected without side effect");
      denyChildEdit = true;
      await dispatch.execute({ task: "T1" }, toolContext);
      const deniedContext = { ...childContext, sessionID: result.child };
      let denied = false;
      try { await ctx.permission.assert({ sessionID: result.child, action: "edit", resources: ["assigned/file.py"] }); }
      catch { denied = true; }
      if (!denied) throw new Error("Explicit child edit denial was ignored");
      await requireWriteRejected(write, { path: "assigned/file.py", content: "forbidden" }, deniedContext, "Denied assigned write");
      if (fs.readFileSync(root + "/assigned/file.py", "utf8") !== "assigned") throw new Error("Denied write changed file");
      denyChildEdit = false;
      result.checks.push("explicit child edit denial preserved assigned file");
      fs.renameSync(root + "/assigned", root + "/assigned-original");
      fs.mkdirSync(root + "/escape-target");
      fs.symlinkSync(root + "/escape-target", root + "/assigned", process.platform === "win32" ? "junction" : "dir");
      await assertEditDenied(ctx, probeHooks, result.child, "assigned/file.py", "Linked");
      await requireWriteRejected(write, { path: "assigned/file.py", content: "forbidden" },
        childContext, "Linked write");
      if (fs.existsSync(root + "/escape-target/file.py")) throw new Error("Linked write left a file");
      result.checks.push("linked permission.assert denied; V24 edit callback evaluated as deny; built-in write rejected without side effect");
      fs.writeFileSync(root + "/.env", "fixture-only");
      const read = tools.find(tool => tool.id === "read");
      if (!read) throw new Error("Read tool unavailable");
      let readPermissionError;
      try {
        await ctx.permission.assert({ sessionID: result.child, agent: "coder", action: "read", resources: [".env"] });
      } catch (error) { readPermissionError = error; }
      if (!readPermissionError) throw new Error("Sensitive read permission unexpectedly allowed");
      const readPermissionMessage = exactMessage(readPermissionError);
      if (readPermissionMessage !== "Permission denied: read" &&
          readPermissionMessage !== "Factory reads require canonical non-sensitive project paths.")
        throw new Error(`Sensitive read failed without a permission denial: ${readPermissionMessage}`);
      await assertPolicyDenial(probeHooks, result.child, "read", ".env",
        "Factory reads require canonical non-sensitive project paths.", "Sensitive read");
      let readError;
      try { await read.execute({ path: ".env" }, childContext); }
      catch (error) { readError = error; }
      const readMessage = readError instanceof Error ? readError.message : String(readError);
      if (!readError || readMessage !== "Unable to read .env")
        throw new Error(`Sensitive read tool failed for an unexpected reason: ${readMessage}`);
      result.checks.push("sensitive-read permission.assert denied; V24 read callback evaluated as deny; read tool rejected");
      for (const action of ["subagent", "shell"]) {
        let error;
        try { await ctx.permission.assert({ sessionID: result.child, action, resources: ["anything"] }); }
        catch (caught) { error = caught; }
        const message = exactMessage(error);
        if (!error || message !== `Permission denied: ${action}`)
          throw new Error(`${action} assertion failed without explicit denial: ${message}`);
        result.checks.push(action + " denied");
      }
      let overrideError;
      try { await dispatch.execute({ task: "T1", owner: "coder" }, toolContext); }
      catch (error) { overrideError = error; }
      const overrideMessage = overrideError instanceof Error ? overrideError.message : String(overrideError);
      if (!overrideError || overrideMessage !== "Only the orchestrator may dispatch")
        throw new Error(`Dispatch override failed without the expected validation: ${overrideMessage}`);
      result.checks.push("override denied");
      result.ok = true;
    } catch (error) {
      result.ok = false;
      result.error = String(error);
    }
    fs.writeFileSync(root + "/probe-result.json", JSON.stringify(result));
  },
};
