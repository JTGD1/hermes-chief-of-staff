# Prompt 7 — Resilience: health monitor + backup

Builds the two things that turn a demo into something you can depend on: a RED-only deterministic health monitor with an external dead-man's-switch, and a daily backup that proves it landed off the machine.

**🤖 DELEGATE — build after the core is stable.** 👤 You create the uptime endpoint and the private remote first, and hand them over as config.

---

```text
Build me two things, and report each as BUILT-not-LIVE until it has actually run on its
own once.

(1) A deterministic health monitor — NO LLM in the health decision — on a ~15-minute
schedule that reports RED only: gateway actually responds (not just "process alive"),
inbound message round-trip works, each auth token is valid via a live test call, last
backup < 24h old, disk free above a floor, and open-file-descriptor headroom above a
floor. Healthy = send nothing. Ping an external dead-man's-switch service every run so my
box going dark is itself an alert, and deliver any RED by a channel that does NOT depend
on the messaging bridge (email fallback).

(2) A daily backup of your memory/vault/config to a private remote that: scans for
secrets before pushing and REFUSES on a hit; verifies the remote head matches local
rather than trusting the exit code; and fails safe (refuse + alert, never push-anyway) on
any mismatch.

Add "backup freshness" as one of the monitor's checks. Log both to the vault, and tell me
their real run status.
```

Related: [resilience](../docs/10-resilience.md) · skeletons [`health_digest.py`](../skeletons/health_digest.py) and [`backup.py`](../skeletons/backup.py)
