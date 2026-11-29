# arena-local-bridge

True persistent sessions and API-level control for agent traffic, keyed by the **`x-codex-session-id`** header. Zero dependencies. Runs anywhere Node 18+ runs — including a **Redmi Note 10 Pro** via Termux — and costs nothing: no account, no API key, no cloud service, no telemetry.

```
client (curl / script / agent / browser)
   │   POST /v1/chat   +  x-codex-session-id: <id>
   ▼
arena-local-bridge  (Node, ~1 file, runs on your device)
   ├── data/sessions/<id>.json   ← conversation history + memory notes, on disk
   ├── x-codex-session-id echoed on every response (pin it and reuse it)
   └── UPSTREAM_BASE_URL (optional) ← header attached on every forward
```

## What `x-codex-session-id` really is (honest scope)

- **It is real.** `x-codex-session-id` is the de-facto session-affinity header across the Codex-compatible proxy/gateway ecosystem (codex-lb, OmniRoute, agentgate, dsh-endpoint and others recognise it alongside `x-session-id`, `session-id` and `thread-id`). Gateways use it to pin a multi-turn agent run to one connection/session so context and prompt-cache survive across requests.
- **What this bridge guarantees:** for anything you route through it, that header *is* the session key. History and memory notes persist on disk per id, every response echoes the id back, and every forward carries it upstream. Your API-level control is the REST surface below.
- **What it does not do:** it does not change how Arena's own Agent Mode stores its conversations — Arena manages that itself, and I found no public documentation that Agent Mode accepts a session-pinning header. Memory you want to keep *across* your own tools, scripts and gateways is exactly what this bridge gives you: stable, device-local, yours.

## Features

- **Web dashboard** — open `/` in any browser (phone included): list sessions, read/add memory notes, send test prompts, append history, inspect stored messages and proxy exchanges. Served by the same process, no build step.
- **Seed & import** — `POST /v1/sessions/:id/messages` appends arbitrary system/user/assistant turns with no model involved, so you can continue from context imported from anywhere.
- **Durable sessions** — one JSON file per id under `data/sessions/`, atomic writes, survives restarts.
- **Conversation replay** — `/v1/chat` sends stored history + the new turn upstream, so a client may send only the latest prompt and still get full context.
- **Append-only memory notes** — `POST /v1/sessions/:id/memory` stores facts that get injected as a system message on every subsequent turn (old snapshots are never duplicated).
- **Header pinning** — `x-codex-session-id` (fallback `x-session-id`, then `body.sessionId`; otherwise a UUID you should pin from the response) is echoed back on every response and attached on every upstream call.
- **Passthrough control** — `/v1/proxy/*` forwards any method/path to the upstream with the session header attached and records a metadata exchange log per session.
- **Dry-run** — `POST /v1/context` shows exactly the messages a turn would send upstream, without contacting it or mutating anything.
- **Fully local mode** — with no upstream configured, the session + memory + context API still works; only chat/proxy need an upstream.

## Quick start (any machine)

```sh
cd arena-local-bridge
node server.mjs                       # http://127.0.0.1:8747
npm test                              # 12 tests, no install needed
```

Then open <http://127.0.0.1:8747/> in a browser for the dashboard (browsers get the UI at `/`; API clients sending `Accept: */*` still get the JSON endpoint index).

With an OpenAI-compatible upstream (optional):

```sh
UPSTREAM_BASE_URL=https://your-gateway.example \
UPSTREAM_API_KEY=... \
UPSTREAM_MODEL=gpt-4o-mini \
node server.mjs
```

## Run on a Redmi Note 10 Pro (free)

