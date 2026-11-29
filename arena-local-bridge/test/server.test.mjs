// Tests for arena-local-bridge. Zero external dependencies: uses node:test,
// an in-process mock upstream, and the real server.mjs spawned as a child.
//
// Run: npm test   (or: node --test test/)

import { test, before, after } from 'node:test';
import assert from 'node:assert/strict';
import http from 'node:http';
import { spawn } from 'node:child_process';
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const SERVER = path.join(HERE, '..', 'server.mjs');

let upstream; // in-process mock OpenAI-compatible server
let upstreamPort;
let upstreamRequests = [];

let bridge; // child process with upstream configured
let bridgePort;
let bridgeDataDir;

let localBridge; // child process with NO upstream (local-only mode)
let localBridgePort;
let localBridgeDataDir;

const listen = (server) => new Promise((resolve) => {
  server.listen(0, '127.0.0.1', () => resolve(server.address().port));
});

async function startBridge(env) {
  const child = spawn(process.execPath, [SERVER], {
    env: { ...process.env, ...env },
    stdio: ['ignore', 'pipe', 'pipe'],
  });
  let out = '';
  const port = await new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(new Error(`bridge did not start; output:\n${out}`)), 10_000);
    child.stdout.on('data', (chunk) => {
      out += chunk;
      const match = out.match(/listening port (\d+)/);
      if (match) {
        clearTimeout(timer);
        resolve(Number(match[1]));
      }
    });
    child.on('exit', (code) => {
      clearTimeout(timer);
      reject(new Error(`bridge exited early (code ${code}); output:\n${out}`));
    });
  });
  return { child, port };
}

const req = async (port, method, pathname, body = undefined, headers = {}) => {
  const res = await fetch(`http://127.0.0.1:${port}${pathname}`, {
    method,
    headers: body === undefined ? headers : { 'Content-Type': 'application/json', ...headers },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const text = await res.text();
  let json = null;
  try { json = JSON.parse(text); } catch { /* non-JSON (proxy passthrough) */ }
  return { status: res.status, headers: res.headers, json, text };
};

before(async () => {
  upstreamRequests = [];
  upstream = http.createServer((req2, res) => {
    let raw = '';
    req2.on('data', (c) => { raw += c; });
    req2.on('end', () => {
      const body = raw ? JSON.parse(raw) : null;
      upstreamRequests.push({ method: req2.method, url: req2.url, headers: req2.headers, body });
      if (req2.url.startsWith('/chat/completions')) {
        const messages = body?.messages || [];
        const payload = JSON.stringify({
          id: 'mock-1',
          model: body?.model,
          choices: [{ index: 0, message: { role: 'assistant', content: `reply:${messages.length}` } }],
          usage: { prompt_tokens: 1, completion_tokens: 1, total_tokens: 2 },
        });
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(payload);
      } else if (req2.url.startsWith('/echo/')) {
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({
          ok: true,
          path: req2.url,
          sessionId: req2.headers['x-codex-session-id'] || null,
          got: body,
        }));
      } else {
        res.writeHead(404, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ error: 'mock upstream: not found' }));
      }
    });
  });
  upstreamPort = await listen(upstream);

  bridgeDataDir = await fs.mkdtemp(path.join(os.tmpdir(), 'bridge-a-'));
  const started = await startBridge({
    PORT: '0',
    HOST: '127.0.0.1',
    DATA_DIR: bridgeDataDir,
    UPSTREAM_BASE_URL: `http://127.0.0.1:${upstreamPort}`,
    UPSTREAM_MODEL: 'test-model',
  });
  bridge = started.child;
  bridgePort = started.port;

  localBridgeDataDir = await fs.mkdtemp(path.join(os.tmpdir(), 'bridge-b-'));
  const startedLocal = await startBridge({
    PORT: '0',
    HOST: '127.0.0.1',
    DATA_DIR: localBridgeDataDir,
  });
  localBridge = startedLocal.child;
  localBridgePort = startedLocal.port;
});

