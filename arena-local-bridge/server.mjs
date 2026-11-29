#!/usr/bin/env node
// arena-local-bridge — true persistent sessions and API-level control for agent traffic.
//
// Zero dependencies. Node 18+ only. Runs on desktops, servers, Raspberry Pi and
// Android through Termux (target device: Redmi Note 10 Pro / MIUI).
//
// Session identity header: x-codex-session-id (fallbacks: x-session-id, body.sessionId).
// The bridge treats that id as THE session key: it persists conversation history and
// memory notes on disk per id, echoes the id back on every session-touching response,
// and attaches it to upstream requests so Codex-style gateways can keep affinity.
//
// Nothing here talks to the network unless UPSTREAM_BASE_URL is configured.
// No account, no API key, no telemetry, no cost.

import http from 'node:http';
import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const VERSION = 1;
const SERVICE = 'arena-local-bridge';

const PORT = Number(process.env.PORT ?? 8747);
const HOST = process.env.HOST || '0.0.0.0';
const DATA_DIR = process.env.DATA_DIR || path.join(HERE, 'data');
const SESSIONS_DIR = path.join(DATA_DIR, 'sessions');

const UPSTREAM_BASE_URL = (process.env.UPSTREAM_BASE_URL || '').replace(/\/+$/, '');
const UPSTREAM_API_KEY = process.env.UPSTREAM_API_KEY || '';
const UPSTREAM_CHAT_PATH = process.env.UPSTREAM_CHAT_PATH || '/chat/completions';
const UPSTREAM_MODEL = process.env.UPSTREAM_MODEL || '';
const UPSTREAM_TIMEOUT_MS = Number(process.env.UPSTREAM_TIMEOUT_MS || 60_000);

const MAX_JSON_BODY = 4 * 1024 * 1024; // 4 MB cap on any request body
const MAX_SNIPPET = 2000; // stored excerpt size for proxy exchanges
const MAX_MEMORY_NOTE = 4000;
const MAX_MESSAGES_PER_TURN = 200;
const SESSION_ID_RE = /^[\w-]{1,128}$/;
const MEMORY_PREFIX = 'Persistent session memory';
const ROLES = new Set(['system', 'user', 'assistant']);

class HttpError extends Error {
  constructor(status, message, extra = {}) {
    super(message);
    this.status = status;
    this.extra = extra;
  }
}

// ---------------------------------------------------------------------------
// Storage: one JSON file per session under DATA_DIR/sessions, atomic writes.
// ---------------------------------------------------------------------------

const sessionFile = (id) => path.join(SESSIONS_DIR, `${id}.json`);

async function loadSession(id) {
  try {
    const parsed = JSON.parse(await fs.readFile(sessionFile(id), 'utf8'));
    if (!parsed || parsed.id !== id || !Array.isArray(parsed.messages) || !Array.isArray(parsed.memory)) {
      throw new Error('malformed session file');
    }
    return parsed;
  } catch (err) {
    if (err.code === 'ENOENT') return null;
    throw new HttpError(500, `Session file for "${id}" is unreadable or corrupt`);
  }
}

async function saveSession(session) {
  const tmp = `${sessionFile(session.id)}.tmp`;
  await fs.writeFile(tmp, JSON.stringify(session, null, 2));
  await fs.rename(tmp, sessionFile(session.id));
}

function newSession(id) {
  const now = new Date().toISOString();
  return { id, createdAt: now, updatedAt: now, memory: [], messages: [], exchanges: [] };
}

// Serialize read-modify-write per session id so concurrent calls cannot lose updates.
const locks = new Map();
async function withLock(id, fn) {
  const prev = locks.get(id) || Promise.resolve();
  const run = prev.then(fn);
  const guard = run.then(() => {}, () => {});
  locks.set(id, guard);
  try {
    return await run;
  } finally {
    if (locks.get(id) === guard) locks.delete(id);
  }
}

// ---------------------------------------------------------------------------
// HTTP helpers
// ---------------------------------------------------------------------------

const CORS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'GET, POST, DELETE, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type, Authorization, x-codex-session-id, x-session-id',
  'Access-Control-Expose-Headers': 'x-codex-session-id',
};

function send(res, status, body, sessionId = null) {
  const text = JSON.stringify(body);
  const headers = {
    'Content-Type': 'application/json; charset=utf-8',
    'Content-Length': Buffer.byteLength(text),
    'Cache-Control': 'no-store',
    ...CORS,
  };
  if (sessionId) headers['x-codex-session-id'] = sessionId;
  res.writeHead(status, headers);
  res.end(text);
}