The phone runs the bridge itself through [Termux](https://termux.dev) — a free, open-source terminal emulator. No root, no Play Store purchase, no paid service.

1. **Install Termux** from [F-Droid](https://f-droid.org/en/packages/com.termux/) (recommended — the Play Store build is outdated) or [GitHub releases](https://github.com/termux/termux-app/releases). It is free.
2. **Prepare the environment:**
   ```sh
   pkg update && pkg upgrade
   pkg install nodejs git
   ```
3. **Get the bridge and start it:**
   ```sh
   git clone --branch arena/b9832796-github-app https://github.com/ianwest09/GitHub-app.git
   cd GitHub-app/arena-local-bridge
   node server.mjs
   ```
   (Once this branch is merged to `main`, a plain `git clone` works too.)
   It prints `arena-local-bridge v1 listening port 8747`. Check it in the phone browser: <http://127.0.0.1:8747/v1/health>.
4. **Keep it alive on MIUI:** Settings → Apps → Termux → Battery saver → **No restrictions**. MIUI aggressively kills background processes; without this the bridge dies when the screen locks. (Optional: `pkg install wake-lock` and run `termux-wake-lock` before starting the server.)
5. **Optional upstream:** `UPSTREAM_BASE_URL=... UPSTREAM_MODEL=... node server.mjs`. Point it at any OpenAI-compatible endpoint you already have — including a free local one (e.g. llama.cpp / Ollama on the same phone or a LAN machine). The bridge itself never requires payment of any kind.

From other devices on the same Wi-Fi the bridge binds `0.0.0.0` by default, so use `http://<phone-ip>:8747`. It is plain HTTP on your LAN — see Security.

## API reference

Every response for a session carries `x-codex-session-id: <id>` — send it back to stay on the same session.

| Method | Path | Body | What it does |
| --- | --- | --- | --- |
| GET | `/` | — | **Web dashboard** for browsers; JSON endpoint index for API clients |
| GET | `/ui` | — | Dashboard directly (always HTML) |
| GET | `/v1/health` | — | Status, session count, upstream, data dir |
| GET | `/v1/sessions` | — | List sessions (id, timestamps, counts) |
| POST | `/v1/sessions` | `{id?}` | Create session (idempotent; 201 new / 200 existing) |
| GET | `/v1/sessions/:id` | — | Full session incl. history, memory, exchange log |
| DELETE | `/v1/sessions/:id` | — | Delete a session |
| GET | `/v1/sessions/:id/memory` | — | Read memory notes |
| POST | `/v1/sessions/:id/memory` | `{note}` | Append a memory note (≤ 4000 chars) |
| POST | `/v1/sessions/:id/messages` | `{messages:[{role,content}]}` | Append to history locally — seed/import context with no model needed |
| POST | `/v1/chat` | `{prompt\|messages, model?, sessionId?}` | Chat with upstream; persists history; needs upstream |
| POST | `/v1/context` | `{prompt\|messages, sessionId?}` | Dry run: composed upstream messages, no side effects |
| ALL | `/v1/proxy/*` | any | Passthrough to upstream with session header attached |

Session id rules: `[A-Za-z0-9_-]{1,128}` (same convention Codex-style proxies use); anything else is a `400`.

### Example session lifecycle

```sh
B=http://127.0.0.1:8747

# Turn 1 — no header yet, the bridge mints a UUID and echoes it back
curl -si -X POST $B/v1/chat -H 'Content-Type: application/json' \
  -d '{"prompt":"remember that I prefer metric units"}' | grep -i x-codex-session-id
# → x-codex-session-id: 3f1c…

# Turn 2 — pin it; history + memory travel with the request
curl -s -X POST $B/v1/chat -H 'Content-Type: application/json' \
  -H 'x-codex-session-id: 3f1c…' -d '{"prompt":"what do I prefer?"}'

# API-level control: add a durable fact, inspect, reset
curl -s -X POST $B/v1/sessions/3f1c…/memory -H 'Content-Type: application/json' \
  -d '{"note":"deadline is 15:00 SAST"}'
curl -s $B/v1/sessions/3f1c…
curl -s -X DELETE $B/v1/sessions/3f1c…
```

## Configuration

| Env var | Default | Meaning |
| --- | --- | --- |
| `PORT` | `8747` | Listen port |
| `HOST` | `0.0.0.0` | Bind address (`127.0.0.1` for phone-local only) |
| `DATA_DIR` | `./data` | Where sessions are persisted |
| `UPSTREAM_BASE_URL` | *(none)* | OpenAI-compatible base URL; unset = local-only mode |
| `UPSTREAM_API_KEY` | *(none)* | Sent as `Authorization: Bearer …` if set |
| `UPSTREAM_CHAT_PATH` | `/chat/completions` | Chat path appended to the base URL |
| `UPSTREAM_MODEL` | *(none)* | Default model when the request omits `model` |
| `UPSTREAM_TIMEOUT_MS` | `60000` | Upstream request timeout |

## Tests

```sh
npm test        # or: node --test
```

12 tests, no dependencies: session CRUD, memory append/read, cross-turn history replay, header pinning on every upstream call, memory-note injection, dry-run non-mutation, local history seeding/import, local-only mode, proxy logging, id validation, dashboard content negotiation, 404 hint. The suite spawns the real `server.mjs` against an in-process mock upstream.

## Security

- Plain HTTP, no TLS — bind `127.0.0.1` if only the phone itself needs it, and never port-forward this to the public internet without a tunnel.
- With the default `0.0.0.0` bind, anyone on your LAN can read and delete sessions.
- Session files are plaintext JSON under `data/sessions/` — treat the data directory like any personal notes folder.
- The bridge makes no outbound calls unless you configure `UPSTREAM_BASE_URL`.
