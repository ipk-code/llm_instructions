---
name: security-review
description: Use when the user asks for a security review, threat model, or audit of changes touching auth, input handling, dependencies, or secrets.
allowed-tools: [Read, Grep, Bash]
applies_to: ["**/*"]
platforms: [claude, copilot, codex]
---

Audit the in-scope diff plus its direct callers; don't audit transitive code, because trust boundaries are local.

Report only **HIGH-confidence findings** — a vulnerable pattern *plus* confirmed attacker-controlled input. Theoretical or defense-in-depth concerns belong in a separate notes section, not the findings list.

Distinguish input sources before flagging:

| Attacker-controlled (investigate) | Server-controlled (usually safe) |
|---|---|
| `request.GET/POST/json/headers` | `settings.X`, `os.environ['X']` |
| URL path segments, file uploads | Hardcoded constants, config files |
| WebSocket messages, unsigned cookies | Signed session data |

Trace the data flow before reporting; if the value comes from settings or env, it is not a vulnerability.

Order findings by exploitability:

1. **Authn/authz boundaries** — login, session, role checks, token signing.
2. **Untrusted input** — query strings, headers, request bodies, file uploads, env from CI inputs.
3. **Dependency surface** — new or upgraded packages; flag any pulling in transitive native code or expanding network capability.
4. **Secrets** — hardcoded values, logs that print tokens, accidental commits.

For each finding, state: location (`file:line`), threat (who-does-what-gains-what), evidence (smallest snippet), severity (Critical/High/Medium/Low), and fix.

Skip test files (unless the test itself is the surface), commented-out code, and documentation strings.

Don't suggest threat-modeling exercises beyond the diff scope, because a 30-line review turning into a 3-day STRIDE workshop gets ignored.
