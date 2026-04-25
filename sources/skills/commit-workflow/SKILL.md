---
name: commit-workflow
description: Use when the user is about to commit code changes. Enforces the test-write, test-pass, review, document, commit gate.
allowed-tools: [Bash, Read, Edit, Grep]
applies_to: ["**/*"]
platforms: [claude, copilot, codex]
---

Every code change goes through five gates in order. Skipping any one of them invalidates the others.

**1. Tests cover the change.** Add unit tests for new branchy logic and integration tests for new seams (component → component, route → DB, queue → worker). See the `testing` skill for level selection. A change with no test for its new behavior is incomplete; do not advance to gate 2 without one, because untested code is the main source of regressions.

**2. Tests pass.** Run the project's test suite (`make test`, `pytest`, `npm test`, …) and any static lint pass. All errors must be fixed before gate 3, because a failing suite at commit time tells the next reader nothing about whether their change broke something or yours did.

**3. Code review and security review.** Invoke the `code-review` skill for risk assessment (must-fix / should-fix / nit). Invoke the `security-review` skill if the change touches auth, input handling, dependencies, or secrets. Resolve every must-fix finding before gate 4.

**4. Documentation reflects the change.** Update the README, in-repo docs, and any user-facing reference. See the `documentation` skill for the product-doc style: scope, audience, reader test. A commit that ships a new feature without doc updates is incomplete, because the next user has no way to discover or use it.

**5. Commit per logical change.** One commit per independently-reviewable concern. Use the `git-commit` skill for message format (Conventional Commits, AI co-author trailer). The body must answer *what* and *why*; the diff already shows *how*.

If a single change cannot pass all five gates within the current branch, split it: land the testable part now, file an issue for the rest.

Don't bypass gates with `--no-verify`, because hooks exist to catch the failure modes humans miss; if a hook fails, fix the underlying issue.
