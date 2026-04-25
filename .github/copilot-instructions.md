# Project rules

- Run tests locally before opening a PR; CI is not a substitute.
- Conventional Commits required (`feat:`, `fix:`, `chore:`, …).
- Edit existing files when possible — new files need justification.
- Treat secrets as if they were public; never commit `.env*`.
- Prefer targeted paths over directory walks; tool output is the largest hidden token cost.

# See also (lazy-loaded)

- `commit-workflow` skill — required gate before every commit (tests, review, docs, message)
- `code-review` skill — invoke for PR / diff feedback
- `security-review` skill — invoke before merging changes to auth, deps, or input handling