function sendHtml(res, status, html) {
  res.writeHead(status, {
    'Content-Type': 'text/html; charset=utf-8',
    'Content-Length': Buffer.byteLength(html),
    'Cache-Control': 'no-store',
    ...CORS,
  });
  res.end(html);
}

function readBody(req, max = MAX_JSON_BODY) {
  return new Promise((resolve, reject) => {
    let raw = '';
    req.on('data', (chunk) => {
      raw += chunk;
      if (raw.length > max) {
        reject(new HttpError(413, `Request body exceeds ${max} bytes`));
        req.destroy();
      }
    });
    req.on('end', () => resolve(raw));
    req.on('error', reject);
  });
}

async function readJson(req) {
  const raw = await readBody(req);
  if (!raw) return {};
  try {
    const parsed = JSON.parse(raw);
    if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) {
      throw new Error('not an object');
    }
    return parsed;
  } catch {
    throw new HttpError(400, 'Request body is not a JSON object');
  }
}

// Session id resolution: x-codex-session-id header wins, then x-session-id,
// then body.sessionId, otherwise a fresh UUID the client should pin from the response.
function resolveSessionId(req, body = {}) {
  const header = req.headers['x-codex-session-id'] ?? req.headers['x-session-id'];
  const candidate = typeof header === 'string' && header.trim()
    ? header.trim()
    : typeof body.sessionId === 'string' && body.sessionId.trim()
      ? body.sessionId.trim()
      : crypto.randomUUID();
  if (!SESSION_ID_RE.test(candidate)) {
    throw new HttpError(400, 'Session id must match [A-Za-z0-9_-]{1,128}');
  }
  return candidate;
}

function requireUpstream() {
  if (!UPSTREAM_BASE_URL) {
    throw new HttpError(400, 'UPSTREAM_BASE_URL is not set. Set it to an OpenAI-compatible base URL to use this endpoint, or use /v1/sessions and /v1/context which are fully local.');
  }
}

function validateMessageArray(messages) {
  if (!Array.isArray(messages) || messages.length === 0 || messages.length > MAX_MESSAGES_PER_TURN) {
    throw new HttpError(400, `messages must be a non-empty array of 1..${MAX_MESSAGES_PER_TURN} entries`);
  }
  return messages.map((m, i) => {
    if (!m || typeof m !== 'object' || !ROLES.has(m.role) || typeof m.content !== 'string' || !m.content) {
      throw new HttpError(400, `messages[${i}] must be {role: system|user|assistant, content: non-empty string}`);
    }
    return { role: m.role, content: m.content };
  });
}

function validateNewMessages(body) {
  if (Array.isArray(body.messages)) return validateMessageArray(body.messages);
  if (typeof body.prompt === 'string' && body.prompt.trim()) {
    return [{ role: 'user', content: body.prompt }];
  }
  throw new HttpError(400, 'Provide either "prompt" (string) or "messages" (array)');
}

// Compose what an upstream would see: memory notes as a fresh system message,
// then stored history (minus older memory snapshots), then this turn's messages.
function composeMessages(session, newMessages) {
  const history = session.messages.filter(
    (m) => !(m.role === 'system' && m.content.startsWith(MEMORY_PREFIX)),
  );
  const out = [];
  if (session.memory.length) {
    out.push({
      role: 'system',
      content: `${MEMORY_PREFIX} (authoritative, append-only notes for this session):\n${session.memory.map((n) => `- ${n}`).join('\n')}`,
    });
  }
  out.push(...history, ...newMessages);
  return out;
}

async function callUpstreamChat(sessionId, messages, model) {
  const headers = {
    'Content-Type': 'application/json',
    // The whole point of the bridge: every upstream call carries the session pin.
    'x-codex-session-id': sessionId,
  };
  if (UPSTREAM_API_KEY) headers.Authorization = `Bearer ${UPSTREAM_API_KEY}`;
  let res;
  try {
    res = await fetch(`${UPSTREAM_BASE_URL}${UPSTREAM_CHAT_PATH}`, {
      method: 'POST',
      headers,
      body: JSON.stringify({ model, messages }),
      signal: AbortSignal.timeout(UPSTREAM_TIMEOUT_MS),
    });
  } catch (err) {
    throw new HttpError(502, `Upstream unreachable: ${err.message}`);
  }
  const text = await res.text();
  if (!res.ok) {
    throw new HttpError(res.status, `Upstream returned ${res.status}`, {
      upstreamStatus: res.status,
      details: text.slice(0, MAX_SNIPPET),
    });
  }
  let parsed;
  try {
    parsed = JSON.parse(text);
  } catch {
    throw new HttpError(502, 'Upstream returned a non-JSON body');
  }
  const reply = parsed?.choices?.[0]?.message?.content;
  if (typeof reply !== 'string') {
    throw new HttpError(502, 'Upstream response has no choices[0].message.content');
  }
  return { reply, model: parsed.model || model, usage: parsed.usage || null };
}