after(async () => {
  for (const child of [bridge, localBridge]) {
    if (child && !child.killed) child.kill('SIGTERM');
  }
  if (upstream) upstream.close();
  for (const dir of [bridgeDataDir, localBridgeDataDir]) {
    if (dir) await fs.rm(dir, { recursive: true, force: true });
  }
});

test('health reports ok, version and the configured upstream', async () => {
  const res = await req(bridgePort, 'GET', '/v1/health');
  assert.equal(res.status, 200);
  assert.equal(res.json.ok, true);
  assert.equal(res.json.service, 'arena-local-bridge');
  assert.equal(res.json.version, 1);
  assert.match(res.json.upstream, /^http:\/\/127\.0\.0\.1:\d+$/);
});

test('session CRUD: create/list/get/delete, invalid ids rejected', async () => {
  const created = await req(bridgePort, 'POST', '/v1/sessions', { id: 'crud-test' });
  assert.equal(created.status, 201);
  assert.equal(created.json.created, true);
  assert.equal(created.json.session.id, 'crud-test');
  assert.equal(created.headers.get('x-codex-session-id'), 'crud-test');

  const again = await req(bridgePort, 'POST', '/v1/sessions', { id: 'crud-test' });
  assert.equal(again.status, 200); // idempotent create
  assert.equal(again.json.created, false);

  const list = await req(bridgePort, 'GET', '/v1/sessions');
  assert.equal(list.status, 200);
  assert.ok(list.json.sessions.some((s) => s.id === 'crud-test'));

  const got = await req(bridgePort, 'GET', '/v1/sessions/crud-test');
  assert.equal(got.status, 200);
  assert.deepEqual(got.json.session.messages, []);

  const bad = await req(bridgePort, 'POST', '/v1/sessions', { id: '../escape-attempt' });
  assert.equal(bad.status, 400);

  const deleted = await req(bridgePort, 'DELETE', '/v1/sessions/crud-test');
  assert.equal(deleted.status, 200);
  const missing = await req(bridgePort, 'GET', '/v1/sessions/crud-test');
  assert.equal(missing.status, 404);
});

test('memory notes append and read back', async () => {
  const first = await req(bridgePort, 'POST', '/v1/sessions/mem-test/memory', { note: 'prefers metric units' });
  assert.equal(first.status, 200);
  assert.deepEqual(first.json.memory, ['prefers metric units']);

  const second = await req(bridgePort, 'POST', '/v1/sessions/mem-test/memory', { note: 'deadline is 15:00 SAST' });
  assert.equal(second.status, 200);
  assert.equal(second.json.memory.length, 2);

  const read = await req(bridgePort, 'GET', '/v1/sessions/mem-test/memory');
  assert.equal(read.status, 200);
  assert.deepEqual(read.json.memory, ['prefers metric units', 'deadline is 15:00 SAST']);

  const empty = await req(bridgePort, 'POST', '/v1/sessions/mem-test/memory', { note: '   ' });
  assert.equal(empty.status, 400);
});

