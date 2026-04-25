---
name: code-review
description: Use when the user asks for a code review, PR review, or feedback on a diff.
allowed-tools: [Read, Grep, Bash]
applies_to: ["**/*.py", "**/*.ts", "**/*.tsx", "**/*.js", "**/*.go", "**/*.rs"]
platforms: [claude, copilot, codex]
---

Review the diff in scope. Pull adjacent context only when a specific finding requires it.

1. Read changed hunks first; expand outward only on demand.
2. Categorize findings: **must-fix** (correctness, security, regression, breaking compat), **should-fix** (clarity, maintainability, missing test for new behavior), **nit** (style, taste).
3. Cite `file:line` and quote the smallest snippet that makes the issue concrete.
4. Skip praise. Skip recapping the diff. The reviewee already wrote it.
5. Watch for: unbounded loops over user data, N+1 queries, missing dependency arrays in hooks, unparameterized SQL, broken backwards compatibility, secrets in code or logs.
6. Phrase uncertain findings as questions ("Have you considered…?") rather than assertions.

Approve when only must-fix findings are clean — the goal is risk reduction, not perfection. Don't block on nits, because nit-blocking trains authors to pad PRs with cosmetic noise to clear future reviews.

Don't propose refactors that aren't motivated by a finding, because scope creep is how reviews stall.