const snippet = (s) => (s.length > MAX_SNIPPET ? `${s.slice(0, MAX_SNIPPET)}… [truncated]` : s);

// ---------------------------------------------------------------------------
// Routes
// ---------------------------------------------------------------------------

async function handleSessionList() {
  let files = [];
  try {
    files = await fs.readdir(SESSIONS_DIR);
  } catch (err) {
    if (err.code !== 'ENOENT') throw err;
  }
  const sessions = await Promise.all(
    files
      .filter((f) => f.endsWith('.json'))
      .map((f) => loadSession(f.slice(0, -5)).catch(() => null)),
  );
  const summaries = sessions
    .filter(Boolean)
    .map((s) => ({
      id: s.id,
      createdAt: s.createdAt,
      updatedAt: s.updatedAt,
      messageCount: s.messages.length,
      memoryNotes: s.memory.length,
      proxyExchanges: s.exchanges.length,
    }))
    .sort((a, b) => b.updatedAt.localeCompare(a.updatedAt));
  return { ok: true, count: summaries.length, sessions: summaries };
}

async function handleSessionCreate(body) {
  const id = body.id !== undefined ? String(body.id) : crypto.randomUUID();
  if (!SESSION_ID_RE.test(id)) {
    throw new HttpError(400, 'Session id must match [A-Za-z0-9_-]{1,128}');
  }
  return withLock(id, async () => {
    const existing = await loadSession(id);
    if (existing) return { ok: true, created: false, session: existing };
    const session = newSession(id);
    await saveSession(session);
    return { ok: true, created: true, session };
  });
}

async function handleChat(sessionId, body) {
  requireUpstream();
  const newMessages = validateNewMessages(body);
  const model = typeof body.model === 'string' && body.model ? body.model : UPSTREAM_MODEL;
  if (!model) {
    throw new HttpError(400, 'No model given: pass "model" in the body or set UPSTREAM_MODEL');
  }
  return withLock(sessionId, async () => {
    const session = (await loadSession(sessionId)) || newSession(sessionId);
    const upstreamMessages = composeMessages(session, newMessages);
    const { reply, model: servedModel, usage } = await callUpstreamChat(sessionId, upstreamMessages, model);
    session.messages.push(...newMessages, { role: 'assistant', content: reply });
    session.updatedAt = new Date().toISOString();
    await saveSession(session);
    return {
      ok: true,
      sessionId,
      reply,
      model: servedModel,
      usage,
      messagesStored: session.messages.length,
      memoryNotes: session.memory.length,
      upstream: UPSTREAM_BASE_URL,
    };
  });
}

async function handleContext(sessionId, body) {
  const newMessages = validateNewMessages(body);
  return withLock(sessionId, async () => {
    const session = (await loadSession(sessionId)) || newSession(sessionId);
    return {
      ok: true,
      sessionId,
      dryRun: true,
      mutated: false,
      memory: [...session.memory],
      historyMessages: session.messages.length,
      messages: composeMessages(session, newMessages),
    };
  });
}

