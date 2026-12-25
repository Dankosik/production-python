---
name: python-dependencies
description: >-
  Python environments, pyproject.toml, uv.lock, and stdlib replacements. Use when
  choosing or upgrading packages, auditing wheels/C-extensions, or aligning
  requires-python and toolchains.
license: MIT OR Apache-2.0
---

# Python dependencies, lockfiles & toolchain resolution

Before adding a package, verify what is missing from the Python standard library, the existing owner, or already-resolved dependencies; use supported library options before writing an adapter.

## Prefer stdlib within `requires-python`

| Stdlib facility | Replaces |
| --- | --- |
| `tomllib` (3.11+) | `tomli` |
| `zoneinfo` (3.9+) | `pytz` |
| `asyncio.TaskGroup` / `asyncio.timeout` (3.11+) | `async_timeout` / ad-hoc gather wrappers |
| `enum.StrEnum`, `typing.Self`, `typing.override` (3.11–3.12+) | custom string enums / `typing_extensions` (on 3.12+) |
| `compression.zstd` (3.14+, PEP 784) | `zstandard` (when minimum Python >= 3.14) |
| `frozendict` (3.15+, PEP 814) | third-party immutable mapping packages (on 3.15+) |

## Resolve what actually runs

1. Inspect the active interpreter and environment: `python -c "import sys; print(sys.executable, sys.version)"` (and `sys._is_gil_enabled()` on 3.13+), plus `uv tree` or `pip list -v` to confirm editable vs wheel installs and detect shadowed modules.
2. Separate **application** vs **library** constraints:
   - **Services/apps:** declare direct dependencies in `pyproject.toml` (PEP 621) and ship a hashed cross-platform lockfile (`uv.lock`), installing with `--frozen` / `--locked` in CI and containers.
   - **Libraries:** declare honest lower bounds in `pyproject.toml` without speculative upper caps (unless a known breaking major/ABI boundary exists), and test against `--resolution=lowest-direct` in CI.
3. Isolate maintainer tools (`pytest`, `ruff`, `ty`/`mypy`, `mutmut`, codegen) in PEP 735 `[dependency-groups]` so they never enter production runtime trees.

## Audit & align changes

- Align `requires-python`, `.python-version`, `ruff` `target-version`, type-checker `python-version`, CI matrices, and container base images in one reviewed change.
- Audit native wheels (`manylinux`/`musllinux` vs sdist build toolchains), free-threading C-extension support (`Py_MOD_GIL_NOT_USED` where deployed), coupled package families (`pydantic` + `pydantic-core` + `fastapi`, `sqlalchemy` + driver + `alembic`, `opentelemetry-*`), licenses, and advisories (`uv audit` / `pip-audit` / `osv-scanner`). Avoid `pip --extra-index-url` across mixed private/PyPI indexes (dependency confusion); pin package sources explicitly (`[[tool.uv.index]]` + `[tool.uv.sources]`).
- For any vendored or forked dependency, record upstream commit, reviewed version, patch scope, rationale, and removal condition.

## Done when

Report the exact Python interpreter, resolved lockfile diff, commands run under `--frozen`/`--locked` (or `--resolution=lowest-direct` for libraries), advisory check outcomes, and how to restore the prior graph.
