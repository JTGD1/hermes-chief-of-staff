# Prompt 3 — Cost tiering & session controls

Installs the three-gate model policy (privacy, then quality, then cost) plus the structural session controls that drive more of the bill than model choice does.

**🤖 DELEGATE** — confirm the policy landed in the vault, and that an auto-downgrade actually announces itself.

---

```text
Adopt a cost policy. Choose models by three gates in order: (1) privacy — if a task
touches my personal/financial/confidential data, restrict to providers I've approved;
only purely public tasks may use cheaper models; (2) quality — judgment or
third-party-facing writing uses the top tier, routine I/O uses a mid tier; (3) cost —
only then pick the cheapest model that clears the bar, and don't switch for under a
~2-3x saving. Configure structural controls: compress context early (well before the
window fills) and reset sessions on both a daily boundary and an idle timeout. If you
ever auto-downgrade a task to a cheaper model, announce it to me and accept "stay on the
top model" as an override. Log this policy to the vault.
```

Related: [cost governance](../docs/07-cost.md)