test('chat pins x-codex-session-id and replays history across turns', async () => {
  upstreamRequests.length = 0;
  const sid = 'chat-session-1';

  const turn1 = await req(bridgePort, 'POST', '/v1/chat', { prompt: 'first question' }, { 'x-codex-session-id': sid });
  assert.equal(turn1.status, 200);
  assert.equal(turn1.json.sessionId, sid);
  assert.equal(turn1.json.reply, 'reply:1'); // only the new user message so far
  assert.equal(turn1.headers.get('x-codex-session-id'), sid);

  const turn2 = await req(bridgePort, 'POST', '/v1/chat', { prompt: 'second question' }, { 'x-codex-session-id': sid });
  assert.equal(turn2.status, 200);
  assert.equal(turn2.json.reply, 'reply:3'); // upstream saw user1 + assistant1 + user2 replayed
  assert.equal(turn2.json.messagesStored, 4); // both turns persisted: 2 messages each

  assert.equal(upstreamRequests.length, 2);
  for (const r of upstreamRequests) {
    assert.equal(r.headers['x-codex-session-id'], sid, 'every upstream call carries the session header');
  }
  const replayed = upstreamRequests[1].body.messages;
  assert.equal(replayed.length, 3);
  assert.equal(replayed[0].content, 'first question');
  assert.equal(replayed[1].role, 'assistant');
  assert.equal(replayed[2].content, 'second question');

  // Auto-created session id (no header) must be a UUID echoed back for pinning.
  const auto = await req(bridgePort, 'POST', '/v1/chat', { prompt: 'no header' });
  assert.equal(auto.status, 200);
  assert.match(auto.json.sessionId, /^[0-9a-f-]{36}$/);
  assert.equal(auto.headers.get('x-codex-session-id'), auto.json.sessionId);
});

test('memory notes are injected as a system message', async () => {
  upstreamRequests.length = 0;
  const sid = 'mem-inject-1';
  await req(bridgePort, 'POST', '/v1/sessions', { id: sid });
  await req(bridgePort, 'POST', `/v1/sessions/${sid}/memory`, { note: 'user is in Cape Town' });

  const res = await req(bridgePort, 'POST', '/v1/chat', { prompt: 'hello' }, { 'x-codex-session-id': sid });
  assert.equal(res.status, 200);

  const messages = upstreamRequests[0].body.messages;
  assert.equal(messages[0].role, 'system');
  assert.match(messages[0].content, /Persistent session memory/);
  assert.match(messages[0].content, /user is in Cape Town/);
  assert.equal(messages[1].content, 'hello');

  // Older memory snapshots must not accumulate across turns.
  await req(bridgePort, 'POST', '/v1/chat', { prompt: 'again' }, { 'x-codex-session-id': sid });
  const second = upstreamRequests[1].body.messages;
  assert.equal(second.filter((m) => m.role === 'system' && m.content.includes('Persistent session memory')).length, 1);
});

test('POST /v1/context dry-runs composition without mutating the session', async () => {
  upstreamRequests.length = 0;
  await req(bridgePort, 'POST', '/v1/sessions', { id: 'ctx-1' });
  await req(bridgePort, 'POST', '/v1/sessions/ctx-1/memory', { note: 'uses fahrenheit' });

  const res = await req(bridgePort, 'POST', '/v1/context', { prompt: 'inspect me', sessionId: 'ctx-1' });
  assert.equal(res.status, 200);
  assert.equal(res.json.dryRun, true);
  assert.equal(res.json.messages.length, 2);
  assert.equal(res.json.messages[0].role, 'system');
  assert.match(res.json.messages[0].content, /uses fahrenheit/);

  const session = await req(bridgePort, 'GET', '/v1/sessions/ctx-1');
  assert.equal(session.json.session.messages.length, 0); // untouched
  assert.equal(upstreamRequests.length, 0); // dry run never contacts the upstream
});

test('messages can be seeded locally and continued without an upstream', async () => {
  const seed = await req(bridgePort, 'POST', '/v1/sessions/seed-1/messages', {
    messages: [
      { role: 'user', content: 'seeded question' },
      { role: 'assistant', content: 'seeded answer' },
    ],
  });
  assert.equal(seed.status, 200);
  assert.equal(seed.json.added, 2);
  assert.equal(seed.json.messagesStored, 2);
  assert.equal(seed.headers.get('x-codex-session-id'), 'seed-1');

  // Continuing the conversation must replay the seeded history.
  const ctx = await req(bridgePort, 'POST', '/v1/context', { prompt: 'continue', sessionId: 'seed-1' });
  assert.equal(ctx.status, 200);
  const msgs = ctx.json.messages;
  assert.equal(msgs.length, 3);
  assert.equal(msgs[0].content, 'seeded question');
  assert.equal(msgs[1].role, 'assistant');
  assert.equal(msgs[2].content, 'continue');

  // Validation: bad role and missing messages array are rejected.
  const badRole = await req(bridgePort, 'POST', '/v1/sessions/seed-1/messages', {
    messages: [{ role: 'robot', content: 'x' }],
  });
  assert.equal(badRole.status, 400);
  const missing = await req(bridgePort, 'POST', '/v1/sessions/seed-1/messages', {});
  assert.equal(missing.status, 400);

  // Seeding an unknown session id creates it.
  const fresh = await req(bridgePort, 'POST', '/v1/sessions/seed-fresh/messages', {
    messages: [{ role: 'user', content: 'hello from import' }],
  });
  assert.equal(fresh.status, 200);
  assert.equal(fresh.json.messagesStored, 1);
});

