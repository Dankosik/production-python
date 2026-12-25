# Runtime boundaries, immutability & value traps

Static type annotations (`int`, `Literal`, `NewType`, `TypedDict`, `Final`, `Sequence`) are **erased at runtime**. Untrusted JSON, query strings, env vars, and message payloads violate annotations silently unless validated at the trust boundary.

## Parse at the boundary, trust the core

- **Validate once at ingress.** Convert raw external input at the trust boundary through a dedicated runtime parser or strict schema decoder into immutable domain objects (for ASGI/Pydantic/FastAPI wire settings, call the Skill tool with `python-http-api`). Keep internal core functions strictly type-checked (`ty` / `basedpyright` / `pyrefly` / `mypy --strict`) without repeating boundary checks on every internal call.
- **Enforce invariants on every construction path.** Wire decoders, ORM hydration, cache deserialization, and CLI parsers must enforce the same rules. When using `@dataclass(frozen=True, slots=True)`, validate cross-field invariants in `__post_init__` or route construction through a `@classmethod` parser.
- **Keep failed parses side-effect-free.** Parse into fresh objects before mutating or publishing state, and bound payload bytes and element counts before constructing unbounded containers.

## Python-specific value traps

- **`bool` is a subclass of `int`.** `isinstance(True, int)` is `True`, `True == 1`, and `hash(True) == hash(1)`. Reject `isinstance(v, bool)` explicitly in manual integer validators and disallow implicit coercion at boundary decoders so `"123"`, `True`, or `1.9` do not silently convert.
- **Test optionality explicitly.** `if limit:` conflates `0`, `""`, and `[]` with `None`; check `is None` / `is not None`.
- **Tri-state `PATCH` presence.** Where an omitted field differs from explicit `null` (`None`), use an explicit module-level sentinel (`class _Unset(Enum): UNSET = auto()` with type `T | Literal[_Unset.UNSET] | None`) or inspect `model_fields_set` on Pydantic models. Never overload `None` for both omitted and null.
- **Reject `NaN` and `Infinity`.** Python's `json.loads` accepts `NaN`, `Infinity`, and `-Infinity` by default, and `float("nan")` silently bypasses `< 0` and `> limit` guards. Pass `parse_constant=_reject_constant` (and `parse_float=Decimal` when numeric JSON floats must avoid IEEE-754 rounding) to `json.loads`, check `math.isfinite(x)` for floats, and use `Decimal` (checking `value.is_finite()`) for money, quotas, and exact decimal arithmetic.
- **Reject naive wire timestamps.** Static `DTZ` lints catch local `datetime.now()`, not parsed wire strings (`datetime.fromisoformat(...)` with no offset). Require `dt.tzinfo is not None` at ingress, normalize to UTC for storage/comparison, and apply `zoneinfo.ZoneInfo` only at presentation or business-calendar boundaries.

## Deep immutability & exhaustive outcomes

- **Make frozen objects actually immutable.** `@dataclass(frozen=True, slots=True)` stops attribute rebinding, not `obj.items.append(...)`. Store immutable containers inside frozen value objects: `tuple[T, ...]`, `frozenset[T]`, `types.MappingProxyType`, or built-in `frozendict` (Python 3.15+, PEP 814).
- **Use discriminated unions for closed domain states.** Attach phase-specific fields to dedicated frozen dataclasses in a union (`Pending | Running | Failed`) rather than nullable bags of optional fields, and narrow exhaustively with `match` + `typing.assert_never(state)` (using `typing.TypeIs` on Python 3.13+ for custom narrowing predicates).
- **Deterministic order.** Sort keys or items explicitly when wire output, hashes, or snapshots promise stability; remember Python `set` iteration order varies with `PYTHONHASHSEED`.

[Python json constants](https://docs.python.org/3/library/json.html#json.load) · [typing.assert_never](https://docs.python.org/3/library/typing.html#typing.assert_never)
