# Customization prompts

Nine paste-ready prompts covering the core build.

**These are attachments to the documents, not a separate track.** Each one belongs to a specific document in [`docs/`](../docs/), and you paste it at the point that document says **🤖 DELEGATE**. Run out of order, most of them configure something that does not exist yet. The prompt numbers are their own and do **not** line up with the document numbers — the [map below](#which-document-uses-which-prompt) shows which goes where.

The **Build on** column below is that mapping in reverse: the document each prompt assumes you have just read. Each of those documents ends with a **Next** block that tells you when to run its prompt — follow the documents and these take care of themselves.

**These are not all the prompts in the guide.** Four more are embedded inline in the documents they belong to, because they only make sense alongside the reasoning around them: [testing](../docs/11-testing.md), [untrusted input](../docs/13-untrusted-input.md), [upstream drift](../docs/15-upstream-drift.md) and [control integrity](../docs/17-control-integrity.md). The rule: a prompt lives here if it is part of the core build, and inline if it needs its chapter's argument to be safe to run.

**All nine go into 🤖 HERMES** — Hermes' own interactive session, started from a terminal on the agent machine. Not your assistant's chat window. One at a time, reviewing each result before the next. Every one is work the agent does to itself; you review.

Two exceptions worth knowing. Prompt 9 is an hour-long interview you will want to dictate, so it is the one prompt that is also fine to run in the iMessage thread — same agent, same stores. And prompt 9's page carries a *second* block for the drip version, deliberately gated: don't run both in one sitting.

---

## Which document uses which prompt

| # | Prompt | What it configures | Build on |
| --- | --- | --- | --- |
| 1 | [Identity, approval gate & writing discipline](01-identity-and-approval.md) | Standing operating rules in SOUL: voice, the approval gate, untrusted-content handling | [security](../docs/02-provider-and-security.md) |
| 2 | [Memory & decision journal](02-memory-and-decision-journal.md) | The four-store architecture, the vault, proactive-retrieval triggers | [memory](../docs/06-memory.md) |
| 3 | [Cost tiering & session controls](03-cost-and-session-controls.md) | Three-gate model choice, context compression, session resets | [cost](../docs/08-cost.md) |
| 4 | [Daily briefing](04-daily-briefing.md) | Your first automation, as a three-stage pipeline with a no-LLM fetch | [automation](../docs/09-automation.md) |
| 5 | [Email security](05-email-security.md) | Trusted senders, DKIM/DMARC verification, no-delete, no self-modification from mail | [Google Workspace](../docs/05-google-workspace.md) |
| 6 | [Standing quality rules](06-quality-rules.md) | Verify-don't-assert, BUILT vs HAS-RUN, secret handling, raw-byte scanning | [lessons](../LESSONS.md) |
| 7 | [Resilience: health monitor + backup](07-resilience.md) | The RED-only monitor, dead-man's-switch, verified off-machine backup | [resilience](../docs/10-resilience.md) |
| 8 | [Resource hygiene](08-resource-hygiene.md) | FD limits on both launch paths, leak watchdog, guarded session recycling | [resilience](../docs/10-resilience.md) |
| 9 | [Seeding interview](09-seeding-interview.md) | A structured interview that fills the empty memory architecture, filed store by store | [seeding](../docs/07-seeding.md) |

Prompts 1–6 and 9 are for a core agent — run 9 straight after 2, while the memory architecture is fresh. Prompts 7–8 are the resilience layer: build them **after** the core is stable, and expect them to be the ones you most wish you'd built before you needed them.

Adjust each to your own voice and needs. Placeholders in `[BRACKETS]` are yours to fill in.

*Before you share your own version of any of this with anyone, scan the raw bytes for anything personal that a display layer might be hiding.*
