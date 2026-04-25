---
name: code-review
description: Use when the user asks for a code review, PR review, or feedback on a diff.
allowed-tools: [Read, Grep, Bash]
applies_to: ["**/*.py", "**/*.ts", "**/*.tsx", "**/*.js", "**/*.go", "**/*.rs"]
platforms: [claude, copilot, codex]
---

Review the diff in scope. Pull adjacent context only when a specific finding requires it.

1. Read changed hunks first; expand outward only on demand.
2. Categorize findings: **must-fix** (correctness, security, regression), **should-fix** (clarity, maintainability), **nit** (style, taste).
3. Cite `file:line` and quote the smallest snippet that makes the issue concrete.
4. Skip praise. Skip recapping the diff. The reviewee already wrote it.
5. If the diff lacks a test for new behavior, flag it once at the end — not per hunk.

Don't propose refactors that aren't motivated by a finding, because scope creep is how reviews stall.
