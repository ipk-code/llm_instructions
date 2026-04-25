---
name: documentation
description: Use when the user asks to write, edit, or review documentation — proposals, design docs, RFCs, READMEs, technical specs.
allowed-tools: [Read, Write, Edit]
applies_to: ["**/*.md", "**/*.mdx", "**/*.rst", "**/docs/**"]
platforms: [claude, copilot, codex]
---

Three checks decide whether a doc is ready: scope, audience, reader test.

**Scope.** Before drafting, ask the user three questions if not already answered: (1) document type and audience, (2) the desired impact when someone reads it, (3) any template or constraint to follow. Without these, the doc drifts into generic prose that satisfies no reader.

**Audience.** Write for the reader's prior context, not the author's working memory. Define a term the first time the audience would not already know it; don't redefine terms readers handle daily, because over-explanation signals condescension and adds token cost.

**Reader test.** When the draft is complete, simulate a fresh reader who has none of the conversational context: pick five questions a target reader would actually ask, then check whether the doc answers each one without ambiguity. Fix gaps before publication.

Section ordering: start with whichever section has the most unknowns (usually the core proposal or decision), end with the summary. Drafting summaries first invites them to drift from the body.

Edit on the page, not in chat. Use targeted edits (`str_replace` / `Edit`) rather than reprinting the doc, because reprinting dumps the full content back into context on every iteration.

Cut everything that does not earn its place: no filler ("It's worth noting that…"), no restated headers, no examples that repeat the rule. If a sentence can be deleted without changing the doc's meaning, delete it.

Don't ship docs with unverified facts, broken links, or stale code samples, because one wrong example destroys reader trust in everything else on the page.
