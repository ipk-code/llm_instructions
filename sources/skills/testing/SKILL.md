---
name: testing
description: Use when the user asks to write, review, or fix tests — unit, integration, or end-to-end. Helps decide what to test, at which level, and what to leave out.
allowed-tools: [Read, Grep, Bash]
applies_to: ["**/*test*", "**/tests/**", "**/__tests__/**", "**/*_test.py", "**/*.test.ts", "**/*.spec.ts"]
platforms: [claude, copilot, codex]
---

Pick the right level for each test:

- **Unit** — exercise one function/class with collaborators stubbed. Fast (< 100ms each), no I/O. Use for branchy logic, parsers, validators, calculations.
- **Integration** — exercise the real seam between two or more components: route → handler → DB, queue → worker → side effect. Use a real database/cache/queue and not mocks of those, because mocks pass while production migrations break.
- **End-to-end** — exercise a critical user path through the deployed system. One per critical path; no more.

Test behavior, not implementation. Assert on observable outputs (returned values, persisted records, emitted events) rather than on which internal methods got called.

Skip tests that:
- restate the type system (a typed return signature is enough).
- cover third-party framework code (out of scope).
- duplicate an integration test at the unit level — pick one.

Name each test after the **behavior under test**: `test_refund_fails_when_order_already_refunded`, not `test_refund_handler_2`.

Don't add assertions inside loops without a failure message that identifies the iteration, because "AssertionError at line 42" inside a loop is a debugging trap.

When a test is flaky, fix the root cause or quarantine it with a tracking issue. Don't add `retries=3`, because retries hide real bugs and degrade the signal of every other test in the suite.
