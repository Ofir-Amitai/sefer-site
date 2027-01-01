---
name: model-routing
description: Which model a task runs on - when a Sonnet session should delegate to the opus-worker agent, and which model to name when starting a session or subagent. Use at the start of any task that is a stubborn bug, an irreversible design decision, a migration, auth, security or release work, when the user reports a problem again after a fix, and before starting a session or subagent.
---

These go to Opus when no Opus-pinned skill is handling them:
- A problem that two attempts haven't solved, whatever the topic: the third attempt goes to Opus. A fix you reported as done that the user says still fails counts as a failed attempt
- Bugs that are hard to reproduce, or that involve concurrency or several interacting systems
- Architecture or design decisions that are hard to reverse
- Data migrations, auth, security, signing, or release configuration
- Reviewing work another session or agent did: a reviewer on the same model tends to miss the same things

These stay on Sonnet: building a planned feature, however many files it touches, a bug whose cause is known, layout or text tweaks, content edits (prayer text, strings), including large generated batches such as dictionary entries, docs, code searches and reading.

On Sonnet, delegate Opus work to the `opus-worker` agent with a self-contained brief. On Opus, do the work directly. When starting a session or subagent, name Opus explicitly for Opus work; otherwise leave the default (Sonnet). A Sonnet session cannot start an Opus session: use `opus-worker` or ask the user. When you delegate, say so in one line.
