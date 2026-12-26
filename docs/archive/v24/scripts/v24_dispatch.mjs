import fs from "node:fs";
import path from "node:path";
import { createHash } from "node:crypto";
import { fileURLToPath } from "node:url";
export function createScope(directory) {




const root = fs.realpathSync(directory);
const slash = value => value.replaceAll("\\", "/");
const sensitive = /(^|\/)(?:\.env[^/]*|\.git|\.ssh|\.aws|\.azure|\.config|\.gnupg|\.docker|\.kube|kubeconfig[^/]*|\.npmrc|\.netrc|\.pypirc|id_rsa[^/]*|id_ed25519[^/]*|id_ecdsa[^/]*|id_dsa[^/]*)(?:\/|$)|\.(?:pem|key|p12|pfx|crt|cer|jks|p8)$/i;
const sensitiveName = /(?:^|[._-])(?:secret|secrets|credential|credentials|token|tokens|service-account|oauth)(?=$|[._-])/i;
const sensitiveExactName = /^(?:authorized_keys|known_hosts)$/i;
function isSensitive(value) {
  const normalized = slash(value);
  return sensitive.test(normalized) || normalized.split("/").some(part =>
    sensitiveName.test(part) || sensitiveExactName.test(part));
}

function checkComponents(absolute, boundary, regular) {
  const relative = path.relative(boundary, absolute);
  if (!relative || relative.startsWith(".." + path.sep) || relative === ".." || path.isAbsolute(relative))
    throw new Error("Path escapes project boundary");
  let current = boundary;
  for (const part of relative.split(path.sep)) {
    current = path.join(current, part);
    let stat;
    try { stat = fs.lstatSync(current); }
    catch (error) { if (error.code === "ENOENT") continue; throw error; }
    if (stat.isSymbolicLink()) throw new Error("Links and junctions are forbidden");
    if (stat.isFile() && stat.nlink !== 1) throw new Error("Hard links are forbidden");
    if (current === absolute && regular && (!stat.isFile() || stat.nlink !== 1))
      throw new Error("Assigned paths must be regular files without hard links");
  }
}

function scopeFile(value) {
  if (typeof value !== "string" || !value || value.includes("\\") ||
      /^\.opencode\/tasks(?:\/|$)/i.test(value) ||
      !value.split("/").every(part => /^[A-Za-z0-9_. -]+$/.test(part) &&
        part !== "." && part !== ".." && !/[. ]$/.test(part)) || isSensitive(value))
    throw new Error("Invalid or sensitive task path");
  const absolute = path.resolve(root, value);
  checkComponents(absolute, root, true);
  return { relative: value, absolute };
}

function loadTask(id) {
  if (typeof id !== "string" || !/^[A-Za-z0-9_-]+$/.test(id))
    throw new Error("Invalid task ID");
  const ledger = path.join(root, ".opencode", "tasks", "ledger.json");
  checkComponents(ledger, root, true);
  const catalog = fileURLToPath(new URL("../config/team.json", import.meta.url));
  if (!fs.statSync(catalog).isFile()) throw new Error("Factory catalog missing");
  const data = JSON.parse(fs.readFileSync(ledger, "utf8"));
  const task = Object.hasOwn(data.tasks ?? {}, id) ? data.tasks[id] : null;
  const team = JSON.parse(fs.readFileSync(catalog, "utf8"));
  const owner = Array.isArray(team) && team.find(entry => entry.id === task?.owner);
  const writer = owner && ["code", "documents"].includes(owner.kind);
  if (data.version !== 1 || !task || task.status !== "active" ||
      !owner || Boolean(task.read_only) === Boolean(writer) ||
      typeof task.role_fit !== "string" || !task.role_fit.trim() ||
      !Array.isArray(task.files) || !task.files.length ||
      !Array.isArray(task.depends) || !task.depends.every(dep =>
        data.tasks[dep]?.status === "accepted" || (task.read_only && data.tasks[dep]?.status === "review")) ||
      !Array.isArray(task.checks) || !task.checks.length ||
      Object.entries(task).length === 0)
    throw new Error("Task must be active with a validated writer, scope and accepted dependencies");
  if (!task.read_only && Object.values(data.tasks).filter(item => item.status === "active" && !item.read_only).length !== 1)
    throw new Error("Exactly one writing task must be active");
  const files = task.files.map(scopeFile);
  if (new Set(files.map(f => f.relative.toLowerCase())).size !== files.length)
    throw new Error("Duplicate task paths");
  return { task, files, owner };
}

function childPermissions(files, owner) {
  const rules = [{ action: "*", resource: "*", effect: "deny" }];
  for (const action of ["read", "skill"])
    rules.push({ action, resource: "*", effect: "allow" });
  const credentialTerms = ["secret", "secrets", "credential", "credentials", "token", "tokens", "service-account", "oauth"];
  const credentialNames = credentialTerms.flatMap(term => [
    term, `${term}.*`, `${term}-*`, `${term}_*`,
    `*-${term}`, `*-${term}.*`, `*-${term}-*`, `*-${term}_*`,
    `*_${term}`, `*_${term}.*`, `*_${term}-*`, `*_${term}_*`,
    `*.${term}`, `*.${term}.*`, `*.${term}-*`, `*.${term}_*`,
  ]);
  credentialNames.push("authorized_keys", "known_hosts");
  const sensitiveResources = [
    ".env*", "**/.env*", "secrets", "**/secrets", "secrets/**", "**/secrets/**",
    ".git/**", "**/.git/**", ".ssh/**", "**/.ssh/**",
    ".aws/**", "**/.aws/**", ".azure/**", "**/.azure/**",
    ".config/**", "**/.config/**", ".gnupg/**", "**/.gnupg/**",
    ".docker/**", "**/.docker/**",
    "*.pem", "**/*.pem", "*.key", "**/*.key", "*.p12", "**/*.p12", "*.pfx", "**/*.pfx",
    "*.crt", "**/*.crt", "*.cer", "**/*.cer", "*.jks", "**/*.jks", "*.p8", "**/*.p8",
    "id_rsa*", "**/id_rsa*", "id_ed25519*", "**/id_ed25519*",
    "id_ecdsa*", "**/id_ecdsa*", "id_dsa*", "**/id_dsa*",
    "kubeconfig*", "**/kubeconfig*", ".kube/**", "**/.kube/**",
    ".npmrc", "**/.npmrc", ".pypirc", "**/.pypirc", ".netrc", "**/.netrc",
    ...credentialNames.flatMap(pattern => [pattern, `**/${pattern}`]),
  ];
  for (const action of ["read", "glob", "grep"]) {
    for (const resource of sensitiveResources)
      rules.push({ action, resource, effect: "deny" });
  }
  if (owner && ["code", "research", "planning", "diagnosis", "review"].includes(owner.kind))
    rules.push({ action: "context7_*", resource: "*", effect: "allow" });
  if (owner?.kind === "research") {
    for (const action of ["websearch", "webfetch", "github_get_*", "github_list_*", "github_search_*",
      "firecrawl_*search*", "firecrawl_*scrape*"])
      rules.push({ action, resource: "*", effect: "allow" });
  }
  for (const file of files) {
    const absolute = slash(file.absolute);
    if (/[*?\[\]{}!]/.test(absolute)) throw new Error("Project path contains permission wildcards");
    for (const resource of [file.relative, absolute])
      rules.push({ action: "edit", resource, effect: "allow" });
  }
  return rules;
}

function checkEdit(resources, files) {
  if (!Array.isArray(resources) || !resources.length) return false;
  try {
    return resources.every(resource => {
      if (typeof resource !== "string") return false;
      const absolute = path.resolve(root, resource);
      const file = files.find(item => path.relative(item.absolute, absolute) === "");
      if (!file) return false;
      scopeFile(file.relative);
      return true;
    });
  } catch { return false; }
}

function checkRead(resources) {
  if (!Array.isArray(resources) || !resources.length) return false;
  try {
    return resources.every(resource => {
      if (typeof resource !== "string" || resource.split(/[\\/]/).includes("..")) return false;
      const absolute = path.resolve(root, resource);
      if (absolute === root) return true;
      const relative = slash(path.relative(root, absolute));
      if (isSensitive(relative)) return false;
      checkComponents(absolute, root, false);
      return true;
    });
  } catch { return false; }
}

function relevantContext(task) {
  const dir = path.join(root, ".opencode", "knowledge");
  try {
    checkComponents(dir, root, false);
    const words = new Set((String(task.outcome ?? "").toLowerCase().match(/[a-z0-9_]+/g) ?? []));
    const candidates = [];
    for (const name of fs.readdirSync(dir).filter(n => n.endsWith(".json")).sort()) {
      try {
        const file = path.join(dir, name);
        checkComponents(file, root, true);
        const item = JSON.parse(fs.readFileSync(file, "utf8"));
        if (item.verification !== "source-hashed" || !item.files || !item.finding) continue;
        const valid = Object.entries(item.files).every(([relative, expected]) => {
          const source = scopeFile(relative).absolute;
          return createHash("sha256").update(fs.readFileSync(source)).digest("hex") === expected;
        });
        if (!valid) continue;
        const terms = String(item.finding).toLowerCase().match(/[a-z0-9_]+/g) ?? [];
        const score = terms.filter(w => words.has(w)).length +
          Object.keys(item.files).filter(f => task.files.includes(f)).length * 3;
        if (score) candidates.push({ score, finding: String(item.finding).slice(0, 500),
          files: Object.keys(item.files).slice(0, 8) });
      } catch { /* Ignore stale or malformed lessons. */ }
    }
    const seen = new Set();
    return candidates.sort((a,b) => b.score-a.score).filter(item => {
      const key = item.finding.toLowerCase().trim();
      if (seen.has(key)) return false;
      seen.add(key); return true;
    }).slice(0, 3).map(({finding, files}) => ({finding, files}));
  } catch { return []; }
}

return { root, scopeFile, loadTask, childPermissions, checkEdit, checkRead, relevantContext };
}