test('chat without an upstream returns a clear 400', async () => {
  const res = await req(localBridgePort, 'POST', '/v1/chat', { prompt: 'hi' });
  assert.equal(res.status, 400);
  assert.match(res.json.error, /UPSTREAM_BASE_URL is not set/);

  // The local-only bridge still offers the full session + memory API.
  const mem = await req(localBridgePort, 'POST', '/v1/sessions/local-1/memory', { note: 'still works offline' });
  assert.equal(mem.status, 200);
  const health = await req(localBridgePort, 'GET', '/v1/health');
  assert.equal(health.json.upstream, null);
});

test('proxy attaches the session header and records the exchange', async () => {
  upstreamRequests.length = 0;
  const sid = 'proxy-1';
  const res = await req(bridgePort, 'POST', '/v1/proxy/echo/hello', { a: 1 }, { 'x-codex-session-id': sid });
  assert.equal(res.status, 200);
  assert.equal(res.json.path, '/echo/hello');
  assert.equal(res.json.sessionId, sid);
  assert.equal(res.headers.get('x-codex-session-id'), sid);
  assert.equal(upstreamRequests[0].headers['x-codex-session-id'], sid);

  const session = await req(bridgePort, 'GET', `/v1/sessions/${sid}`);
  assert.equal(session.status, 200);
  assert.equal(session.json.session.exchanges.length, 1);
  assert.equal(session.json.session.exchanges[0].path, '/echo/hello');
  assert.equal(session.json.session.exchanges[0].status, 200);
});

test('invalid x-codex-session-id is rejected with 400', async () => {
  const res = await req(bridgePort, 'POST', '/v1/chat', { prompt: 'hi' }, { 'x-codex-session-id': 'bad id with spaces!' });
  assert.equal(res.status, 400);
  assert.match(res.json.error, /\[A-Za-z0-9_-\]\{1,128\}/);
});

test('GET / serves the dashboard to browsers and the JSON index to API clients', async () => {
  const html = await req(bridgePort, 'GET', '/', undefined, { Accept: 'text/html,application/xhtml+xml' });
  assert.equal(html.status, 200);
  assert.match(html.headers.get('content-type') || '', /text\/html/);
  assert.match(html.text, /arena-local-bridge/);
  assert.match(html.text, /x-codex-session-id|session/);

  const json = await req(bridgePort, 'GET', '/'); // fetch default Accept: */*
  assert.equal(json.status, 200);
  assert.equal(json.json.sessionHeader, 'x-codex-session-id');
  assert.ok(json.json.endpoints.some((e) => e.includes('/ui')));

  const ui = await req(bridgePort, 'GET', '/ui');
  assert.equal(ui.status, 200);
  assert.match(ui.headers.get('content-type') || '', /text\/html/);
  assert.match(ui.text, /session-list/);
});

test('unknown routes return 404 with a hint', async () => {
  const res = await req(bridgePort, 'GET', '/v1/nope');
  assert.equal(res.status, 404);
  assert.equal(res.json.hint, 'Open GET / in a browser for the dashboard; GET /v1/health for status');
});
