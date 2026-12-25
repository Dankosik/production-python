---
name: python-http-api
description: >-
  Python ASGI/WSGI HTTP contracts (FastAPI, Starlette, Litestar, httpx). Use
  when building or auditing mounted routes, auth precedence, strict Pydantic
  validation, Idempotency-Key, SSE/streaming, or HTTP clients.
license: MIT OR Apache-2.0
---

# HTTP APIs, ASGI precedence & streaming

Test and reason through the **actual mounted ASGI or WSGI application** (`httpx.AsyncClient(transport=ASGITransport(app=app))`, `TestClient`, or local loopback `uvicorn` for streaming/disconnects)—never by calling endpoint functions directly, which bypasses middleware ordering, routing `404`/`405`, auth precedence, exception handlers, and lifespan.

## Branch references

Open only the branch you are touching:

| When deciding | Read |
| --- | --- |
| Pure ASGI middleware, `def` vs `async def` handlers, `401`/`403`/`404`/`405` precedence, sanitized RFC 9457 (no `422` `input` echo) | [references/auth-errors.md](references/auth-errors.md) |
| Request body byte limits, strict Pydantic/`msgspec` decoding, tri-state `PATCH`, `Idempotency-Key`, RFC 9110 preconditions | [references/validation-idempotency.md](references/validation-idempotency.md) |
| SSE/streaming disconnect, `yield` dependency teardown, `BackgroundTasks` non-durability, `httpx` lifespan client reuse, OpenAPI | [references/streaming-client.md](references/streaming-client.md) |

For trust-boundary auth/SSRF rules call the Skill tool with `python-security`; for transactional replay ownership call the Skill tool with `python-postgres`.

## Done when

Mounted-app tests (and loopback tests for streaming/disconnects) verify response status, headers, auth precedence, sanitized Problem Details, and OpenAPI parity against the client contract.
