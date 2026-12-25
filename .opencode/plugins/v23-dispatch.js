import fs from "node:fs";
import { root, loadTask, childPermissions, checkEdit, checkRead } from "../../scripts/v23_dispatch.mjs";

export default {
  id: "v23-scoped-dispatch",
  async setup(ctx) {
    if (fs.realpathSync(ctx.location.directory) !== root) return;
    const grants = new Map();
    await ctx.permission.hook("evaluate", async event => {
      if (event.action === "read" && !checkRead(event.resources)) {
        const session = await ctx.session.get({ sessionID: event.sessionID });
        if (session?.directory && fs.realpathSync(session.directory) !== root) return;
        event.effect = "deny";
        event.message = "V23 reads require canonical non-sensitive project paths.";
        return;
      }
      if (event.action !== "edit") return;
      const grant = grants.get(event.sessionID);
      let valid = false;
      try {
        if (grant) {
          const { files, task } = loadTask(grant.task);
          valid = !task.read_only && task.owner === grant.owner && files.length === grant.files.length &&
            files.every((file, index) => file.relative === grant.files[index].relative) &&
            checkEdit(event.resources, files);
        }
      } catch { /* Invalid or inactive ledger entries cannot authorize edits. */ }
      if (!valid) {
        const session = await ctx.session.get({ sessionID: event.sessionID });
        if (session?.directory && fs.realpathSync(session.directory) !== root) return;
        event.effect = "deny";
        event.message = "V23 edits require an active, canonical scoped grant.";
      }
    });
    await ctx.tool.transform(editor => editor.add({
      name: "v23_dispatch",
      description: "Dispatch a validated active ledger task. Supply only its task ID.",
      input: {
        type: "object",
        properties: { task: { type: "string" } },
        required: ["task"],
        additionalProperties: false,
      },
      execute: async (input, context) => {
        if (context.agent !== "orchestrator" || !context.sessionID ||
            !input || Object.keys(input).length !== 1 || !Object.hasOwn(input, "task"))
          throw new Error("Only the orchestrator may dispatch a task ID");
        await ctx.permission.assert({
          sessionID: context.sessionID, agent: context.agent,
          action: "v23_dispatch", resources: ["v23_dispatch"],
        });
        const { task, files, owner } = loadTask(input.task);
        const permissions = childPermissions(task.read_only ? [] : files, owner);
        const child = await ctx.session.create({
          parentID: context.sessionID, agent: task.owner, permissions,
        });
        if (!task.read_only) grants.set(child.id, { task: input.task, owner: task.owner, files });
        try {
          await ctx.session.prompt({
            sessionID: child.id,
            text: "Execute only this assigned task. Report evidence to the orchestrator. Do not delegate.\n" +
              JSON.stringify({ outcome: task.outcome, files: task.files, checks: task.checks,
                risks: task.risks ?? [], verification: task.verification ?? [] }),
          });
        } catch (error) {
          grants.delete(child.id);
          throw error;
        }
        return { content: "Scoped child session: " + child.id };
      },
    }));
  },
};