async function handleProxy(req, res, url) {
  requireUpstream();
  const sessionId = resolveSessionId(req);
  const rest = url.pathname.slice('/v1/proxy'.length) || '/';
  const raw = await readBody(req);
  const target = `${UPSTREAM_BASE_URL}${rest}${url.search}`;

  const headers = { 'x-codex-session-id': sessionId };
  const contentType = req.headers['content-type'];
  if (raw) headers['Content-Type'] = contentType || 'application/json';
  if (UPSTREAM_API_KEY) headers.Authorization = `Bearer ${UPSTREAM_API_KEY}`;
  else if (req.headers.authorization) headers.Authorization = req.headers.authorization;

  let upstreamRes;
  try {
    upstreamRes = await fetch(target, {
      method: req.method,
      headers,
      body: raw || undefined,
      signal: AbortSignal.timeout(UPSTREAM_TIMEOUT_MS),
    });
  } catch (err) {
    throw new HttpError(502, `Upstream unreachable: ${err.message}`, { sessionId });
  }
  const text = await upstreamRes.text();

  await withLock(sessionId, async () => {
    const session = (await loadSession(sessionId)) || newSession(sessionId);
    session.exchanges.push({
      at: new Date().toISOString(),
      method: req.method,
      path: rest,
      status: upstreamRes.status,
      requestSnippet: snippet(raw),
      responseSnippet: snippet(text),
    });
    session.updatedAt = new Date().toISOString();
    await saveSession(session);
  });

  res.writeHead(upstreamRes.status, {
    'Content-Type': upstreamRes.headers.get('content-type') || 'application/json; charset=utf-8',
    'Content-Length': Buffer.byteLength(text),
    'Cache-Control': 'no-store',
    ...CORS,
    'x-codex-session-id': sessionId,
  });
  res.end(text);
}

