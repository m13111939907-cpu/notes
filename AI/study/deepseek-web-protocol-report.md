# chat.deepseek.com Web Chat Wire Protocol — Technical Report (2025)

Research date: current session. Method: source-level inspection of 8+ independent reverse-engineering implementations (fetched directly from GitHub/npm during this research), cross-checked against each other. All endpoint/field claims below are verified against at least two working implementations.

> ⚠️ **Bottom line up front**: The free web protocol is *not* OpenAI-shaped. There is **no** `messages[]` array, **no** `model: "deepseek-chat"` field, **no** `/api/v0/chat/completions` (plural) endpoint on chat.deepseek.com. The real protocol is:
> `POST /api/v0/chat/completion` with `{chat_session_id, parent_message_id, model_type, prompt, ref_file_ids, thinking_enabled, search_enabled, preempt}`, gated by a **proof-of-work** header `x-ds-pow-response`, returning a custom **`{p, o, v}` JSON-patch-style SSE stream** (not `choices[].delta`).

---

## 1. End-to-end request flow (what your adapter must do per message)

```
1. Auth:      userToken (from browser localStorage)  →  GET /api/v0/users/current  →  access token
2. Session:   POST /api/v0/chat_session/create  {}   →  chat_session.id   (TTL 3 days)
3. PoW:       POST /api/v0/chat/create_pow_challenge  {"target_path":"/api/v0/chat/completion"}
              →  challenge {algorithm, challenge, salt, signature, difficulty, expire_at, target_path}
4. Solve:     wasm_solve(challenge, salt_expire_at_, difficulty) via official WASM → answer
              →  base64(JSON{algorithm, challenge, salt, answer, signature, target_path})
5. Complete:  POST /api/v0/chat/completion   (header x-ds-pow-response)   → SSE stream
6. Parse:     {p,o,v} deltas; collect fragments[].type=="RESPONSE" content; end on response/status=="FINISHED"
```

Steps 2–5 are repeated for every message (a fresh PoW is required per completion request). Session and parent_message_id carry multi-turn state.

---

## 2. Authentication

### 2.1 The token (`userToken`)

The web app stores your session token in browser localStorage under the key `userToken`:

```js
// localStorage.getItem('userToken') →
{"value":"<TOKEN>","__version":"0"}
```

So an adapter needs to unwrap `.value`. The raw token works as `Authorization: Bearer <token>`.

