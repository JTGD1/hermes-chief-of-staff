# Cost governance

By the end of this document you have a model-selection policy with privacy first and cost last, plus the structural session controls that matter more than which model you picked.

**🤖 DELEGATE** - apply it with the [cost prompt](../prompts/03-cost-and-session-controls.md) and have the policy logged to the vault.

---

## Part J — Cost governance

Running everything on your best model is the cost mistake everyone warns about. That mistake is real, and in my own usage data it was not the largest one - cadence was. Fix both, in that order.

**Three-gate model choice (in strict order):**

1. **Privacy gate** - does the task touch your actual personal/financial/confidential data? If yes, restrict to providers you've verified. Only if it's purely public data do cheaper/offshore-hosted models become permissible. Default to "treat as personal" when unsure.
2. **Quality gate** - multi-step reasoning, judgment, or third-party-facing writing → top tier. Routine I/O (read inbox, check calendar, format data) → mid-tier.
3. **Cost gate** - only after 1 and 2, pick the cheapest model that clears the bar. Don't switch for a saving smaller than ~2–3×; re-verification isn't worth it.

**Structural session controls matter more than model choice**, because the real cost driver in messaging sessions is unbounded context growth:

- **Compress context early** (e.g. at ~20% of the window, not 80%).
- **Reset sessions** on a daily clock boundary *and* an idle timeout, whichever fires first. One day-long thread across five topics can accumulate enormous context; no model swap fixes that. (Corollary habit: start a fresh session per new task.)
- If costs stay high, suspect **large tool outputs read inline** (long docs, big API responses) - push those through a cheap subagent instead.

**Make automatic downgrades visible.** If you add a classifier that auto-switches to a cheaper model for "simple" tasks, it *will* misfire (a hard problem phrased as "why isn't X working" looks like debugging). Any automatic quality-for-cost trade must **announce itself and accept an override** - the person bearing the quality cost has to be able to see it happen.

---

## Next
**Run now:** [Prompt 03 — cost tiering & session controls](../prompts/03-cost-and-session-controls.md). Have the resulting policy logged to the vault so the reasoning survives.

**Go to:** [09 — Automation](09-automation.md) - six cron pipeline patterns and per-job tool scoping.
