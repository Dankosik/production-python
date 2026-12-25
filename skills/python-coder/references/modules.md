# Modules, Protocols & Pythonic seams

Start at the expression the caller types (`quota.parse(raw)` names the subject via the module; `parse_duration(raw)` disambiguates multiple parse targets). Re-examine module boundaries when callers routinely alias imports or coordinate setup across modules.

## Functions, classes & Protocols

- **Prefer functions and modules over stateless classes.** A class earns its place when it owns an invariant, a resource lifecycle (`__enter__`/`__aenter__`), or cohesive state transitions. Replace single-method classes holding no state with plain functions or `functools.partial`.
- **Accept `Protocol` or `collections.abc`, return concrete types.** At consumer seams, accept the narrowest structural contract (`Sequence[T]`, `Mapping[K, V]`, `Callable`, `Buffer`, or a focused `typing.Protocol`) and return concrete immutable dataclasses or built-in collections. Preserve standard contracts when wrapping streams or iterators.
- **Prefer composition over inheritance.** Avoid multi-level inheritance trees and stateful mixins that create fragile MRO and `super()` coupling. Use `@dataclass(frozen=True, slots=True)` plus small composed collaborators.
- **Avoid metaprogramming at domain seams.** Skip metaclasses, dynamic `__getattr__` dispatch, implicit import-time registries, and monkeypatching where direct functions, explicit registration, or `__init_subclass__` make control flow visible to both maintainers and static type checkers.

## Signatures & keyword-only clarity

- **Disambiguate swappable arguments with `*`.** Put `*` ahead of same-type parameters (for example `def transfer(*, source: AccountId, target: AccountId, amount: Decimal)`) and configuration options so call sites cannot silently transpose arguments.
- **Choose explicit mode representations.** Pair keyword-only `bool` toggles with clear names for genuine binary options, upgrade to a `Literal` or `StrEnum` when modes can grow, or split into separate functions when behavior diverges.
- **Use PEP 695 type parameters (`def first[T](items: Sequence[T]) -> T:`)** on Python 3.12+ for shared generic algorithms with preserved types; use ordinary protocols when only methods matter.

## Package layout, exports & compatibility

- **Use `src/` layout and explicit `__all__`.** Keep installable packages under `src/<pkg>/` so tests run against the installed distribution rather than an accidental working-directory import. Declare public symbols in `__all__` and prefix internal modules/helpers with `_`.
- **Keep `__init__.py` lightweight.** Avoid eager barrel re-exports that import heavy optional or I/O dependencies at startup or force circular imports (use `TYPE_CHECKING` only for type-only references, not to hide cyclic runtime ownership; on Python 3.15+, PEP 810 lazy imports can defer cold submodules cleanly).
- **Document what signatures omit.** State mutability, iterator exhaustion, exception hierarchy, concurrency safety, timezone requirements, units, partial failure progress, and context cleanup in docstrings. Explain *why* a local ordering constraint matters; remove comments that restate code.
- **Preserve caller compatibility.** Treat positional parameter names (without `/`), default values, keyword-only boundaries, exception base classes, and serialized field names as part of the published **caller contract**.

[PEP 544 Protocols](https://peps.python.org/pep-0544/) · [PEP 570 Positional-Only](https://peps.python.org/pep-0570/) · [PEP 695 Type Parameters](https://peps.python.org/pep-0695/)
