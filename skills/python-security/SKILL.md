---
name: python-security
description: >-
  Fail-closed Python trust boundaries. Use when handling tenant auth, JWT
  profiles, outbound SSRF, deserialization, paths/archives/subprocesses, or
  secret redaction.
license: MIT OR Apache-2.0
---

# Trust boundaries, auth, SSRF & redaction

Every protected operation authorizes **(subject, tenant, object, action)** through one positive **fail-closed** rule, reapplied on replays, exports, and recovery paths (preventing IDOR and cross-tenant leaks). Absent, ambiguous, expired, or undecodable credentials—and any raw request field or unchecked `request.state` attribute—deny access.

Rely on `lints/ruff.toml` (`S` rules and `TID251` banned APIs) to block deterministic footguns (`pickle`, `yaml.load`, `eval`, `subprocess(..., shell=True)`), and uphold the runtime trust invariants below:

## Branch references

Open only the branch you are touching:

| When deciding | Read |
| --- | --- |
| Identity, JWT profile separation (RFC 8725), `secrets`, `hmac.compare_digest` | [references/jwt.md](references/jwt.md) |
| Outbound HTTP, SSRF, `ipaddress.ipv4_mapped`, DNS rebinding, redirects, proxies | [references/ssrf.md](references/ssrf.md) |
| Unsafe deserialization (`pickle`/YAML/XML/SSTI), SQL/t-strings, `Path` root trap, `tarfile`/`zipfile` bombs, `O_NOFOLLOW`, `subprocess` `--` | [references/local-effects.md](references/local-effects.md) |
| Secret redaction (`__repr__`, `SecretStr`, `__context__`, `422` `input` echo, tracebacks, `structlog`) | [references/redaction.md](references/redaction.md) |

## Done when

Negative authorization cases, cross-tenant denials, and redaction canary tests pass with **verified test events** (call the Skill tool with `python-testing`).
