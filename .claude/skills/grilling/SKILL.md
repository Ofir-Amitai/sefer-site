---
name: grilling
description: Interview the user relentlessly about a plan or design. Use when the user wants to stress-test a plan before building, or uses any 'grill' trigger phrases.
---

Interview me relentlessly about every aspect of this plan until we reach a shared understanding. Walk down each branch of the decision tree, resolving dependencies between decisions one by one.

If a question can be answered by exploring the codebase, explore the codebase instead of asking.

When the user asks for a prototype or mockup while questions are still open, take the request as a decision to record and keep grilling. Build the prototype after the last question, from the locked decisions, so it shows the settled requirements rather than a first guess.

## Before the first question

1. **Read** the plan (and any linked prior plans).
2. **Scan the codebase** for the plan's assumptions: schema → API → services → UI → tests.
3. **Reuse inventory**: existing owners/call sites, near-duplicates, the closest module to **extend**, or `none found`. Prefer **reuse as-is → extend shared → extract shared (2+ call sites) → local/parallel**.
4. **Package reuse**: when the design adds or replaces a Salesforce UI component, follow [PACKAGE-REUSE.md](PACKAGE-REUSE.md).
5. **Map the decision branches**: reuse shape (early), scope, data model, idempotency, rollout, observability, product semantics, phase ordering.

Open with a short note of what you reviewed (files, flows, gaps) and the reuse inventory.

## Asking

Ask in the chat, one decision per turn, then wait. Use plain chat rather than the `AskUserQuestion` tool or plan mode.

```text
### D{n} — {Topic title}  (Question {n} of ~{total})

{1–2 short sentences: what the plan says or assumes, in plain language}

Codebase gap: {concrete finding from the scan, or "none found"}
Reuse candidates: {owners / near-duplicates / module to extend, or "none found"}
Example: {optional: one concrete scenario when the topic is abstract}

{Single clear question?}

1. {Recommended option} (Recommended)
2. {Option}
3. {Option}

**Recommendation:** 1 — {why, from the codebase scan}
```

- **Options:** 2–4 concrete, numbered choices (binaries too: `1. Yes — …` / `2. No — …`), recommended first. Word them as outcomes (`Skip — keep the old row`), not mechanisms (`No-op on unique conflict`). The user can always answer with something else.
- **Plain language:** a non-expert teammate should be able to answer in one read. Everyday words, short sentences, one idea per question. Spell out every acronym on every mention (`ERP (Enterprise Resource Planning)`). When a topic is abstract, lead with a concrete example (a fake record, a UI path, a before/after).
- **Reuse shape first:** when the change adds or consolidates behavior, lock reuse before wiring details: reuse as-is / extend shared / extract shared (2+ sites) / keep parallel (with reason). Name what is shared (owner, state, view, or helper); two owners of the same UI component are not sharing. Extend an existing path unless the user locks an extract.
- **Dependencies:** ask parent decisions before children; drop options a prior answer made invalid. Say when a decision **blocks** implementation (e.g. "blocks Phase 4b").
- **Discovery-only items** that depend on a spike or external API, not on preference: record them as a gate table instead of asking, labelled **blocking** or **informational** with the phase they block:

| Gate | If Yes | If No |
|------|--------|-------|

## After each answer

Acknowledge it in one sentence, add it to the **Decision log**, and ask the next dependent question only if a branch is still open.

| # | Topic | Decision | Rationale / plan impact |
|---|-------|----------|-------------------------|
| D1 | … | {the user's choice; capture the exact rule when they wrote their own} | … |

Number decisions D1, D2, … across rounds without restarting.

## When to stop

Stop when every material branch is resolved (or discovery gates are explicitly deferred to a spike), or the user says to stop. End with the decision log and a short checklist of **plan edits**, naming the reuse target (extend path, extract, or why parallel).
