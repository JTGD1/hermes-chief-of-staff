# Cron & automation — six reusable pipeline patterns

By the end of this document you can build scheduled jobs that cost near-nothing on quiet days, stay silent when nothing is wrong, and can't quietly stop firing without you noticing.

**🤖 DELEGATE** — the [briefing prompt](../prompts/04-daily-briefing.md) builds your first one using pattern 3.

---

## Part K — Six reusable pipeline patterns

**Core principle: cost ∝ (tokens × LLM calls).** Scripts cost nothing; a cheap model costs a fraction of your top tier; your top tier should only fire when judgment is genuinely required.

1. **Pure watchdog (script only, no LLM).** Deterministic check. Cost ~$0/tick. Contract: non-empty output → sent verbatim; empty → silent; non-zero exit → error alert. (Message catch-ups, threshold/balance checks, authenticated-page scrapes via a persistent headless browser.)
2. **Two-stage: script gate + LLM writer.** *Pitfall:* the LLM fires on **every** tick regardless of whether the gate's output changed — chaining doesn't make it conditional. Only use when the gate *always* has meaningful output (e.g. a daily briefing's data fetch).
3. **Three-stage: silent gate + cheap fetch + expensive write.** Gate decides IF anything happens (silent most days); a **cheap** model does pure I/O and emits structured JSON; your **top** model receives only that JSON and writes — no I/O access in the final stage. This is the pattern that actually saves money on quiet days.
   - **Caveat learned the hard way — keep the LLM out of purely mechanical steps.** A cheap model asked to "fetch X and return it" will sometimes *fabricate* plausible-looking output instead of reporting what the tool actually returned — an invented inbox item, a hallucinated "auth failed" excuse after an unrelated error. If a step is pure transcription (call an API → emit its result verbatim), make it a **deterministic script (a no-LLM stage)**, not even a cheap model. Reserve the model for the stage that genuinely needs judgment. An LLM sitting in a transcription path is a fabrication waiting to happen, and no amount of prompt-tightening reliably stops it — remove it from the path structurally.
4. **State-mutating gate.** A gate that also advances persistent state (rotating a queue, incrementing a counter) in cheap deterministic code, rather than asking an LLM to track it.
5. **Pre-boundary housekeeping sweep.** One cheap LLM session shortly before a scheduled reset that persists anything durable not captured live (into memory/vault). Insurance against losing a day's decisions to a session wipe.
6. **Standalone state-aware monitor.** For infrequent (weekly/monthly) checks where a single top-tier call is negligible: read prior state, research, compare, alert on real change or silently update "last checked."

**Cross-cutting rules:**

- **Exception-only messaging.** A monitor that says "still fine" every 45 min trains you to ignore it. Define alert thresholds and emit a silence-signal (e.g. the literal string `[SILENT]`) when nothing crosses them.
- **Stagger chained schedules by 10+ minutes** — same-minute firing can feed stage 2 *yesterday's* output.
- **Load only the skills/toolsets each stage needs** — every loaded skill adds fixed token overhead to every call.
**Writing a schedule.** Most harnesses take a standard five-field cron expression: `minute hour day-of-month month day-of-week`. Enough to copy:

| | |
|---|---|
| `0 7 * * *` | 07:00 every day |
| `0 7 * * 1-5` | 07:00 weekdays only |
| `*/15 * * * *` | every 15 minutes |
| `0 */4 * * *` | every 4 hours, on the hour |
| `30 20 * * 0` | 20:30 on Sundays |

Two things to check before you rely on one: **which timezone it is evaluated in** (UTC is a common default and will silently shift your morning briefing), and whether your harness uses cron syntax at all or its own format. Ask rather than assume — a job that fires at the wrong hour looks identical to a job that is broken.

- **Never let a job create more jobs** — cron-creating-cron is a runaway risk; keep job creation human-in-the-loop.
- **Report BUILT vs LIVE honestly** — a job that's been created and test-fired has *not* proven itself; don't call it "running" until it has fired autonomously on its own schedule at least once.
- **Keep an expected-jobs registry.** List every scheduled job with its expected cadence, and have the health monitor ([resilience](09-resilience.md)) flag any that *stopped firing* — a cron that silently dies is invisible precisely because it produces nothing.

---

## Next
**Run now:** nothing new. This document explains the pattern behind the briefing you already built in [03](03-messaging-and-service.md) — use it to build your next two or three jobs by hand, one at a time.

**Go to:** [09 — Resilience](09-resilience.md) — the health monitor, backups that verify themselves, and resource hygiene. Not optional.
