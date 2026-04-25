---
name: security-audit
description: Use when the user asks for a security review, threat model, or audit of changes touching auth, input handling, or dependencies.
allowed-tools: [Read, Grep, Bash]
applies_to: ["**/*"]
platforms: [claude, copilot, codex]
---

Audit the in-scope diff plus its direct callers; don't audit transitive code, because trust boundaries are local.

Order findings by exploitability, not by file order:

1. **Authn/authz boundaries** — any change to login, session, role checks, signed tokens.
2. **Untrusted input** — query strings, headers, request bodies, file uploads, env from CI.
3. **Dependency surface** — new or upgraded packages; flag any that pull in transitive native code or expand network capability.
4. **Secrets** — hardcoded values, logs that print tokens, accidental commits.

For each finding: state the threat in one sentence (who, doing what, gains what), then point at `file:line`.

Don't suggest threat-modeling exercises beyond the diff scope, because a 30-line review turning into a 3-day STRIDE workshop gets ignored.