async function route(req, res) {
  const url = new URL(req.url || '/', `http://${req.headers.host || 'localhost'}`);
  const { pathname } = url;
  const method = req.method;

  if (method === 'OPTIONS') {
    res.writeHead(204, CORS);
    res.end();
    return;
  }

  if (method === 'GET' && pathname === '/ui') {
    if (!uiHtml) throw new HttpError(404, 'Dashboard file (ui.html) is missing from this install');
    return sendHtml(res, 200, uiHtml);
  }

  if (method === 'GET' && pathname === '/') {
    // Browsers (Accept: text/html) get the dashboard; API clients get the JSON index.
    const accept = String(req.headers.accept || '');
    if (uiHtml && accept.includes('text/html')) return sendHtml(res, 200, uiHtml);
    return send(res, 200, {
      ok: true,
      service: SERVICE,
      version: VERSION,
      sessionHeader: 'x-codex-session-id',
      endpoints: [
        'GET  /ui                  (web dashboard)',
        'GET  /v1/health',
        'GET  /v1/sessions',
        'POST /v1/sessions            {id?}',
        'GET  /v1/sessions/:id',
        'DELETE /v1/sessions/:id',
        'GET  /v1/sessions/:id/memory',
        'POST /v1/sessions/:id/memory {note}',
        'POST /v1/sessions/:id/messages {messages:[{role,content}]}',
        'POST /v1/chat                {prompt|messages, model?, sessionId?}',
        'POST /v1/context             {prompt|messages, sessionId?}   (dry run, local)',
        'ALL  /v1/proxy/*             (passthrough to upstream, session header attached)',
      ],
      upstream: UPSTREAM_BASE_URL || null,
    });
  }

  if (method === 'GET' && pathname === '/v1/health') {
    let sessions = 0;
    try {
      sessions = (await fs.readdir(SESSIONS_DIR)).filter((f) => f.endsWith('.json')).length;
    } catch (err) {
      if (err.code !== 'ENOENT') throw err;
    }
    return send(res, 200, {
      ok: true,
      service: SERVICE,
      version: VERSION,
      uptimeSeconds: Math.round(process.uptime()),
      sessions,
      upstream: UPSTREAM_BASE_URL || null,
      dataDir: DATA_DIR,
      ui: uiHtml ? '/ui' : null,
    });
  }

  if (method === 'GET' && pathname === '/v1/sessions') {
    return send(res, 200, await handleSessionList());
  }

  if (method === 'POST' && pathname === '/v1/sessions') {
    const body = await readJson(req);
    const result = await handleSessionCreate(body);
    return send(res, result.created ? 201 : 200, result, result.session.id);
  }

  const sessionMatch = pathname.match(/^\/v1\/sessions\/([^/]+)$/);
  if (sessionMatch) {
    const id = decodeURIComponent(sessionMatch[1]);
    if (!SESSION_ID_RE.test(id)) throw new HttpError(400, 'Invalid session id');
    if (method === 'GET') {
      const session = await loadSession(id);
      if (!session) throw new HttpError(404, 'No such session', { sessionId: id });
      return send(res, 200, { ok: true, session }, id);
    }
    if (method === 'DELETE') {
      const existed = await loadSession(id);
      if (!existed) throw new HttpError(404, 'No such session', { sessionId: id });
      try {
        await fs.unlink(sessionFile(id));
      } catch (err) {
        if (err.code !== 'ENOENT') throw err; // concurrent delete is not an error
      }
      return send(res, 200, { ok: true, deleted: id }, id);
    }
  }

  const memoryMatch = pathname.match(/^\/v1\/sessions\/([^/]+)\/memory$/);
  if (memoryMatch) {
    const id = decodeURIComponent(memoryMatch[1]);
    if (!SESSION_ID_RE.test(id)) throw new HttpError(400, 'Invalid session id');
    if (method === 'GET') {
      const session = await loadSession(id);
      if (!session) throw new HttpError(404, 'No such session', { sessionId: id });
      return send(res, 200, { ok: true, sessionId: id, memory: session.memory, updatedAt: session.updatedAt }, id);
    }
    if (method === 'POST') {
      const body = await readJson(req);
      const note = typeof body.note === 'string' ? body.note.trim() : '';
      if (!note) throw new HttpError(400, 'Provide {note: "non-empty string"}');
      if (note.length > MAX_MEMORY_NOTE) throw new HttpError(400, `note must be ≤ ${MAX_MEMORY_NOTE} characters`);
      return withLock(id, async () => {
        const session = (await loadSession(id)) || newSession(id);
        session.memory.push(note);
        session.updatedAt = new Date().toISOString();
        await saveSession(session);
        return send(res, 200, { ok: true, sessionId: id, memory: session.memory, updatedAt: session.updatedAt }, id);
      });
    }
  }

  const messagesMatch = pathname.match(/^\/v1\/sessions\/([^/]+)\/messages$/);
  if (messagesMatch && method === 'POST') {
    const id = decodeURIComponent(messagesMatch[1]);
    if (!SESSION_ID_RE.test(id)) throw new HttpError(400, 'Invalid session id');
    const body = await readJson(req);
    const messages = validateMessageArray(body.messages);
    return withLock(id, async () => {
      const session = (await loadSession(id)) || newSession(id);
      session.messages.push(...messages);
      session.updatedAt = new Date().toISOString();
      await saveSession(session);
      return send(res, 200, {
        ok: true,
        sessionId: id,
        added: messages.length,
        messagesStored: session.messages.length,
        updatedAt: session.updatedAt,
      }, id);
    });
  }

  if (method === 'POST' && pathname === '/v1/chat') {
    const body = await readJson(req);
    const sessionId = resolveSessionId(req, body);
    try {
      const result = await handleChat(sessionId, body);
      return send(res, 200, result, sessionId);
    } catch (err) {
      // Echo the pinned session on error responses too, so clients can retry safely.
      if (err instanceof HttpError && !err.extra.sessionId) err.extra.sessionId = sessionId;
      throw err;
    }
  }

  if (method === 'POST' && pathname === '/v1/context') {
    const body = await readJson(req);
    const sessionId = resolveSessionId(req, body);
    const result = await handleContext(sessionId, body);
    return send(res, 200, result, sessionId);
  }

  if (pathname === '/v1/proxy' || pathname.startsWith('/v1/proxy/')) {
    if (method === 'GET' || method === 'POST' || method === 'PUT' || method === 'DELETE' || method === 'PATCH') {
      return handleProxy(req, res, url);
    }
  }

  throw new HttpError(404, 'Not found', { hint: 'Open GET / in a browser for the dashboard; GET /v1/health for status' });
}

const server = http.createServer(async (req, res) => {
  try {
    await route(req, res);
  } catch (err) {
    if (err instanceof HttpError) {
      return send(res, err.status, { ok: false, error: err.message, ...err.extra }, err.extra.sessionId || null);
    }
    console.error('[arena-local-bridge] unhandled error:', err);
    return send(res, 500, { ok: false, error: 'Internal server error' });
  }
});

let uiHtml = null;
try {
  uiHtml = await fs.readFile(path.join(HERE, 'ui.html'), 'utf8');
} catch {
  console.log('ui.html not found — web dashboard disabled (JSON index still at GET /)');
}

await fs.mkdir(SESSIONS_DIR, { recursive: true });

server.listen(PORT, HOST, () => {
  const { port } = server.address();
  console.log(`${SERVICE} v${VERSION} listening port ${port} (host ${HOST})`);
  console.log(`Data directory: ${DATA_DIR}`);
  console.log(`Upstream: ${UPSTREAM_BASE_URL || '(none — session/memory API is fully local)'}`);
  console.log('Session header: x-codex-session-id. Stop with Ctrl+C.');
});
