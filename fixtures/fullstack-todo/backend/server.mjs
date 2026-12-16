import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const portArg = Number.parseInt(process.argv[2] ?? '', 10);
const port = Number.isInteger(portArg) && portArg >= 0 && portArg <= 65535 ? portArg : 4173;

const todos = [{ id: 1, title: 'Buy milk', done: false }];
let nextId = 2;

const frontendIndex = join(dirname(fileURLToPath(import.meta.url)), '..', 'frontend', 'index.html');

function sendJson(res, status, body) {
  if (res.writableEnded) return;
  res.writeHead(status, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify(body));
}

const MAX_BODY_BYTES = 64 * 1024;

function readBody(req) {
  return new Promise((resolve, reject) => {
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
      if (!tooLarge) resolve(Buffer.concat(chunks).toString('utf8'));
    });
    req.on('error', reject);
  });
}

async function handlePostTodo(req, res) {
  let raw;
  try {
    raw = await readBody(req);
  } catch (err) {
    if (err && err.code === 'PAYLOAD_TOO_LARGE') {
      sendJson(res, 413, { error: 'payload too large' });
      return;
    }
    throw err;
  }
  if (raw.trim() === '') {
    sendJson(res, 400, { error: 'title is required' });
    return;
  }
  let parsed;
  try {
    parsed = JSON.parse(raw);
  } catch {
    sendJson(res, 400, { error: 'invalid json' });
    return;
  }
  const title = parsed && typeof parsed === 'object' ? parsed.title : undefined;
  if (typeof title !== 'string' || title.trim() === '') {
    sendJson(res, 400, { error: 'title is required' });
    return;
  }
  const todo = { id: nextId++, title: title.trim(), done: false };
  todos.push(todo);
  sendJson(res, 201, todo);
}

async function handleRequest(req, res) {
  let pathname;
  try {
    pathname = new URL(req.url ?? '/', 'http://localhost').pathname;
  } catch {
    sendJson(res, 404, { error: 'not found' });
    return;
  }
  // Normalize a single trailing slash (except root) so `/api/todos/` routes like `/api/todos`.
  if (pathname.length > 1 && pathname.endsWith('/')) pathname = pathname.slice(0, -1);

  const method = req.method ?? '';

  try {
    if (method === 'GET' && pathname === '/') {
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

    if (method === 'GET' && pathname === '/api/health') {
      sendJson(res, 200, { status: 'ok' });
      return;
    }

    if (method === 'GET' && pathname === '/api/todos') {
      sendJson(res, 200, todos);
      return;
    }

    if (method === 'GET' && pathname === '/api/stats') {
      const done = todos.reduce((count, todo) => count + (todo.done ? 1 : 0), 0);
      sendJson(res, 200, { total: todos.length, done, pending: todos.length - done });
      return;
    }

    if (method === 'POST' && pathname === '/api/todos') {
      await handlePostTodo(req, res);
      return;
    }

    const toggleMatch = method === 'POST' ? pathname.match(/^\/api\/todos\/([^\/]+)\/toggle$/) : null;
    if (toggleMatch) {
      // Drain any request body so the connection completes cleanly; toggle takes no body.
      try {
        await readBody(req);
      } catch (err) {
        if (err && err.code === 'PAYLOAD_TOO_LARGE') {
          sendJson(res, 413, { error: 'payload too large' });
          return;
        }
        // Other body-read errors are ignored, as before.
      }
      const rawId = toggleMatch[1];
      const isCanonicalId = /^\d+$/.test(rawId) && String(Number(rawId)) === rawId;
      const todo = isCanonicalId ? todos.find((t) => t.id === Number(rawId)) : undefined;
      if (!todo) {
        sendJson(res, 404, { error: 'todo not found' });
        return;
      }
      todo.done = !todo.done;
      sendJson(res, 200, todo);
      return;
    }

    // Discard any unread body on unmatched routes before responding.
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

server.listen(port, "127.0.0.1", () => {
  const actual = server.address();
  const actualPort = actual && typeof actual === 'object' ? actual.port : port;
  console.log(`listening on http://localhost:${actualPort}`);
});
