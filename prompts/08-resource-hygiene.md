# Prompt 8 — Resource hygiene

Hardens against the exhaustion failure: raises the file-descriptor ceiling on *both* launch paths, adds a short-interval leak watchdog, and recycles long-lived sessions with a guard and a verified restart.

**🤖 DELEGATE - only if you run long-lived interactive sessions.** The recycler ships disabled; review it before its schedule goes live.

---

```text
Harden against resource exhaustion.

(a) Raise the open-file-descriptor limit for BOTH the background service and any
interactive/tmux session - they inherit different limits - and verify `ulimit -n` shows
the raised value inside a fresh interactive session, not just the daemon.

(b) Add a watchdog every few minutes that checks open-FD (and memory) headroom and
auto-recycles before the ceiling, alerting me.

(c) Recycle any interactive session older than ~24-36h, but GUARDED (skip if I'm attached
mid-task) and VERIFIED-AFTER (confirm the fresh session actually came back up; if the
relaunch fails, alert me loudly - a kill without a confirmed restart takes you offline).

Log this to the vault.
```

Related: [resource hygiene](../docs/10-resilience.md) · skeletons [`resource_limits.py`](../skeletons/resource_limits.py) and [`session_recycler.py`](../skeletons/session_recycler.py)
