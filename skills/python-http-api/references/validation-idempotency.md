# Request bounds, strict validation & idempotency

## Request bounds & strict decoding

- **Enforce body byte limits in ASGI middleware before buffering.** Uvicorn, Starlette, and FastAPI impose no default request body limit—calling `await request.body()` or letting Pydantic parse an unbounded payload invites OOM. Wrap the ASGI `receive` callable to count bytes incrementally (and reject oversized `Content-Length` upfront) with `413 Content Too Large`, accounting for decompression expansion and domain collection limits.
- **Close and tighten wire models accurately.** Default Pydantic ignores unknown fields (`extra="ignore"`), coerces types (`"123"` → `123`, `1` → `True`), and permits `NaN`/`Infinity` (`allow_inf_nan=True` even under `strict=True`). On closed write contracts, set `ConfigDict(extra="forbid", allow_inf_nan=False)` (or `msgspec.Struct(forbid_unknown_fields=True)`). Because FastAPI decodes JSON via `request.json()` and passes a Python `dict` to `validate_python()`, model-wide `strict=True` rejects valid JSON strings for `UUID`, `datetime`, `date`, `Decimal`, and `Enum`—use `model_validate_json(..., strict=True)` on raw bytes, per-field strict primitives (`StrictInt`/`StrictBool`/`Field(strict=True)`), or `Field(strict=False)` on string-encoded wire types. Verify duplicate-key behavior on the active JSON parser.
- **Tri-state `PATCH` presence.** Distinguish omitted fields from explicit `null` using `model.model_fields_set` or an explicit `_UNSET` sentinel—never treat `None` as "not provided" when a field is nullable.

## Idempotency & conditional writes

- **Reauthorize every replay** before touching warm caches or returning cached outcomes.
- **Scope `Idempotency-Key`** to `(tenant, caller, method, route, canonical payload, preconditions)`. Under the [Idempotency-Key profile](https://datatracker.ietf.org/doc/html/draft-ietf-httpapi-idempotency-key-header-07), reject conflicting payload reuse with `422` without mutating state or evicting warm caches, and reject concurrent in-flight duplicates with `409`.
- **Persist only terminal outcomes** (including deterministic failures). Resolve uncertain writes with the transaction owner (call the Skill tool with `python-postgres`).
- **Preconditions:** follow [RFC 9110 precondition precedence](https://www.rfc-editor.org/rfc/rfc9110#section-13.2.1), covering `404` vs `412`, strong `If-Match`, weak `If-None-Match`, ETag lists, and `*`.