- **Manual capture** (user-facing): DevTools → Application → Local Storage → `https://chat.deepseek.com` → `userToken`. Documented identically in [springmusk026/DeepSeek-Chat-API-Client README](https://github.com/springmusk026/DeepSeek-Chat-API-Client) and [sums001/Deepseek-API `deepseek/auth.py`](https://raw.githubusercontent.com/sums001/Deepseek-API/main/deepseek/auth.py).
- **Programmatic capture**: Playwright login → poll `localStorage.userToken` (see [sums001 auth.py](https://raw.githubusercontent.com/sums001/Deepseek-API/main/deepseek/auth.py)). The sign-in page is `https://chat.deepseek.com/sign_in`; a persistent Chromium profile makes it a one-time manual step (AWS WAF human check).
- **Full programmatic login without a browser** (no human check needed if your IP is clean): `POST https://chat.deepseek.com/api/v0/users/login`:

```json
{"email": null, "mobile": "+8613800000000", "password": "…", "area_code": "+86",
 "device_id": "<16 random hex>", "os": "web"}
```
(email **or** mobile; the other must be `null`/`""`; `device_id` and `os` are mandatory — omitting them returns HTTP 422.) Response: `data.biz_data.user.token` (and the full user object). Errors: `data.biz_code=2, biz_msg="PASSWORD_OR_USER_NAME_IS_WRONG"`. Sources: [NIyueeE/ds-free-api raw-api-reference.md §0](https://raw.githubusercontent.com/NIyueeE/ds-free-api/main/ds_core/raw-api-reference.md), [Fly143/deepseek-free-api proxy.py](https://raw.githubusercontent.com/Fly143/deepseek-free-api/main/proxy.py).

### 2.2 Token validation / refresh: `GET /api/v0/users/current`

The current implementations exchange the (long-lived) `userToken` for the active access token via:

```
GET https://chat.deepseek.com/api/v0/users/current
Authorization: Bearer <userToken>
→ 200 {"code":0,"data":{"biz_code":0,"biz_data":{"token":"<access token>", ...}}}
```

Use `data.biz_data.token` as the Bearer for all subsequent calls. The returned token is (practically) the same credential; the endpoint validates it and hands back the usable token. Cache it ~1 h (OmniRoute caches 1 h; Alex01 caches with `ACCESS_TOKEN_EXPIRES`). On `401`/`403` or body `code==40003` the token is dead — re-capture a fresh `userToken`. Sources: [OmniRoute `deepseek-web.ts` `acquireAccessToken()`](https://raw.githubusercontent.com/diegosouzapw/OmniRoute/main/open-sse/executors/deepseek-web.ts), [Alex01 `chat.ts` `requestToken()`](https://huggingface.co/spaces/Alex01/deepseek-api/raw/main/src/api/controllers/chat.ts).

### 2.3 The `ds_session_id` cookie (legacy path)

Older tools ([smkttl/deepseek-api](https://github.com/smkttl/deepseek-api)) authenticate with **two** credentials: the `ds_session_id` **cookie** (captured from the browser's request cookies) plus the `Authorization` Bearer token. The modern flow works with **only** the Bearer token — OmniRoute and Alex01 send a *synthetically generated* fake cookie (`intercom-HWWAFSESTIME=…; HWWAFSESID=…`) and still pass. Conclusion: the cookie is **not** cryptographically verified; keep it optional. The `userToken` is the only real credential.

### 2.4 Session creation

```
POST https://chat.deepseek.com/api/v0/chat_session/create
Authorization: Bearer <token>
Content-Type: application/json
body: {}            (some clients send {"character_id": null}; {} is what current tools send)
→ 200 {"code":0,"data":{"biz_code":0,"biz_msg":"","biz_data":{
      "chat_session":{"id":"e6795fb3-272f-4782-87cf-6d6140b5bf76","seq_id":197895830,
                      "agent":"chat","model_type":"default","title":null,"title_type":"WIP",
                      "version":0,"current_message_id":null,"pinned":false,
                      "inserted_at":…,"updated_at":…},
      "ttl_seconds":259200}}}
```

- Take `data.biz_data.chat_session.id` (newer shape). Older servers also expose it at `data.biz_data.id` — handle both.
- `ttl_seconds: 259200` = **3-day session lifetime**.
- You can create a session per request (simple, avoids stale-session bugs) or reuse one for multi-turn. Source: [NIyueeE raw-api-reference.md §1](https://raw.githubusercontent.com/NIyueeE/ds-free-api/main/ds_core/raw-api-reference.md).

### 2.5 Request headers (all endpoints)

| Header | Value | Required? |
|---|---|---|
| `Authorization` | `Bearer <access token>` | Yes |
| `Content-Type` | `application/json` | Yes (except upload) |
| `User-Agent` | a real Chrome UA, e.g. `Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/132.0.0.0 Safari/537.36` | Yes — WAF heuristics |
| `x-client-platform` | `web` | Yes (observed `android` variants exist) |
| `x-client-version` | `2.0.0` / `2.0.2` (current); older builds used `1.5.0`, `1.0.0-always` | Soft; too-old values may be rejected |
| `x-app-version` | `20241129.1` (older) … `2.0.0` (current) | Soft |
| `x-client-locale` | `en_US` / `zh_CN` | Soft |
| `x-client-bundle-id` | `com.deepseek.chat` | Optional (seen on newer web) |
| `x-client-timezone-offset` | seconds, e.g. `19800` | Optional |
| `x-ds-pow-response` | base64 PoW answer JSON (see §5) | **Required on completion/upload/edit** |
| `origin` / `referer` | `https://chat.deepseek.com` / `https://chat.deepseek.com/a/chat/s/<session_id>` | Recommended |
| `Cookie` | real or fake; harmless | Optional in modern flow |

Header sets observed: [smkttl main.py](https://raw.githubusercontent.com/smkttl/deepseek-api/main/DeepSeekAPI/DeepSeekChat/main.py), [sums001 client.py](https://raw.githubusercontent.com/sums001/Deepseek-API/main/deepseek/client.py), [Fly143 proxy.py](https://raw.githubusercontent.com/Fly143/deepseek-free-api/main/proxy.py), [somediverse api.py](https://raw.githubusercontent.com/somediverse/DeepSeekAPI.free/main/dsk/api.py).

### 2.6 Response envelope

Every non-streaming endpoint returns the uniform envelope:

```json
{"code":0,"msg":"","data":{"biz_code":0,"biz_msg":"","biz_data":{…}}}
```

- `code != 0` → system error (e.g. `40003` = "Authorization Failed (invalid token)", `40002` = rate-limit-ish; OmniRoute maps 40003→401, 40002→429).
- `biz_code != 0` → business error (e.g. `2` = wrong password, `1` = ILLEGAL_CHAT_SESSION_ID, `5` = EMPTY_CHAT_SESSION, `26` = invalid message id).
- Missing fields → HTTP 422 with FastAPI-style `{"detail":[{"loc":["body","<field>"]}]}`.

---

## 3. Chat completion endpoint

### 3.1 The exact call

```
POST https://chat.deepseek.com/api/v0/chat/completion
Accept: text/event-stream
Authorization: Bearer <access token>
x-ds-pow-response: <base64 PoW answer>      ← fresh for every request
Content-Type: application/json

{
  "chat_session_id":   "<uuid from session create>",
  "parent_message_id": null,                // null on first turn; else last response message_id (int, e.g. 2)
  "model_type":        "default",           // "default" | "expert" | "vision"  (see §3.2)
  "prompt":            "Hello!",
  "ref_file_ids":      [],                  // uploaded-file ids (session-level memory)
  "thinking_enabled":  true,                // DeepThink
  "search_enabled":    false,               // web search
  "preempt":           false
}
```

Sources: [NIyueeE raw-api-reference.md §4](https://raw.githubusercontent.com/NIyueeE/ds-free-api/main/ds_core/raw-api-reference.md) (canonical), [smkttl main.py](https://raw.githubusercontent.com/smkttl/deepseek-api/main/DeepSeekAPI/DeepSeekChat/main.py), [sums001 client.py](https://raw.githubusercontent.com/sums001/Deepseek-API/main/deepseek/client.py), [Fly143 proxy.py `_do_chat`](https://raw.githubusercontent.com/Fly143/deepseek-free-api/main/proxy.py), [OmniRoute `performCompletion`](https://raw.githubusercontent.com/diegosouzapw/OmniRoute/main/open-sse/executors/deepseek-web.ts), [Alex01 chat.ts](https://huggingface.co/spaces/Alex01/deepseek-api/raw/main/src/api/controllers/chat.ts).

**On the fields you asked about:**
- `messages[]` — **not used**. The endpoint takes a single flattened `prompt` string. Clients that need multi-turn history either send the whole history as one prompt, or (better) use `parent_message_id` chaining and let the server keep history. OmniRoute documents this explicitly ("The web endpoint takes only a `prompt` string, not a messages array").
- `model` / `stream` / `temperature` / `max_tokens` / `multi_round` — **not part of the protocol**. One client ([springmusk026](https://github.com/springmusk026/DeepSeek-Chat-API-Client)) sends `model:"deepseek-chat", stream:true, temperature:0.7, max_tokens:4096`; these are ignored by the server. Do not rely on them.
- `parent_message_id` — the response id from the **previous** turn's `ready` event (`response_message_id`, an integer, first turn is usually `2`). `null` for a brand-new session. Also encode "sessionId@parentId" yourself if you want resumable conversation ids (Alex01, sums001 do this).
- `action` — occasionally seen (`action: null`); omit it.

### 3.2 `model_type` and model-name mapping

The wire value is a small enum: `"default"` (Instant/fast), `"expert"` (the stronger/slower model), `"vision"` (image chat). **You never send `"deepseek-chat"`, `"deepseek-reasoner"` or `"deepseek-v4"` on the wire.**

The UI-facing model names are composites of `model_type` + `thinking_enabled` + `search_enabled`:

| UI model id (as exposed by OmniRoute's provider) | model_type | thinking_enabled | search_enabled |
|---|---|---|---|
| `deepseek-v4-pro` | `expert` | false | false |
| `deepseek-v4-pro-think` | `expert` | true | false |
| `deepseek-v4-pro-search` | `expert` | false | true |
| `deepseek-v4-pro-think-search` | `expert` | true | true |
| `deepseek-v4-flash` | `default` | false | false |
| `deepseek-v4-flash-think` | `default` | true | false |
| `deepseek-chat` / `deepseek-reasoner` (compat aliases) | default/expert | false/true | false |
| `DeepSeek-R1`, `DeepSeek-V3.2`, `DeepSeek-Search` | legacy aliases | per name | per name |

Source: [OmniRoute `deepseek/web/index.ts`](https://raw.githubusercontent.com/diegosouzapw/OmniRoute/main/open-sse/config/providers/registry/deepseek/web/index.ts) + [`resolveModelOptions()`](https://raw.githubusercontent.com/diegosouzapw/OmniRoute/main/open-sse/executors/deepseek-web.ts).

**Dynamic model discovery** (optional, nice for `/v1/models`):

```
GET https://chat.deepseek.com/api/v0/client/settings?did=<random-uuid>&scope=model
Authorization: Bearer <token>
→ data.biz_data.settings.model_configs.value[]: [{model_type, enabled, think_feature, search_feature,
   input_character_limit, ...}]
```

V4 family `input_character_limit` ≈ 2,621,440 chars ≈ 1M tokens context. Source: [Fly143 `_discover_models()`](https://raw.githubusercontent.com/Fly143/deepseek-free-api/main/proxy.py).

### 3.3 Related endpoints (same envelope, same auth; PoW required where noted)

| Endpoint | Method | PoW? | Notes |
|---|---|---|---|
| `/api/v0/chat/completion` | POST | ✅ `target_path=/api/v0/chat/completion` | main chat |
| `/api/v0/chat/edit_message` | POST | ✅ | body `{chat_session_id, message_id, prompt, search_enabled, thinking_enabled}`; model_type/ref_file_ids inherited from session |
| `/api/v0/chat/stop_stream` | POST | ❌ | body `{chat_session_id, message_id}` — cancel generation |
| `/api/v0/chat/regenerate` / `chat/continue` | POST | ✅ | used by app |
| `/api/v0/chat_session/delete` | POST | ❌ | `{chat_session_id}` |
| `/api/v0/chat_session/update_title` | POST | ❌ | `{chat_session_id, title}` |
| `/api/v0/file/upload_file` | POST multipart | ✅ `target_path=/api/v0/file/upload_file` | field `file`; returns `biz_data.id` |
| `/api/v0/file/fetch_files?file_ids=…` | GET | ❌ | poll `files[].status` PENDING→PARSING→SUCCESS |
| `/api/v0/users/current` | GET | ❌ | token validation/exchange |
| `/api/v0/users/feature_quota` | GET | ❌ | `biz_data.thinking.{quota, used}` — **DeepThink daily quota** |
| `/api/v0/users/login` | POST | ❌ | password login |

---

## 4. Streaming response (SSE) format

`Content-Type: text/event-stream`. The stream mixes named events (`event:` lines) and raw `data:` JSON deltas.

### 4.1 Named events

| Event | Payload | Meaning |
|---|---|---|
| `ready` | `{"request_message_id":1,"response_message_id":2,"model_type":"expert"}` | Stream ready; **grab `response_message_id`** for the next turn's `parent_message_id` |
| `update_session` | `{"updated_at":1775386361.526}` | session heartbeat — **not** end-of-stream |
| `title` | `{"content":"…"}` | auto-generated conversation title |
| `close` | `{"click_behavior":"none","auto_resume":false}` | stream closing |
| `hint` | `{"type":"error","content":"Content is too long…","clear_response":true,"finish_reason":"input_exceeds_limit"}` | server error/notice; terminate stream on `type=="error"` |

### 4.2 Content deltas — the `{p, o, v}` patch protocol

This is the heart of the protocol. Every content update is a small JSON object. **`p` (path) and `o` (operator) persist across events** — later events may omit them and mean "same path/op as before".

| Shape | Example | Meaning |
|---|---|---|
| `p` + `v` | `{"p":"response/status","v":"FINISHED"}` | set value at path (default op = SET) |
| `p` + `o:APPEND` + `v` | `{"p":"response/fragments/-1/content","o":"APPEND","v":"，"}` | append string to path value |
| `p` + `o:SET` + `v` | `{"p":"response/fragments/-1/elapsed_secs","o":"SET","v":0.95}` | set value |
| `p` + `o:BATCH` + `v:[…]` | `{"p":"response","o":"BATCH","v":[{"p":"accumulated_token_usage","v":139},{"p":"quasi_status","v":"FINISHED"}]}` | apply each sub-item (sub-paths are prefixed with the parent path) |
| bare `v` | `{"v":"用户"}` | append string to the **previous** path |
| full snapshot | `{"v":{"response":{"message_id":2,"fragments":[{"id":1,"type":"THINK","content":"…","status":"WIP"}]}}}` | initial state dump (first frame) |

Official-style parser (from DeepSeek's own frontend, reproduced in [NIyueeE raw-api-reference.md §4](https://raw.githubusercontent.com/NIyueeE/ds-free-api/main/ds_core/raw-api-reference.md)):

```javascript
class DeltaParser {
    constructor() { this.op = "SET"; this.path = ""; }
    parse(event) {
        let op   = this.op   = event.o ?? this.op;     // persist op
        let path = this.path = event.p ?? this.path;   // persist path
        if (op !== "BATCH") return [{ path, op, value: event.v }];
        let sub = new DeltaParser, out = [];
        for (let item of event.v) for (let s of sub.parse(item)) {
            s.path = (path ? path + "/" : "") + s.path; // prefix child paths
            out.push(s);
        }
        return out;
    }
}
```

Operators: **SET** (replace), **APPEND** (string `+=` / array push), **BATCH** (recursive).

### 4.3 Important stream paths

| Path | Meaning |
|---|---|
| `response/fragments/-1/content` | content of the *last* fragment (main text channel) |
| `response/fragments/-1/elapsed_secs` | THINK fragment duration |
| `response/fragments/-1/status` | `WIP` → `FINISHED` |
| `response/fragments/-{n}/status` | mark a specific fragment done |
| `response/conversation_mode` | `"DEFAULT"` \| `"DEEP_SEARCH"` |
| `response/has_pending_fragment` | true while a background fragment is processing |
| `response/search_status` | `"SEARCHING"` → `"FINISHED"` |
| `response/accumulated_token_usage` | token counter |
| `response/quasi_status` | `"FINISHED"` \| `"INCOMPLETE"` (BATCH end signal) |
| `response/status` | **main terminal state**: `WIP` → `FINISHED` / `INCOMPLETE` |

### 4.4 Fragments — how thinking/content/search are separated

The response is a list of **fragments**, each with a `type`:

```typescript
{ id: number,
  type: "THINK" | "RESPONSE" | "TOOL_SEARCH" | "TOOL_OPEN" | "TIP",
  content: string | null,
  elapsed_secs?: number,        // THINK only
  status?: "WIP" | "FINISHED",
  queries?: [{query}], results?: [{url,title,snippet}],  // TOOL_SEARCH
  style?: "WARNING", hide_on_wip?: boolean,              // TIP
  stage_id: number }
```

- `type == "THINK"` → **thinking/reasoning content** (only when `thinking_enabled`); feed to `reasoning_content`.
- `type == "RESPONSE"` → **actual answer text**; feed to `content`.
- `TOOL_SEARCH`/`TOOL_OPEN` → search queries + result citations (the answer text contains `[citation:N]` markers).
- `TIP` → UI hint ("This content is AI-generated…").

**Two dialects your parser must tolerate:**

1. **New format (current, fragments):** snapshot frame `{"v":{"response":{"fragments":[…]}}}` establishes fragment types; deltas arrive at `{"p":"response/fragments/-1/content","o":"APPEND","v":"…"}`; fragment type is tracked from the snapshot / from `{"p":"response/fragments","o":"APPEND","v":[{type:"RESPONSE",content:"…"}]}` events. Bare `{"v":"…"}` continuations use the last-known fragment type.
2. **Old format:** paths `response/thinking_content` and `response/content` (plus `elapsed_secs`, `status`, etc.) with a "phase" that flips on `{"type":"THINK"}`/`{"type":"RESPONSE"}` mode events (smkttl's parser handles this).

**Terminal marker:** the most reliable end is `{"p":"response/status","v":"FINISHED"}` (or `"INCOMPLETE"` if interrupted). It is usually preceded by a BATCH `quasi_status:"FINISHED"` and followed by `event: update_session`, `event: title`, `event: close`. There is **no** `[DONE]` sentinel in the raw stream — that's only in OpenAI-compat wrappers. Don't hang waiting for one.

**Normal completion sequence** (thinking=off, search=off):

```
event: ready            data: {"request_message_id":1,"response_message_id":2}
event: update_session   data: {"updated_at":…}
data: {"v":{"response":{"message_id":2,"fragments":[{"id":1,"type":"RESPONSE","content":"Hello!","status":"WIP"}]}}}
data: {"p":"response/fragments/-1/content","o":"APPEND","v":" How"}
data: {"v":" are you?"}
data: {"p":"response","o":"BATCH","v":[{"p":"accumulated_token_usage","v":139},{"p":"quasi_status","v":"FINISHED"}]}
data: {"p":"response/status","o":"SET","v":"FINISHED"}
event: update_session   data: {"updated_at":…}
event: title            data: {"content":"Greeting"}
event: close            data: {"click_behavior":"none","auto_resume":false}
```

With thinking=on, an initial `fragments[0].type="THINK"` fragment streams `thinking_content` deltas first, then `elapsed_secs`, then RESPONSE. With search=on you additionally get `TOOL_SEARCH` fragments, `response/search_status`, and `[citation:N]` markers.

Sources: [NIyueeE raw-api-reference.md §4](https://raw.githubusercontent.com/NIyueeE/ds-free-api/main/ds_core/raw-api-reference.md), [Fly143 `_parse_sse()`](https://raw.githubusercontent.com/Fly143/deepseek-free-api/main/proxy.py), [sums001 `_parse_sse()`](https://raw.githubusercontent.com/sums001/Deepseek-API/main/deepseek/client.py), [smkttl `parse_output()`](https://raw.githubusercontent.com/smkttl/deepseek-api/main/DeepSeekAPI/DeepSeekChat/main.py), [deepseek-driver bundle](https://www.npmjs.com/package/deepseek-driver).

> ⚠️ **Variant note**: one 2026 implementation ([Alex01/deepseek-api on HF](https://huggingface.co/spaces/Alex01/deepseek-api/raw/main/src/api/controllers/chat.ts)) parses the *same* endpoint's stream as OpenAI-style `choices[0].delta.{type,content}` with `search_result` type — evidence the backend has served different SSE dialects over time. Build your parser around the `{p,o,v}` + fragments model (which the 6 other implementations share), and treat that as canonical. If you observe `choices`-shaped frames, handle both.

---

## 5. Proof-of-work challenge

This is the one part you **cannot** skip and **cannot** trivially bypass. It is a client-side computational cost gate.

### 5.1 Getting a challenge

```
POST https://chat.deepseek.com/api/v0/chat/create_pow_challenge
Authorization: Bearer <token>
body: {"target_path": "/api/v0/chat/completion"}
→ data.biz_data.challenge = {
    "algorithm":   "DeepSeekHashV1",
    "challenge":   "7ffc9d19b6eed96a6fca68f8ffe30ee61035d4959e4180f187bf85b356016a96",
    "salt":        "3bde54628ea8413fee87",
    "signature":   "ce4678cf7a1290c2a7ac88c4195a5b8497e5fc4b0e8044e804f5a6f3af6fe462",
    "difficulty":  144000,          // ~50–100 ms in WASM, ~5–6 s in pure JS
    "expire_at":   1775380966945,   // ms epoch
    "expire_after": 300000,         // 5-minute validity
    "target_path":  "/api/v0/chat/completion"
  }
```

**There is no `/api/v0/users/refresh_challenge` endpoint** in any implementation I inspected — that name circulates in blog posts/commit messages but the real endpoint is `create_pow_challenge` (the "refresh" in that context refers to refreshing the *token* via `users/current`). Do not chase it.

### 5.2 Solving it (the official WASM)

The algorithm `DeepSeekHashV1` is shipped as the **official WASM module the website itself runs**: `sha3_wasm_bg.wasm` (~26 KB), downloadable from DeepSeek's static CDN:

```
GET https://fe-static.deepseek.com/chat/static/sha3_wasm_bg.<hash>.wasm
```
(the `<hash>` changes on deploy; the repos pin e.g. `7b9ca65ddd`. Make the URL configurable.)

Call the export (wasm-bindgen ABI — the exact wasm-bindgen JS glue is what the browser runs):

```
wasm_solve(retptr, challenge_ptr, challenge_len, prefix_ptr, prefix_len, difficulty /* f64 */)
```
where `prefix = `${salt}_${expire_at}_``. Allocate via `__wbindgen_export_0` (malloc) — the string must be written as UTF-8 into wasm memory; reserve 16 bytes on the shadow stack via `__wbindgen_add_to_stack_pointer(-16)`; after the call read `i32 @ retptr` (status: 0 = fail) and `f64 @ retptr+8` (the answer); restore the stack pointer (`+16`). Answer = `Math.floor(value)`.

Reference implementations of this exact glue:
- Node: [OmniRoute `deepseek-pow.ts`](https://raw.githubusercontent.com/diegosouzapw/OmniRoute/main/open-sse/lib/deepseek-pow.ts), [Fly143 `pow_solver.js`](https://raw.githubusercontent.com/Fly143/deepseek-free-api/main/pow_solver.js), [springmusk026 `PowService.js`](https://raw.githubusercontent.com/springmusk026/DeepSeek-Chat-API-Client/main/src/services/PowService.js)
- Python: [sums001 `deepseek/pow.py`](https://raw.githubusercontent.com/sums001/Deepseek-API/main/deepseek/pow.py), [somediverse `dsk/pow.py`](https://raw.githubusercontent.com/somediverse/DeepSeekAPI.free/main/dsk/pow.py), [NIyueeE `accounts/pow.rs`](https://raw.githubusercontent.com/NIyueeE/ds-free-api/main/ds_core/src/accounts/pow.rs) (Rust, with dynamic-export probing so wasm changes don't break it)

### 5.3 The `x-ds-pow-response` header value

Base64 (standard alphabet) of compact JSON — exactly these six fields:

```json
{"algorithm":"DeepSeekHashV1","challenge":"<challenge>","salt":"<salt>",
 "answer":<int>,"signature":"<signature>","target_path":"/api/v0/chat/completion"}
```

(One client, springmusk026, also includes `difficulty` — tolerated. The six-field form is what sums001/NIyueeE/somediverse/Fly143/Alex01 all produce.)

### 5.4 Bypass / pure-JS feasibility

- **No bypass.** The header is server-verified (bad/absent → request rejected, and the challenge expires in 5 minutes, so solve fresh right before each completion).
- **Pure-JS fallback is possible but slow**: OmniRoute's `deepseek-pow-solver.cjs` brute-forces `nonce` from `0` to `difficulty`, hashing `prefix + nonce` with a SHA3-256 (Keccak, rate 1600−256, domain pad `0x06` — i.e. `js-sha3` / `sha3` npm) and comparing to the `challenge` hex; ~5–6 s at difficulty 144000 vs ~50–100 ms via WASM. Use the WASM; keep the JS fallback for resilience.
- **npm packages you can depend on:**
  - [`@rezaparsian/deepseek-pow-solver`](https://www.npmjs.com/package/@rezaparsian/deepseek-pow-solver) — "Solves DeepSeekHashV1 PoW challenges using WebAssembly", zero deps, `main: pow-solver.js` (repo: RezaParsian/DeepseekPowsolver).
  - [`deepseek-driver`](https://www.npmjs.com/package/deepseek-driver) — browser-side TS SDK with the WASM bundled (`dist/sha3_wasm_bg.wasm`) plus full session/SSE code.
  - `eventsource-parser` — standard SSE splitting (used by Alex01).
  - Simplest robust path: **vendor the official `sha3_wasm_bg.wasm`** (it's Apache-free, 26 KB, bundled in several of the repos above) and ship the ~60-line wasm glue.

---

## 6. Reference implementations (canonical files to fetch)

All fetched and verified during this research. raw URLs are fetchable with curl:

**A. `NIyueeE/ds-free-api` (Rust) — the best written protocol documentation. Start here.**
- `https://raw.githubusercontent.com/NIyueeE/ds-free-api/main/ds_core/raw-api-reference.md` — complete endpoint-by-endpoint reference (login, session, PoW, completion, SSE paths, fragments, edit/stop/delete/title/upload/fetch, WAF notes)
- `https://raw.githubusercontent.com/NIyueeE/ds-free-api/main/ds_core/src/chat/request.rs`
- `https://raw.githubusercontent.com/NIyueeE/ds-free-api/main/ds_core/src/chat/response.rs`
- `https://raw.githubusercontent.com/NIyueeE/ds-free-api/main/ds_core/src/accounts/pow.rs`

**B. `smkttl/deepseek-api` (Python) — compact end-to-end, including SSE parser.**
- `https://raw.githubusercontent.com/smkttl/deepseek-api/main/DeepSeekAPI/DeepSeekChat/main.py`
- `https://raw.githubusercontent.com/smkttl/deepseek-api/main/README.md` (auth: ds_session_id cookie + bearer)

**C. `springmusk026/DeepSeek-Chat-API-Client` (Node.js) — the exact Node shape you're building.**
- `https://raw.githubusercontent.com/springmusk026/DeepSeek-Chat-API-Client/main/src/client/DeepseekClient.js`
- `https://raw.githubusercontent.com/springmusk026/DeepSeek-Chat-API-Client/main/src/client/ChatSession.js`
- `https://raw.githubusercontent.com/springmusk026/DeepSeek-Chat-API-Client/main/src/services/PowService.js`
- `https://raw.githubusercontent.com/springmusk026/DeepSeek-Chat-API-Client/main/src/config/constants.js` (endpoints, model, WASM config)
- `https://raw.githubusercontent.com/springmusk026/DeepSeek-Chat-API-Client/main/src/config/headers.js`
- `https://raw.githubusercontent.com/springmusk026/DeepSeek-Chat-API-Client/main/wasm/sha3_wasm_bg.7b9ca65ddd.wasm`
- `https://raw.githubusercontent.com/springmusk026/DeepSeek-Chat-API-Client/main/README.md` (token capture instructions)

**D. `sums001/Deepseek-API` (Python, current — V4-era headers, Playwright auth).**
- `https://raw.githubusercontent.com/sums001/Deepseek-API/main/deepseek/client.py`
- `https://raw.githubusercontent.com/sums001/Deepseek-API/main/deepseek/auth.py`
- `https://raw.githubusercontent.com/sums001/Deepseek-API/main/deepseek/pow.py`
- `https://raw.githubusercontent.com/sums001/Deepseek-API/main/deepseek/sha3_wasm_bg.wasm`

**E. `Fly143/deepseek-free-api` (Python/FastAPI, actively maintained; OpenAI+Anthropic+Responses compat, tool-calling, vision, model discovery, multi-account).**
- `https://raw.githubusercontent.com/Fly143/deepseek-free-api/main/proxy.py` (4,600+ lines; login, PoW, SSE, tool sieve)
- `https://raw.githubusercontent.com/Fly143/deepseek-free-api/main/pow_native.py`
- `https://raw.githubusercontent.com/Fly143/deepseek-free-api/main/pow_solver.js`
- `https://raw.githubusercontent.com/Fly143/deepseek-free-api/main/sha3_wasm_bg.wasm`
- `https://raw.githubusercontent.com/Fly143/deepseek-free-api/main/README_EN.md` (operational warnings — read the ban warnings)

**F. `somediverse/DeepSeekAPI.free` (Python, curl_cffi).**
- `https://raw.githubusercontent.com/somediverse/DeepSeekAPI.free/main/dsk/pow.py`
- `https://raw.githubusercontent.com/somediverse/DeepSeekAPI.free/main/dsk/api.py`
- `https://raw.githubusercontent.com/somediverse/DeepSeekAPI.free/main/dsk/wasm/sha3_wasm_bg.7b9ca65ddd.wasm`

**G. `diegosouzapw/OmniRoute` (TypeScript, very actively maintained; the cleanest current Node/TS implementation).**
- `https://raw.githubusercontent.com/diegosouzapw/OmniRoute/main/open-sse/executors/deepseek-web.ts` (userToken → users/current → session → PoW → completion; 401 handling)
- `https://raw.githubusercontent.com/diegosouzapw/OmniRoute/main/open-sse/config/providers/registry/deepseek/web/index.ts` (model ids)
- `https://raw.githubusercontent.com/diegosouzapw/OmniRoute/main/open-sse/lib/deepseek-pow.ts` (WASM solver + JS fallback)

**H. `Alex01/deepseek-api` (TypeScript on HuggingFace Spaces).**
- `https://huggingface.co/spaces/Alex01/deepseek-api/raw/main/src/api/controllers/chat.ts` (token cache, thinking-quota check, SSE transform)

**npm packages:**
- `deepseek-driver` — https://www.npmjs.com/package/deepseek-driver (browser TS SDK; bundled WASM; auto token discovery; SSE AsyncIterator)
- `@rezaparsian/deepseek-pow-solver` — https://www.npmjs.com/package/@rezaparsian/deepseek-pow-solver (PoW solver, WASM)
- `ds-web-ui` — https://www.npmjs.com/package/ds-web-ui ⚠️ **NOT what you want**: this is the *DeepSeek Harness web chat UI* (github.com/xing-shuyin/ds-web-ui) — it runs the DSH stdio JSON-RPC runtime and requires a **paid `DEEPSEEK_API_KEY`**. It contains zero chat.deepseek.com protocol code. Don't use it as a protocol reference (ironically it *is* the DSH frontend, so if you're embedding into DSH's UI, that's the UI layer, not the wire layer).

---

## 7. Gotchas (operational reality, 2025)

1. **Concurrency / bans (the big one).** DeepSeek actively detects scripted access. Fly143's README warns: **do not exceed ~2 concurrent requests per account**; clicking "Test Connection" in clients like Chatbox/RikkaHub (which fires extra requests) can get the account **banned for ~1 day**. Recommended: multi-account round-robin (≥3 accounts). OmniRoute/Alex01 similarly treat 429 + repeated failures as "switch account" signals.
2. **Region restrictions / WAF.** DeepSeek's CloudFront + AWS WAF blocks some regions (US IPs are known-blocked): `HTTP 202` with header `x-amzn-waf-action` (or an HTML "Just a moment" challenge page) means WAF blocked you — use a non-US proxy. TLS fingerprinting matters for pure-HTTP clients: Fly143/Alex01 use `curl_cffi` with Chrome impersonation (`impersonate="chrome120"`) or BoringSSL Chrome-fingerprint emulation; plain Node `fetch`/undici generally passes, but be ready to add `impersonate`-style TLS if you see WAF blocks (a real `User-Agent` + `Origin`/`Referer` is the first line of defense).
3. **Token expiry.** The `userToken` decays (sums001 refreshes it after 6 h; OmniRoute re-validates via `users/current` hourly; Fly143 re-logs-in with saved credentials on 401). Handle `401`/`code 40003` by re-acquiring the token. Access token ≠ permanent.
4. **DeepThink quota.** `thinking_enabled` consumes a **daily free quota** — check `GET /api/v0/users/feature_quota` → `biz_data.thinking.{quota,used}` and surface "quota exhausted" to users (Alex01 does this).
5. **Session hygiene.** Sessions live 3 days; a reused session can go stale if the user deletes the chat in the web UI — on completion failure with a reused session, create a fresh one and retry once (OmniRoute #2942 behavior). Create-per-request avoids the whole class of bugs.
6. **PoW freshness.** Challenges expire in 5 min — solve immediately before each completion. Never cache a PoW answer across messages.
7. **ToS / legality.** This is an undocumented, unofficial API against DeepSeek's terms of service; accounts, not keys, are the resource, and bans are the enforcement. Ship with a clear disclaimer, rate limiting, and account-pooling to reduce per-account load. Projects like smkttl's are AGPL-3.0 (check licenses if you copy code); Fly143's is MIT.
8. **SSE dialect drift.** The `{p,o,v}`/fragments format is stable across 6 implementations, but the backend has shipped at least one OpenAI-ish dialect (Alex01). Implement a tolerant parser: collect fragment type from snapshots/`response/fragments` APPEND events, treat `-1/content` appends as the active channel, and also accept `response/content` + `response/thinking_content` (old) and `choices[0].delta.*` (variant) shapes. Never hang on `[DONE]` — the raw stream ends on `response/status == FINISHED` + `event: close`.

---

## 8. Minimal Node adapter outline (recommended architecture)

```
getToken()          — read userToken (env/config), unwrap {"value":…}; optionally users/current exchange
createSession()     — POST chat_session/create → chat_session.id (cache per conversation)
solvePow(path)      — POST create_pow_challenge → wasm_solve → base64 header (vendor sha3_wasm_bg.wasm;
                      fallback: pure-JS keccak nonce search)
complete(prompt, {model_type, thinking, search, sessionId, parentMessageId})
                    — POST chat/completion with x-ds-pow-response; parse SSE via DeltaParser
                      + fragment-type tracking → {content, reasoning_content, citations, message_id}
mapModel(id)        — deepseek-v4-pro→{expert,false,false}; *-think→thinking; *-search→search;
                      deepseek-chat/reasoner aliases; else /api/v0/client/settings discovery
stream()            — translate to OpenAI SSE chunks (role delta → content deltas → reasoning_content →
                      finish_reason stop → data: [DONE])
retry/rotate        — 401/40003 → re-auth; 429/ban → rotate account; per-account concurrency ≤ 2
```

The most direct template for a Node adapter is **springmusk026/DeepSeek-Chat-API-Client** (end-to-end Node, small) combined with **OmniRoute's** `deepseek-web.ts` + `deepseek-pow.ts` (current auth/refresh + WASM glue + JS fallback), and **NIyueeE's** raw-api-reference.md as the field-level spec.
