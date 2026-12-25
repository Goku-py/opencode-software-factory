export default {
  id: "factory-discovery-probe",
  async setup(ctx) {
    const fs = await import("node:fs");
    const tools = await ctx.tool.list();
    fs.writeFileSync(ctx.location.directory + "/factory-discovery.json",
      JSON.stringify({ dispatch: tools.some(t => t.id === "v24_dispatch") }));
  }
};
