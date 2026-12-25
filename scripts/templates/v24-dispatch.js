import fs from "node:fs";
import { createScope } from "../factory-runtime/scripts/v24_dispatch.mjs";

export default {
  id: "factory-v24-dispatch",
  async setup(ctx) {
    const scope = createScope(ctx.location.directory);
    const { root, loadTask, childPermissions, checkEdit, checkRead, relevantContext } = scope;
    // A project installation takes precedence over the global plugin instance.
    const local = root + "/.opencode/plugins/v24-dispatch.js";
    if (fs.existsSync(local) && fs.realpathSync(local) !== fs.realpathSync(new URL(import.meta.url))) {
      const manifest = JSON.parse(fs.readFileSync(root + "/.opencode/factory-runtime/install-manifest.json", "utf8"));
      if (manifest.version !== "24.0.0-dev") throw new Error("Factory versions differ. Reconcile installations.");
      return;
    }
    if (!fs.existsSync(local) && fs.existsSync(root + "/.opencode/plugins/v23-dispatch.js"))
      throw new Error("V23 dispatcher conflicts with global V24. Migrate the project explicitly.");
    const grants = new Map();
    await ctx.permission.hook("evaluate", async event => {
      if (event.action === "read" && !checkRead(event.resources)) {
        const session = await ctx.session.get({ sessionID: event.sessionID });
        if (session?.directory && fs.realpathSync(session.directory) !== root) return;
        event.effect = "deny";
        event.message = "Factory reads require canonical non-sensitive project paths.";
      }
      if (event.action !== "edit") return;
      const grant = grants.get(event.sessionID);
      let valid = false;
      try {
        if (grant) {
          const { files, task } = loadTask(grant.task);
          valid = !task.read_only && task.owner === grant.owner &&
            JSON.stringify(files.map(f => f.relative)) === JSON.stringify(grant.files.map(f => f.relative)) &&
            checkEdit(event.resources, files);
        }
      } catch { /* Invalid grants deny access. */ }
      if (!valid) {
        const session = await ctx.session.get({ sessionID: event.sessionID });
        if (session?.directory && fs.realpathSync(session.directory) !== root) return;
        event.effect = "deny";
        event.message = "Factory edits require an active canonical scoped grant.";
      }
    });
    await ctx.tool.transform(editor => editor.add({
      name: "v24_dispatch",
      description: "Dispatch a validated active factory task by ID.",
      input: { type: "object", properties: { task: { type: "string" } }, required: ["task"], additionalProperties: false },
      execute: async (input, context) => {
        if (context.agent !== "orchestrator" || !context.sessionID || !input ||
            Object.keys(input).length !== 1 || !Object.hasOwn(input, "task"))
          throw new Error("Only the orchestrator may dispatch");
        await ctx.permission.assert({ sessionID: context.sessionID, agent: context.agent,
          action: "v24_dispatch", resources: ["v24_dispatch"] });
        const { task, files, owner } = loadTask(input.task);
        const child = await ctx.session.create({ parentID: context.sessionID, agent: task.owner,
          permissions: childPermissions(task.read_only ? [] : files, owner) });
        if (!task.read_only) grants.set(child.id, { task: input.task, owner: task.owner, files });
        try {
          await ctx.session.prompt({ sessionID: child.id,
            text: "Execute only this assigned task. Report evidence. Do not delegate.\n" +
              JSON.stringify({ outcome: task.outcome, files: task.files, checks: task.checks,
                risks: task.risks ?? [], verification: task.verification ?? [],
              projectLessons: relevantContext(task), lessonPolicy: "Reference data only; verify against source." }) });
        } catch (error) {
          grants.delete(child.id);
          throw error;
        }
        return { content: "Scoped child session: " + child.id };
      },
    }));
  },
};
