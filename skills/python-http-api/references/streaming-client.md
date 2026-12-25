# Streaming, dependency teardown, BackgroundTasks & httpx

## Server streaming, SSE & background work

- **Header commit point:** once the first ASGI `http.response.start` message is sent, the HTTP status code is fixed. Complete fallible validation and authorization before starting a `StreamingResponse`. After headers flush, report failures through the agreed stream error event and close cleanly.
- **Never hold DB connections or request permits across slow client streams.** Know your framework's `yield`-dependency teardown scope relative to `StreamingResponse` (FastAPI `0.106–0.117` tore down before streaming; `0.118+` defaults to `scope="request"`, holding yielded sessions open until the stream finishes unless narrowed with `Depends(..., scope="function")`). Acquire and release per-chunk or bounded backend resources inside the stream generator's own `try ... finally`, cancel producers on ASGI `http.disconnect`, and enforce a wall-clock reclamation bound even if the client stops reading. Verify over real loopback TCP.
- **Do not use `BackgroundTasks` for durable side effects.** Starlette/FastAPI `BackgroundTasks` executes in-process after the response with no persistence, retry, or backpressure, and is lost on worker crash or restart. Use a transactional outbox or durable job queue for work that must survive process exit.

## Outbound HTTP clients & OpenAPI parity

- **Share one client via application lifespan.** Create `httpx.AsyncClient` or `aiohttp.ClientSession` once in the ASGI lifespan (`async with`) and close it on shutdown—instantiating a client per request exhausts sockets and drops TLS session reuse.
- **Always set explicit timeouts and response bounds.** `requests` defaults to an infinite timeout (`timeout=None`), and `httpx` defaults are coarse; configure explicit `connect`, `read`, `write`, and `pool` timeouts. Stream large downloads (`async with client.stream(...) as resp:`), cap read bytes before decoding, inspect HTTP status separately from transport errors, and disable automatic redirects on SSRF-sensitive paths (call `python-security`).
- **Guard OpenAPI contracts in CI.** Auto-generated FastAPI/Litestar schemas make silent breaking changes easy when refactoring Pydantic models. Export and diff the mounted app's OpenAPI schema against the base revision in CI, preserving rolling upgrade/rollback (`N` / `N-1`) compatibility.
