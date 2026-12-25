---
name: python-postgres
description: >-
  Python PostgreSQL transactions and retry safety. Use when using psycopg 3,
  asyncpg, SQLAlchemy 2.0, Alembic, PgBouncer pooling, tenant RLS, or
  CommitUnknown.
license: MIT OR Apache-2.0
---

# PostgreSQL transactions, RLS & retry safety

Before changing queries, ORM models, or schema, identify the actual resolved driver (`psycopg` 3, `asyncpg`, or SQLAlchemy 2.0 wrapping one of them), connection-pooler mode, deployed database role, and transaction owner. Inspect generated migrations before applying them.

## Branch references

Open only the branch you are touching:

| When deciding | Read |
| --- | --- |
| Tenant RLS (`set_config`), PgBouncer prepared statements, SQLAlchemy `AsyncSession` concurrency & `raiseload`, pool starvation | [references/rls-pooling.md](references/rls-pooling.md) |
| Operation IDs, cache fencing, confirmed abort retries (`40001`/`40P01`) vs `CommitUnknown` and cancelled `await commit()` | [references/commit-retries.md](references/commit-retries.md) |
| Rolling expand-contract DDL, Alembic `autocommit_block`, `NOT VALID` constraints, concurrent indexes, `server_default` vs `default`, RLS policies | [references/migrations.md](references/migrations.md) |

## Done when

Constraints, replay, rollback, tenant isolation, and connection-pool reuse are verified on real PostgreSQL and the deployed pooler (or explicitly recorded as pending when unavailable).
