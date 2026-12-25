# Identity, JWT profiles & constant-time secrets

- Separate [JWT profiles](https://www.rfc-editor.org/rfc/rfc8725#section-3.12) by purpose (user sessions, service-to-service, webhooks, refresh) to prevent token confusion.
- Pin explicit `algorithms` (rejecting `none` and symmetric/asymmetric `HS*`/`RS*` confusion), `iss`, `aud`, `typ`, key provenance, `exp`, clock skew, and JWKS refresh policy in `PyJWT` / `joserfc` / `authlib`. In `PyJWT`, pass `options={"require": ["exp", ...]}` (a fresh dict per call) because `jwt.decode` validates `exp` only when present. Never disable signature or TLS verification (`verify=True`).
- Generate tokens, nonces, and reset codes with `secrets` (never `random`), and compare API keys, MACs, and webhook signatures with `hmac.compare_digest` (never `==`).
- Consume verified claims only, and add a negative test proving a valid token from one profile cannot confer authority on another.
