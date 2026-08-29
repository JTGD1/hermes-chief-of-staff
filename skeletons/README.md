# Reference skeletons

> ## ⚠️ ILLUSTRATIVE — NOT DROP-IN CODE
>
> These files are **not a library, not a package, and not tested in your environment.** They carry the structure and the non-obvious decisions, and deliberately leave load-bearing bodies unimplemented. Every value in angle brackets is a placeholder. Functions marked `UNDEFINED BY DESIGN` are yours to write.
>
> Copying one of these into a cron job and enabling it would be a mistake. Read it, understand why each guard is there, then build the equivalent for your own system and test it.

Illustrative, sanitised skeletons for the [resilience layer](../docs/10-resilience.md).

**🤖 DELEGATE** - hand these to your agent as the starting shape, then review what it produced against the notes in each file.

---

## Mapping

| Skeleton | Covers | Section |
| --- | --- | --- |
| [`resource_limits.py`](resource_limits.py) | launchd resource limits + the two-launch-paths `ulimit` fix | [M3 — resource hygiene](../docs/10-resilience.md) |
| [`health_digest.py`](health_digest.py) | The no-LLM health-check loop (RED-only, with dead-man's-switch) | [M1 — health monitor](../docs/10-resilience.md) |
| [`backup.py`](backup.py) | The backup flow (secret-scan gate → push → verify remote HEAD, not exit code) | [M2 — backup](../docs/10-resilience.md) |
| [`session_recycler.py`](session_recycler.py) | The session recycler (attached-guard + verified-after-relaunch) | [M3 — resource hygiene](../docs/10-resilience.md) |
| [`provenance_gate.py`](provenance_gate.py) | The deterministic gate between model judgement and a permanent write | [12 — self-modification](../docs/12-self-modification.md) |

> ⚠️ `session_recycler.py` ships with an attached-session guard that can mean it never fires once. Read the trap in [M3](../docs/10-resilience.md) before enabling it.

## Reading them

Each file carries its design notes inline - the trap it exists to close is written next to the code that closes it. **The notes are the point; the code is the illustration.** Several helper functions (secret reading, alert transports, secret patterns, the tracked-session list) are referenced but deliberately left undefined: they are environment-specific and you supply them. Where a load-bearing body is left as `...`, the file says so and says why.
