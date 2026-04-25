# llm-instructions

> One source of truth for your LLM instruction sets — write once, render for **Claude Code**, **GitHub Copilot**, and **ChatGPT/Codex**, sync into any downstream project.

This repository lets a team maintain a single, lint-checked, token-budgeted set of project rules and reusable skills, then push them out to every coding-assistant your team uses. Authoring stays in one place; each platform receives its native format automatically.

---

## Table of contents

1. [Overview](#1-overview)
2. [Why this exists](#2-why-this-exists)
3. [Requirements](#3-requirements)
4. [Quick start](#4-quick-start)
5. [Repository structure](#5-repository-structure)
   - [5.1 Built-in skills](#51-built-in-skills)
6. [Authoring guide](#6-authoring-guide)
   - [6.1 Editing the bundle](#61-editing-the-bundle)
   - [6.2 Adding or updating a skill](#62-adding-or-updating-a-skill)
   - [6.3 Editing the ignore list](#63-editing-the-ignore-list)
7. [Validation rules (what the linter enforces)](#7-validation-rules-what-the-linter-enforces)
8. [Token budgets](#8-token-budgets)
9. [Build & sync workflow](#9-build--sync-workflow)
10. [CLI reference](#10-cli-reference)
11. [Continuous integration](#11-continuous-integration)
12. [Development workflow (the commit gate)](#12-development-workflow-the-commit-gate)
13. [Troubleshooting](#13-troubleshooting)
14. [Out of scope](#14-out-of-scope)

---

## 1. Overview

Instruction sets for coding LLMs — the always-loaded "system prompt" that tells the model your project's rules and gives it reusable skills — usually live in three different files, in three different formats:

| Platform | Project rules | Skills |
|---|---|---|
| Claude Code | `CLAUDE.md` | `.claude/skills/<name>/SKILL.md` |
| GitHub Copilot | `.github/copilot-instructions.md` | `.github/instructions/<name>.instructions.md` |
| ChatGPT / Codex | `AGENTS.md` | `.codex/skills/<name>/SKILL.md` |

Maintaining all three by hand produces drift, duplication, and bloat. This repo collapses that into a **single canonical source under `sources/`**, plus a small Python build pipeline that renders platform-specific outputs and syncs them into your project repos.

Two assets are supported in v1:

- **The bundle** — a small (≤ 500 tokens) pointer document loaded on every turn. Becomes `CLAUDE.md` / `AGENTS.md` / `copilot-instructions.md`.
- **Skills** — self-contained, lazy-loaded capabilities (e.g. `commit-workflow`, `code-review`, `security-review`, `git-commit`, `testing`, `documentation`). Authored in the [Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) standard format (`SKILL.md` with YAML frontmatter), which Claude and Codex consume natively; Copilot is auto-translated.

---

## 2. Why this exists

Instruction files cost tokens on **every turn**. A 5,000-token `CLAUDE.md` costs 5,000 tokens before you've typed a word — every message, every session.

This repo's value-add over hand-written instructions is **enforced minimalism**:

- Hard token budgets on the always-loaded bundle (default ≤ 500 tokens, CI fails > 800).
- Progressive-disclosure structure for skills: only the description is paid up-front; the body is loaded on demand.
- Lint rules that block common bloat patterns (broad-scan phrases, unjustified negative rules, oversized example blocks).
- Cross-platform output guarantees the same discipline reaches every assistant your team uses.

Reported hand-discipline savings on focused tasks: **40–70%**. We bake the discipline into the structure so it doesn't drift.

---

## 3. Requirements

| Requirement | Version | Notes |
|---|---|---|
| **Python** | ≥ 3.10 | The build/sync pipeline is in Python. |
| **GNU Make** | any | Optional but recommended; wraps the Python entry points. |
| **pip + venv** | bundled with Python | Required on Debian/Ubuntu (PEP 668). |
| **Git** | any recent | Only needed for committing changes; not required to run the tools. |

The pipeline depends on three Python packages, installed automatically:
- `tiktoken` — token counting with the `cl100k_base` encoding (close enough across vendors)
- `pyyaml` — frontmatter parsing
- `jsonschema` — schema validation

No network access is required after install.

---

## 4. Quick start

```bash
# 1. Clone this repo
git clone <this-repo>
cd llm-instructions

# 2. Create a virtual environment and install the package
python3 -m venv .venv
source .venv/bin/activate
pip install -e .

# 3. Validate, build, and inspect the rendered output
make validate     # schema + lint
make tokens       # show token budget table
make build        # render sources/ -> dist/

# 4. Sync into one of your project repos
make sync TARGET=~/code/your-project PLATFORM=all
```

`make sync` accepts `PLATFORM=claude`, `PLATFORM=copilot`, `PLATFORM=codex`, or `PLATFORM=all`.
If you omit `PLATFORM`, it defaults to `all`.

After step 4, your project repo will have `CLAUDE.md`, `AGENTS.md`, `.claudeignore`, `.github/copilot-instructions.md`, plus matching skill folders for each platform.

---

## 5. Repository structure

Only three things matter day-to-day. Everything else is plumbing.

```
llm-instructions/
├── sources/                  ← YOU EDIT ONLY HERE
│   ├── bundle.md             ← the always-loaded index (≤ 500 tokens)
│   ├── ignore.txt            ← canonical .claudeignore content
│   └── skills/
│       └── <skill-name>/
│           ├── SKILL.md      ← YAML frontmatter + markdown body
│           ├── references/   ← optional: docs the skill loads on demand
│           └── assets/       ← optional: templates, binaries
│
├── budgets.yaml              ← token limits (bundle, skill default, per-skill overrides)
├── schemas/skill.schema.json ← JSON Schema for SKILL.md frontmatter
│
├── src/llm_instructions/     ← build pipeline (Python; rarely touched)
│   ├── validate.py           ← `make validate`
│   ├── tokens.py             ← `make tokens`
│   ├── build.py              ← `make build` — renders sources/ → dist/
│   ├── cli.py                ← `llm-instructions sync …`
│   └── render/{claude,codex,copilot}.py
│
├── dist/                     ← generated; gitignored; do not edit
│   ├── claude/   (CLAUDE.md, .claudeignore, .claude/skills/)
│   ├── codex/    (AGENTS.md, .codex/skills/)
│   └── copilot/  (.github/copilot-instructions.md, .github/instructions/)
│
├── Makefile                  ← thin wrapper around the Python entry points
├── pyproject.toml            ← package manifest + CLI entry point
└── .github/workflows/build.yml  ← CI: validates + builds on every PR
```

The **green path** for any change is: edit something under `sources/` → `make build` → `make sync`. Everything in `src/`, `schemas/`, and `dist/` should rarely need attention.

### 5.1 Built-in skills

Six skills ship with the repo. They were derived in part from [getsentry/skills](https://github.com/getsentry/skills) and condensed to fit our budgets and lint rules.

| Skill | When it triggers | Always-loaded? |
|---|---|---|
| [`commit-workflow`](sources/skills/commit-workflow/SKILL.md) | About to commit. Enforces the five-gate process: tests written, tests pass, code+security reviewed, docs updated, comprehensive commit. | **yes (pinned in bundle)** |
| [`code-review`](sources/skills/code-review/SKILL.md) | Reviewing a PR, diff, or code change. Risk-based approval, must-fix / should-fix / nit categories. | **yes (pinned in bundle)** |
| [`security-review`](sources/skills/security-review/SKILL.md) | Auditing changes that touch auth, input handling, dependencies, or secrets. HIGH-confidence-only reporting; attacker-vs-server-controlled input distinction. | **yes (pinned in bundle)** |
| [`git-commit`](sources/skills/git-commit/SKILL.md) | Writing the actual commit message. Enforces Conventional Commits, branch hygiene, AI co-author trailers. Invoked from inside `commit-workflow`. | no (lazy) |
| [`testing`](sources/skills/testing/SKILL.md) | Writing, reviewing, or fixing tests. Decides unit vs integration vs end-to-end and what to leave out. | no (lazy) |
| [`documentation`](sources/skills/documentation/SKILL.md) | Writing, editing, or reviewing docs (proposals, RFCs, READMEs, specs). Three checks: scope, audience, reader test. | no (lazy) |

Pinned skills are referenced from `sources/bundle.md`, so the always-loaded context advertises them on every turn — they cost a single line each. Lazy skills are discovered by the model only when their description matches the task (Claude/Codex), or when their `applies_to` glob matches the open file (Copilot).

The full development workflow that ties these skills together is documented in [§12 Development workflow](#12-development-workflow-the-commit-gate).

---

## 6. Authoring guide

### 6.1 Editing the bundle

The bundle (`sources/bundle.md`) is loaded on **every turn** by every platform. Keep it tight — this is the single most expensive piece of content in the repo.

**Required shape:**

```markdown
# Project rules

- <rule 1, one line>
- <rule 2, one line>
- <up to 5 total>

# See also (lazy-loaded)

- `<skill-name>` skill — when to use it
- <up to 3 total>
```

**Rules of thumb:**
- A rule belongs in the bundle only if it applies to **every turn** in the project.
- Anything situational (security, testing, refactoring) belongs in a **skill** instead.
- If you're at the bullet limit, deleting or moving an existing rule comes first; adding more bullets is the wrong fix.

The bundle is rendered verbatim into all three platforms.

### 6.2 Adding or updating a skill

Each skill is a folder under `sources/skills/<name>/` with at minimum a `SKILL.md` file. The `<name>` must match the `name:` in the frontmatter.

**Minimum skill template:**

```markdown
---
name: my-skill
description: Use when the user asks for <specific trigger>.
allowed-tools: [Read, Grep, Bash]
applies_to: ["**/*.py"]        # optional; Copilot only
platforms: [claude, copilot, codex]   # optional; defaults to all three
---

<one-paragraph summary of what to do>

<numbered steps, lists, or short paragraphs>

<a single negative rule if any, *with* rationale, e.g.:
"Don't propose refactors that aren't motivated by a finding,
because scope creep is how reviews stall.">
```

**Frontmatter fields:**

| Field | Required | Purpose |
|---|---|---|
| `name` | yes | Skill identifier (lowercase, kebab-case). Becomes the slash command and folder name. |
| `description` | yes | Trigger condition. ≤ 200 chars, must contain `Use when…` or `When the user…`. The model sees this on every turn — invest tokens here. |
| `allowed-tools` | no | Tools the skill may call (Agent Skills standard). |
| `applies_to` | no | Glob list. Rendered to Copilot's `applyTo`; ignored by Claude/Codex. |
| `platforms` | no | Subset of `[claude, copilot, codex]` to emit for. Default: all three. |
| `token_budget` | no | Per-skill body budget override: `{target: N, hard_max: M}`. |

**Optional folders:**

- `references/` — long-form docs the skill loads explicitly when needed
- `assets/` — templates, binaries, config samples
- `scripts/` — executable helpers

These are copied verbatim into Claude and Codex outputs (Copilot doesn't have a skill-folder concept, so they're skipped there).

### 6.3 Editing the ignore list

`sources/ignore.txt` is the canonical content for `.claudeignore` (and any future per-platform ignore files). It uses gitignore syntax. Add entries for build artifacts, lockfiles, large generated assets, and anything containing secrets.

Codex respects `.gitignore` natively, so no separate ignore file is generated for it. Copilot has no equivalent today.

---

## 7. Validation rules (what the linter enforces)

`make validate` runs JSON Schema checks plus the rules below. Every rule fails the build with a clear message; CI fails too.

**Bundle rules:**
- Bundle file must exist and be non-empty.
- ≤ 8 bullets total (5 rules + 3 pointers).

**Skill frontmatter rules** (from `schemas/skill.schema.json`):
- `name` matches `^[a-z][a-z0-9-]{1,48}[a-z0-9]$` and matches the folder name.
- `description` is 10–200 characters.
- `name` is unique across the repo.
- `platforms` (if set) is a subset of `[claude, copilot, codex]`.

**Skill body rules:**
- **Description must contain a trigger phrase** — `Use when…` or `When the user…`. Without it, the model can't decide when to invoke the skill, so it never will or always will.
- **No H1 in the body** — the renderer adds a title automatically from `name`.
- **No broad-scan phrases.** Lint flags `all files`, `every file`, `entire repo`, `entire codebase`, `scan the codebase`, `scan the repo`, `list every`, `read everything`, `the whole project`. These cause expensive tool-call output.
- **Negative rules must include rationale.** Any sentence containing `do not`, `don't`, or `never` must also contain `because`, `why:`, or `reason:` in the same sentence. Without rationale, the model can't judge edge cases.
- **Example blocks ≤ 10 lines.** Compress or split larger examples; they're a 5× token multiplier.

If any rule fails, the build stops before producing any output.

---

## 8. Token budgets

Defined in `budgets.yaml`. Two layers:

```yaml
bundle:
  target: 500     # warn above this
  hard_max: 800   # fail above this

skill_body_default:
  target: 400
  hard_max: 1000

skill_overrides: {}   # optional per-skill overrides keyed by skill name
```

Run `make tokens` to print the current size and status of every artifact:

```
artifact                tokens   target   hard  status
--------------------------------------------------------
bundle                     147      500    800  ok
skill/code-review          236      400   1000  ok
skill/commit-workflow      414      400   1000  warn
skill/documentation        338      400   1000  ok
skill/git-commit           291      400   1000  ok
skill/security-review      349      400   1000  ok
skill/testing              298      400   1000  ok
```

A skill body can also override its budget per-skill via `token_budget:` in its frontmatter — use this only when the skill genuinely warrants more (e.g., a complex domain workflow), and document why.

Counting uses `tiktoken` with the `cl100k_base` encoding. This is exact for OpenAI models and a close approximation for Anthropic and most others; absolute counts may vary by ~5–10% across vendors, which is well inside our budget margins.

---

## 9. Build & sync workflow

Two-step, intentional:

```bash
make build                                    # sources/ → dist/
make sync TARGET=/path/to/project            # dist/ → project repo (default: PLATFORM=all)
```

**Build** runs `validate` and `tokens` first; if either fails, no output is written. Then it clears `dist/` and renders fresh output for all three platforms.

**Sync** copies platform-owned paths from `dist/<platform>/` into your project repo. The owned paths are:

| Platform | Files / directories overwritten by sync |
|---|---|
| `claude` | `CLAUDE.md`, `.claudeignore`, `.claude/skills/` |
| `codex` | `AGENTS.md`, `.codex/skills/` |
| `copilot` | `.github/copilot-instructions.md`, `.github/instructions/` |

Anything **outside** these paths is left untouched. If you keep hand-written skills or instructions in your project repo, put them anywhere except inside the directories above and they'll survive every sync.

For directory paths, sync removes the existing directory and writes a fresh copy — so a renamed or deleted skill in `sources/` will not leave a stale copy behind.

---

## 10. CLI reference

The `llm-instructions` command is installed as a console script when you `pip install -e .`.

### `llm-instructions sync`

```
llm-instructions sync --target <PATH> --platform <claude|copilot|codex|all> [--dry-run]
```

| Flag | Required | Description |
|---|---|---|
| `--target` | yes | Path to the destination repository. Must already exist as a directory. |
| `--platform` | yes | One of `claude`, `copilot`, `codex`, or `all`. |
| `--dry-run` | no | Print what would be written; no files are touched. |

Runs against the contents of `dist/`, so make sure to `make build` first.

### Make targets

| Target | What it does |
|---|---|
| `make install` | `pip install -e .` (run once, inside an active venv). |
| `make install-dev` | Same, plus the `dev` extras (currently `pytest`). |
| `make validate` | JSON Schema + minimalism lint. Fails non-zero on any violation. |
| `make tokens` | Print the budget table. Exits non-zero if any hard cap is exceeded. |
| `make test` | Run `pytest -q` over `tests/`. |
| `make build` | Run `validate` + `tokens`, then render `sources/` → `dist/`. |
| `make ci` | Run the full pre-commit gate: `validate` + `tokens` + `test` + `build`. Used by the git pre-commit hook. |
| `make sync TARGET=… [PLATFORM=…]` | Sync. `PLATFORM` accepts `claude`, `copilot`, `codex`, or `all`, and defaults to `all`. |
| `make hooks` | Enable `.githooks/` as the repo's hook path so the pre-commit gate runs locally. |
| `make clean` | Remove `dist/`. |

---

## 11. Continuous integration

`.github/workflows/build.yml` runs on every push to `main` and every pull request. The job installs the package, then runs `make validate`, `make tokens`, `make test`, and `make build` in order. Any lint failure, test failure, or budget overflow blocks the merge.

Add this repo as a git submodule or scheduled-sync target from your other projects to keep their instruction files current.

---

## 12. Development workflow (the commit gate)

Every change to this repository — whether to the build pipeline, the seed skills, or the docs — must clear a five-gate process before it is committed. The same gate is documented as a portable skill (`commit-workflow`) so any downstream project consuming these instructions inherits it.

### 12.1 The five gates

```
   1. Tests              2. Tests pass        3. Reviews              4. Docs                 5. Commit
   ─────────             ──────────────       ─────────────────       ─────────────────       ───────────────
   write unit + int      `make test`          code-review skill       README + in-repo docs   one logical change
   tests for the         must be green        + security-review       updated where the       per commit;
   new behavior          before gate 3        if scope warrants       change shows through    git-commit skill
                                                                                              for the message
```

| Gate | Goal | What runs |
|---|---|---|
| **1. Tests cover the change** | Every new branchy line has a unit test; every new component seam has an integration test. | The `testing` skill helps decide unit vs integration vs end-to-end. |
| **2. Tests pass** | `make test` (and the rest of `make ci`) is green locally. | `pytest -q` over `tests/`, plus `validate` and `tokens`. |
| **3. Code & security review** | All must-fix findings resolved. | `code-review` skill on the diff; `security-review` skill if the change touches auth, input handling, dependencies, or secrets. |
| **4. Documentation reflects the change** | README, in-repo docs, and any user-facing reference updated. | Follow the `documentation` skill: scope, audience, reader test. |
| **5. Commit per logical change** | One independently-reviewable concern per commit, Conventional-Commit message. | `git-commit` skill: `feat:` / `fix:` / `ref:` … with `Co-Authored-By:` trailer for AI-authored work. |

### 12.2 Automated enforcement

Two layers of enforcement back the gate:

1. **`make ci` — the local gate.** Chains `validate → tokens → test → build`. Fails on any lint, test, or budget violation. Run this before every commit; the pre-commit hook does it for you automatically once enabled.
2. **`.githooks/pre-commit` — the git-level gate.** A bash script that runs `make ci`. Activate it once per clone:

   ```bash
   make hooks   # equivalent to:  git config core.hooksPath .githooks
   ```

   With the hook active, `git commit` is blocked unless `make ci` passes. **Do not bypass with `--no-verify`** — the workflow forbids it; if a hook fails, fix the underlying issue.

3. **`.github/workflows/build.yml` — the CI gate.** Runs the same `make ci` pipeline on every push and pull request, so a developer who skipped the local hook is still caught at PR review time.

### 12.3 Portability

The five-gate workflow lives in two places:

- **As infrastructure here**: `Makefile`, `.githooks/pre-commit`, `tests/`, `.github/workflows/build.yml` — enforces the gate for changes to this repo.
- **As a portable skill**: `sources/skills/commit-workflow/SKILL.md`, pinned in the bundle — propagates the policy into every downstream repo via `make sync`. Downstream projects pick up the rule even if they do not adopt this Makefile or hook layout.

### 12.4 Quick reference for contributors

```bash
# one-time setup
make install-dev   # editable install + pytest
make hooks         # activate the local pre-commit gate

# the loop you'll run on every change
…edit sources/ or src/…
make ci            # validate + tokens + test + build
git add -p
git commit         # the hook runs `make ci` again as a safety net

# when shipping
git push           # CI runs the same pipeline; merge is blocked on failure
```

---

## 13. Troubleshooting

**`error: externally-managed-environment` on `pip install`** — Debian/Ubuntu enforce PEP 668. Create and activate a virtual environment first: `python3 -m venv .venv && source .venv/bin/activate`.

**`validate: missing trigger phrase`** — Your skill description doesn't contain `Use when…` or `When the user…`. The model relies on this phrase to decide when to invoke the skill; without it, the skill will never (or always) load.

**`body contains broad-scan phrase`** — Replace `all files in src/` with a specific path or a targeted glob (`src/payments/**/*.py`). The point is to keep the model from issuing repository-wide reads, which dump huge tool output into context.

**`negative rule without rationale`** — Add `because <reason>` (or `, why: <reason>`) to the same sentence. The constraint is per-sentence, not per-paragraph, so the rationale must be inline.

**`bundle: N bullets total (max 8)`** — You're over the 5 + 3 limit. Move overflow into a skill rather than expanding the bundle.

**`sync: dist/<platform>/ does not exist`** — Run `make build` first, or pass a platform that wasn't filtered out via the `platforms:` skill key.

**Sync deleted my hand-written file** — Sync overwrites only files inside the [owned paths table](#9-build--sync-workflow). If you want hand-written content in those directories, store it elsewhere (e.g., `.claude/skills-local/`) and it will survive.

**`pre-commit hook` fails with `make: command not found`** — Either install GNU Make (`apt install make` on Debian/Ubuntu) or run `make ci` manually before committing. The hook is a thin wrapper around the same target.

**Hook ran but didn't see my venv** — The hook adds `.venv/bin` to `PATH` if the directory exists. If you keep your venv elsewhere, activate it before committing or extend the hook script.

---

## 14. Out of scope

The following are intentionally **not** part of v1 and may arrive in v2:

- **Subagents / chat modes** — Claude `agents/`, Copilot `.chatmode.md`. (Note: subagents are also a context-isolation lever and will be prioritized in v2.)
- **Reusable prompts** — Claude `commands/`, Copilot `.prompt.md`.
- **Hooks / `settings.json`** — Claude-only and not portable.
- **Runtime habits** — `/compact` vs `/clear`, per-task model selection, MCP hygiene. These are user discipline, not authoring artifacts; document them in your team handbook, not here.
- **Versioning / package publishing** — once the schema stabilizes, tagged releases will follow.
