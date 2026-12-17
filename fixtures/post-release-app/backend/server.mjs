import { createServer } from 'node:http';
import { mkdir, readFile, rename, writeFile } from 'node:fs/promises';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const portArg = Number.parseInt(process.argv[2] ?? '', 10);
const port = Number.isInteger(portArg) && portArg >= 0 && portArg <= 65535 ? portArg : 4173;

const backendDir = dirname(fileURLToPath(import.meta.url));
const frontendIndex = join(backendDir, '..', 'frontend', 'index.html');

const envStorePath = process.env.PM_STORE_PATH;
const storePath = envStorePath ? resolve(envStorePath) : join(backendDir, '..', 'data', 'store.json');

const STATUSES = ['todo', 'in-progress', 'done'];
const MAX_BODY_BYTES = 64 * 1024;

let state = { nextProjectId: 1, nextTaskId: 1, projects: [], tasks: [] };

function sendJson(res, status, body) {
  if (res.writableEnded) return;
  res.writeHead(status, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify(body));
}

function isPlainObject(value) {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function hasOwn(obj, key) {
  return Object.prototype.hasOwnProperty.call(obj, key);
}

function readBody(req) {
  return new Promise((resolvePromise, reject) => {
    const chunks = [];
    let total = 0;
    let tooLarge = false;
    req.on('data', (chunk) => {
      // After rejecting, keep draining (discarding) the rest of the body
      // without accumulating it, so the connection completes cleanly.
      if (tooLarge) return;
      total += chunk.length;
      if (total > MAX_BODY_BYTES) {
        tooLarge = true;
        chunks.length = 0;
        const err = new Error('payload too large');
        err.code = 'PAYLOAD_TOO_LARGE';
        reject(err);
        return;
      }
      chunks.push(chunk);
    });
    req.on('end', () => {
      if (!tooLarge) resolvePromise(Buffer.concat(chunks).toString('utf8'));
    });
    req.on('error', reject);
  });
}

// Drain (and cap) a body whose content is ignored (GET/DELETE/health).
// Returns true if the caller should proceed; sends 413 itself on overflow.
async function drainIgnoredBody(req, res) {
  try {
    await readBody(req);
    return true;
  } catch (err) {
    if (err && err.code === 'PAYLOAD_TOO_LARGE') {
      sendJson(res, 413, { error: 'payload too large' });
      return false;
    }
    throw err;
  }
}

// Steps (2)-(3) of contract evaluation precedence for POST/PATCH.
// Returns the parsed plain-object body, or null if a response was sent.
async function readAndParseBody(req, res, blankError) {
  let raw;
  try {
    raw = await readBody(req);
  } catch (err) {
    if (err && err.code === 'PAYLOAD_TOO_LARGE') {
      sendJson(res, 413, { error: 'payload too large' });
      return null;
    }
    throw err;
  }
  if (raw.trim() === '') {
    sendJson(res, 400, { error: blankError });
    return null;
  }
  let parsed;
  try {
    parsed = JSON.parse(raw);
  } catch {
    sendJson(res, 400, { error: 'invalid json' });
    return null;
  }
  if (!isPlainObject(parsed)) {
    sendJson(res, 400, { error: 'invalid json' });
    return null;
  }
  return parsed;
}

function parseCanonicalId(raw) {
  if (typeof raw !== 'string' || !/^\d+$/.test(raw)) return null;
  const n = Number(raw);
  if (!Number.isSafeInteger(n) || n < 1 || String(n) !== raw) return null;
  return n;
}

function timestampAfter(previous) {
  const nowIso = new Date().toISOString();
  if (!previous || nowIso > previous) return nowIso;
  const t = Date.parse(previous);
  return new Date(Number.isNaN(t) ? Date.now() : t + 1).toISOString();
}

function projectWithCounts(project) {
  const counts = { total: 0, todo: 0, 'in-progress': 0, done: 0 };
  for (const task of state.tasks) {
    if (task.projectId !== project.id) continue;
    counts.total += 1;
    if (hasOwn(counts, task.status)) counts[task.status] += 1;
  }
  return {
    id: project.id,
    name: project.name,
    description: project.description,
    createdAt: project.createdAt,
    updatedAt: project.updatedAt,
    taskCounts: counts,
  };
}

function taskView(task) {
  return {
    id: task.id,
    projectId: task.projectId,
    title: task.title,
    description: task.description,
    status: task.status,
    createdAt: task.createdAt,
    updatedAt: task.updatedAt,
  };
}

function findProject(rawId) {
  const id = parseCanonicalId(rawId);
  if (id === null) return null;
  return state.projects.find((p) => p.id === id) ?? null;
}

function findTask(project, rawTaskId) {
  const id = parseCanonicalId(rawTaskId);
  if (id === null) return null;
  return state.tasks.find((t) => t.id === id && t.projectId === project.id) ?? null;
}

// ---- Persistence (contract section 6) ----

async function saveState() {
  await mkdir(dirname(storePath), { recursive: true });
  const tmpPath = `${storePath}.tmp`;
  await writeFile(tmpPath, JSON.stringify(state), 'utf8');
  await rename(tmpPath, storePath);
}

// Apply `apply()` to in-memory state, persist, and only then let the caller
// respond. On save failure restore the snapshot and rethrow (-> 500).
async function mutateAndPersist(apply) {
  const snapshot = JSON.parse(JSON.stringify(state));
  let result;
  try {
    result = apply();
    await saveState();
  } catch (err) {
    state = snapshot;
    throw err;
  }
  return result;
}

function invalidStoreError() {
  const err = new Error('invalid store file');
  err.code = 'INVALID_STORE';
  return err;
}

function checkTimestamp(value) {
  return typeof value === 'string' && !Number.isNaN(Date.parse(value));
}

async function loadStore() {
  await mkdir(dirname(storePath), { recursive: true });
  let raw;
  try {
    raw = await readFile(storePath, 'utf8');
  } catch (err) {
    if (err && err.code === 'ENOENT') {
      state = { nextProjectId: 1, nextTaskId: 1, projects: [], tasks: [] };
      return;
    }
    throw err;
  }

  let parsed;
  try {
    parsed = JSON.parse(raw);
  } catch {
    throw invalidStoreError();
  }
  if (!isPlainObject(parsed)) throw invalidStoreError();
  if (!Number.isSafeInteger(parsed.nextProjectId) || parsed.nextProjectId < 1) throw invalidStoreError();
  if (!Number.isSafeInteger(parsed.nextTaskId) || parsed.nextTaskId < 1) throw invalidStoreError();
  if (!Array.isArray(parsed.projects) || !Array.isArray(parsed.tasks)) throw invalidStoreError();

  const projectIds = new Set();
  const projects = [];
  for (const p of parsed.projects) {
    if (!isPlainObject(p)) throw invalidStoreError();
    if (!Number.isSafeInteger(p.id) || p.id < 1 || projectIds.has(p.id)) throw invalidStoreError();
    if (typeof p.name !== 'string' || p.name.trim() === '' || p.name.trim().length > 200) throw invalidStoreError();
    if (typeof p.description !== 'string' || p.description.trim().length > 2000) throw invalidStoreError();
    if (!checkTimestamp(p.createdAt) || !checkTimestamp(p.updatedAt)) throw invalidStoreError();
    if (!(parsed.nextProjectId > p.id)) throw invalidStoreError();
    projectIds.add(p.id);
    projects.push({
      id: p.id,
      name: p.name,
      description: p.description,
      createdAt: p.createdAt,
      updatedAt: p.updatedAt,
    });
  }

  const taskIds = new Set();
  const tasks = [];
  for (const t of parsed.tasks) {
    if (!isPlainObject(t)) throw invalidStoreError();
    if (!Number.isSafeInteger(t.id) || t.id < 1 || taskIds.has(t.id)) throw invalidStoreError();
    if (!Number.isSafeInteger(t.projectId) || t.projectId < 1 || !projectIds.has(t.projectId)) throw invalidStoreError();
    if (typeof t.title !== 'string' || t.title.trim() === '' || t.title.trim().length > 200) throw invalidStoreError();
    if (typeof t.description !== 'string' || t.description.trim().length > 2000) throw invalidStoreError();
    if (!STATUSES.includes(t.status)) throw invalidStoreError();
    if (!checkTimestamp(t.createdAt) || !checkTimestamp(t.updatedAt)) throw invalidStoreError();
    if (!(parsed.nextTaskId > t.id)) throw invalidStoreError();
    taskIds.add(t.id);
    tasks.push({
      id: t.id,
      projectId: t.projectId,
      title: t.title,
      description: t.description,
      status: t.status,
      createdAt: t.createdAt,
      updatedAt: t.updatedAt,
    });
  }

  state = {
    nextProjectId: parsed.nextProjectId,
    nextTaskId: parsed.nextTaskId,
    projects,
    tasks,
  };
}

// Field-validation helpers (contract step 6). Each returns an error message
// string, or null when valid; trimmed values are returned alongside.

// Validates a required trimmed name/title field. `field` is 'name' or 'title'.
function validateRequiredTrimmed(body, field) {
  const value = body[field];
  if (typeof value !== 'string' || value.trim() === '') {
    return { error: `${field} is required` };
  }
  const trimmed = value.trim();
  if (trimmed.length > 200) {
    return { error: `${field} must be at most 200 characters` };
  }
  return { value: trimmed };
}

function validateDescription(body) {
  if (!hasOwn(body, 'description')) return { value: undefined };
  const value = body.description;
  if (typeof value !== 'string') return { error: 'description must be a string' };
  const trimmed = value.trim();
  if (trimmed.length > 2000) return { error: 'description must be at most 2000 characters' };
  return { value: trimmed };
}

function validateStatus(body) {
  if (!hasOwn(body, 'status')) return { value: undefined };
  if (!STATUSES.includes(body.status)) {
    return { error: 'status must be one of: todo, in-progress, done' };
  }
  return { value: body.status };
}

function queryText(searchParams) {
  const raw = searchParams.get('q');
  if (raw === null) return '';
  return raw.trim().toLowerCase();
}

// ---- Request handling ----

async function handleRequest(req, res) {
  let url;
  try {
    url = new URL(req.url ?? '/', 'http://localhost');
  } catch {
    req.resume();
    sendJson(res, 404, { error: 'not found' });
    return;
  }
  let pathname = url.pathname;
  // Normalize a single trailing slash (except root) so `/api/projects/` routes like `/api/projects`.
  if (pathname.length > 1 && pathname.endsWith('/')) pathname = pathname.slice(0, -1);

  const method = req.method ?? '';
  const searchParams = url.searchParams;

  const projectMatch = pathname.match(/^\/api\/projects\/([^\/]+)$/);
  const tasksMatch = pathname.match(/^\/api\/projects\/([^\/]+)\/tasks$/);
  const taskMatch = pathname.match(/^\/api\/projects\/([^\/]+)\/tasks\/([^\/]+)$/);

  try {
    // GET / — static frontend (fullstack-todo pattern).
    if (method === 'GET' && pathname === '/') {
      req.resume();
      try {
        const html = await readFile(frontendIndex, 'utf8');
        if (!res.writableEnded) {
          res.writeHead(200, { 'Content-Type': 'text/html' });
          res.end(html);
        }
      } catch (err) {
        if (err && err.code === 'ENOENT') {
          sendJson(res, 404, { error: 'not found' });
        } else {
          sendJson(res, 500, { error: 'internal error' });
        }
      }
      return;
    }

    // E1 GET /api/health
    if (method === 'GET' && pathname === '/api/health') {
      if (!(await drainIgnoredBody(req, res))) return;
      sendJson(res, 200, { status: 'ok' });
      return;
    }

    // E2 POST /api/projects
    if (method === 'POST' && pathname === '/api/projects') {
      const body = await readAndParseBody(req, res, 'name is required');
      if (body === null) return;
      const nameCheck = validateRequiredTrimmed(body, 'name');
      if (nameCheck.error) { sendJson(res, 400, { error: nameCheck.error }); return; }
      const descCheck = validateDescription(body);
      if (descCheck.error) { sendJson(res, 400, { error: descCheck.error }); return; }
      let created;
      try {
        created = await mutateAndPersist(() => {
          const now = new Date().toISOString();
          const project = {
            id: state.nextProjectId,
            name: nameCheck.value,
            description: descCheck.value ?? '',
            createdAt: now,
            updatedAt: now,
          };
          state.nextProjectId += 1;
          state.projects.push(project);
          return { ...project };
        });
      } catch {
        sendJson(res, 500, { error: 'internal error' });
        return;
      }
      sendJson(res, 201, projectWithCounts(created));
      return;
    }

    // E3 GET /api/projects?q=
    if (method === 'GET' && pathname === '/api/projects') {
      if (!(await drainIgnoredBody(req, res))) return;
      const q = queryText(searchParams);
      const sorted = [...state.projects].sort((a, b) => a.id - b.id);
      const filtered = q === ''
        ? sorted
        : sorted.filter((p) => p.name.toLowerCase().includes(q) || p.description.toLowerCase().includes(q));
      sendJson(res, 200, filtered.map(projectWithCounts));
      return;
    }

    // E4 GET /api/projects/:id
    if (method === 'GET' && projectMatch) {
      if (!(await drainIgnoredBody(req, res))) return;
      const project = findProject(projectMatch[1]);
      if (!project) { sendJson(res, 404, { error: 'project not found' }); return; }
      sendJson(res, 200, projectWithCounts(project));
      return;
    }

    // E5 PATCH /api/projects/:id
    if (method === 'PATCH' && projectMatch) {
      const body = await readAndParseBody(req, res, 'no updatable fields provided');
      if (body === null) return;
      const project = findProject(projectMatch[1]);
      if (!project) { sendJson(res, 404, { error: 'project not found' }); return; }

      const hasName = hasOwn(body, 'name');
      const hasDescription = hasOwn(body, 'description');
      if (!hasName && !hasDescription) {
        sendJson(res, 400, { error: 'no updatable fields provided' });
        return;
      }
      let nameValue;
      if (hasName) {
        const c = validateRequiredTrimmed(body, 'name');
        if (c.error) { sendJson(res, 400, { error: c.error }); return; }
        nameValue = c.value;
      }
      let descriptionValue;
      if (hasDescription) {
        const c = validateDescription(body);
        if (c.error) { sendJson(res, 400, { error: c.error }); return; }
        descriptionValue = c.value;
      }
      let updated;
      try {
        updated = await mutateAndPersist(() => {
          const target = state.projects.find((p) => p.id === project.id);
          if (hasName) target.name = nameValue;
          if (hasDescription) target.description = descriptionValue;
          target.updatedAt = timestampAfter(target.updatedAt);
          return { ...target };
        });
      } catch {
        sendJson(res, 500, { error: 'internal error' });
        return;
      }
      sendJson(res, 200, projectWithCounts(updated));
      return;
    }

    // E6 POST /api/projects/:id/tasks
    if (method === 'POST' && tasksMatch) {
      const body = await readAndParseBody(req, res, 'title is required');
      if (body === null) return;
      const project = findProject(tasksMatch[1]);
      if (!project) { sendJson(res, 404, { error: 'project not found' }); return; }

      const titleCheck = validateRequiredTrimmed(body, 'title');
      if (titleCheck.error) { sendJson(res, 400, { error: titleCheck.error }); return; }
      const descCheck = validateDescription(body);
      if (descCheck.error) { sendJson(res, 400, { error: descCheck.error }); return; }
      const statusCheck = validateStatus(body);
      if (statusCheck.error) { sendJson(res, 400, { error: statusCheck.error }); return; }

      let created;
      try {
        created = await mutateAndPersist(() => {
          const now = new Date().toISOString();
          const task = {
            id: state.nextTaskId,
            projectId: project.id,
            title: titleCheck.value,
            description: descCheck.value ?? '',
            status: statusCheck.value ?? 'todo',
            createdAt: now,
            updatedAt: now,
          };
          state.nextTaskId += 1;
          state.tasks.push(task);
          return { ...task };
        });
      } catch {
        sendJson(res, 500, { error: 'internal error' });
        return;
      }
      sendJson(res, 201, taskView(created));
      return;
    }

    // E7 GET /api/projects/:id/tasks?q=&status=
    if (method === 'GET' && tasksMatch) {
      if (!(await drainIgnoredBody(req, res))) return;
      const project = findProject(tasksMatch[1]);
      if (!project) { sendJson(res, 404, { error: 'project not found' }); return; }

      const statusRaw = searchParams.get('status');
      if (statusRaw !== null && statusRaw !== '' && !STATUSES.includes(statusRaw)) {
        sendJson(res, 400, { error: 'status must be one of: todo, in-progress, done' });
        return;
      }
      const q = queryText(searchParams);
      const sorted = state.tasks
        .filter((t) => t.projectId === project.id)
        .sort((a, b) => a.id - b.id);
      let filtered = sorted;
      if (statusRaw !== null && statusRaw !== '') {
        filtered = filtered.filter((t) => t.status === statusRaw);
      }
      if (q !== '') {
        filtered = filtered.filter(
          (t) => t.title.toLowerCase().includes(q) || t.description.toLowerCase().includes(q),
        );
      }
      sendJson(res, 200, filtered.map(taskView));
      return;
    }

    // E8 PATCH /api/projects/:id/tasks/:taskId
    if (method === 'PATCH' && taskMatch) {
      const body = await readAndParseBody(req, res, 'no updatable fields provided');
      if (body === null) return;
      const project = findProject(taskMatch[1]);
      if (!project) { sendJson(res, 404, { error: 'project not found' }); return; }
      const task = findTask(project, taskMatch[2]);
      if (!task) { sendJson(res, 404, { error: 'task not found' }); return; }

      const hasTitle = hasOwn(body, 'title');
      const hasDescription = hasOwn(body, 'description');
      const hasStatus = hasOwn(body, 'status');
      if (!hasTitle && !hasDescription && !hasStatus) {
        sendJson(res, 400, { error: 'no updatable fields provided' });
        return;
      }
      let titleValue;
      if (hasTitle) {
        const c = validateRequiredTrimmed(body, 'title');
        if (c.error) { sendJson(res, 400, { error: c.error }); return; }
        titleValue = c.value;
      }
      let descriptionValue;
      if (hasDescription) {
        const c = validateDescription(body);
        if (c.error) { sendJson(res, 400, { error: c.error }); return; }
        descriptionValue = c.value;
      }
      let statusValue;
      if (hasStatus) {
        const c = validateStatus(body);
        if (c.error) { sendJson(res, 400, { error: c.error }); return; }
        statusValue = c.value;
      }
      let updated;
      try {
        updated = await mutateAndPersist(() => {
          const target = state.tasks.find((t) => t.id === task.id);
          if (hasTitle) target.title = titleValue;
          if (hasDescription) target.description = descriptionValue;
          if (hasStatus) target.status = statusValue;
          target.updatedAt = timestampAfter(target.updatedAt);
          return { ...target };
        });
      } catch {
        sendJson(res, 500, { error: 'internal error' });
        return;
      }
      sendJson(res, 200, taskView(updated));
      return;
    }

    // E9 DELETE /api/projects/:id/tasks/:taskId
    if (method === 'DELETE' && taskMatch) {
      if (!(await drainIgnoredBody(req, res))) return;
      const project = findProject(taskMatch[1]);
      if (!project) { sendJson(res, 404, { error: 'project not found' }); return; }
      const task = findTask(project, taskMatch[2]);
      if (!task) { sendJson(res, 404, { error: 'task not found' }); return; }

      let deleted;
      try {
        deleted = await mutateAndPersist(() => {
          const idx = state.tasks.findIndex((t) => t.id === task.id);
          const [removed] = state.tasks.splice(idx, 1);
          return { ...removed };
        });
      } catch {
        sendJson(res, 500, { error: 'internal error' });
        return;
      }
      sendJson(res, 200, taskView(deleted));
      return;
    }

    // Unmatched route or method+path combination: drain body, then 404.
    req.resume();
    sendJson(res, 404, { error: 'not found' });
  } catch {
    if (!res.headersSent && !res.writableEnded) {
      sendJson(res, 500, { error: 'internal error' });
    } else if (!res.writableEnded) {
      res.end();
    }
  }
}

// Load-on-start (fail fast on corrupt store, never overwrite it).
try {
  await loadStore();
} catch {
  console.error('error: unable to load store');
  process.exit(1);
}

const server = createServer((req, res) => {
  handleRequest(req, res).catch(() => {
    if (!res.headersSent && !res.writableEnded) sendJson(res, 500, { error: 'internal error' });
    else if (!res.writableEnded) res.end();
  });
});

server.on('clientError', (err, socket) => {
  // Respond without a stack trace and without crashing on malformed HTTP.
  if (socket && socket.writable) {
    socket.end('HTTP/1.1 400 Bad Request\r\nContent-Type: application/json\r\nConnection: close\r\n\r\n{"error":"invalid json"}');
  }
});

server.on('error', (err) => {
  console.error(`server error: ${err && err.code ? err.code : 'unknown'}`);
  process.exit(1);
});

server.listen(port, '127.0.0.1', () => {
  const actual = server.address();
  const actualPort = actual && typeof actual === 'object' ? actual.port : port;
  console.log(`listening on http://localhost:${actualPort}`);
});
