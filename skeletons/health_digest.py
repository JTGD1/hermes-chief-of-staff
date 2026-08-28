#!/usr/bin/env python3
"""Deterministic health digest — no LLM decides anything.

Covers M1 (health monitor) — see ../docs/09-resilience.md

DESIGN CONTRACT:
  1. Every check compares a real signal to a threshold.
  2. Runs INDEPENDENTLY of what it monitors — its own scheduler entry,
     outside the monitored process tree, on the system interpreter.
  3. Delivery is independent of what's monitored — never report on the
     messaging bridge THROUGH the messaging bridge.
  4. External dead-man's-switch ping fires on EVERY run, first — so the
     script never running at all is visible to something off-box.
  5. RED-ONLY: an all-green run pings, writes a marker, exits silent.
  6. A check that can't run reports "CHECK FAILED TO RUN" — never omitted.
  7. Read-only: no mutating subprocess calls. Repair is a SEPARATE component.

UNDEFINED BY DESIGN: `_read_secret`, `_resolve_monitored_pid`,
`_send_via_primary_channel` and `_send_via_email_fallback` are
environment-specific and are yours to supply.
"""

import json, shutil, subprocess, time, urllib.request
from pathlib import Path

DEADMANS_SWITCH_URL = "<external-heartbeat-endpoint>"
MARKER_PATH = Path("<state-dir>/health_digest_last_run.json")


class CheckResult:
    def __init__(self, name, healthy, detail):
        self.name, self.healthy, self.detail = name, healthy, detail


def check_live_token(api_key_env: str, ping_url: str) -> CheckResult:
    """Live call, not a stored-expiry check. A near-expiry timestamp on a
    token that auto-refreshes is NORMAL — only a real round-trip proves it."""
    key = _read_secret(api_key_env)
    if not key:
        return CheckResult("token", False, "CHECK FAILED TO RUN: key not found")
    try:
        req = urllib.request.Request(ping_url, headers={"Authorization": f"Bearer {key}"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            ok = resp.status == 200
        return CheckResult("token", ok, "valid" if ok else f"unexpected status {resp.status}")
    except Exception as e:
        return CheckResult("token", False, f"rejected: {type(e).__name__}: {e}")


def check_fd_headroom(pid: int, ceiling: int) -> CheckResult:
    # NOTE: raw `lsof -p` line count is NOT the descriptor count. It includes
    # a header row and non-descriptor rows (cwd, rtd, txt, mem mappings), so
    # comparing it against RLIMIT_NOFILE overstates usage badly. Measured on
    # a real agent TUI: 93 raw lines against 50 actual descriptors — the
    # monitor was reporting ~86% more than the process held. That inflation
    # scales with mapped libraries, so it is worst on the fattest, longest-
    # lived process, which is exactly the one you are watching. It also makes
    # the check fire early, which feels safe and is really just a monitor
    # that cries wolf until you stop believing it.
    #
    # Count only rows whose FD column is an actual numeric descriptor.
    out = subprocess.run(
        ["lsof", "-p", str(pid), "-F", "f"], capture_output=True, text=True
    )
    count = sum(
        1 for line in out.stdout.splitlines()
        if line.startswith("f") and line[1:].isdigit()
    )
    pct = count / ceiling * 100
    ok = pct < 70  # alert BEFORE the wall, not at it
    return CheckResult("fd-headroom", ok, f"{count}/{ceiling} ({pct:.0f}%)")


def check_disk_free(path="/") -> CheckResult:
    total, used, free = shutil.disk_usage(path)
    pct_free = free / total * 100
    return CheckResult("disk-free", pct_free > 15, f"{pct_free:.1f}% free")


def ping_deadmans_switch(status: str) -> None:
    """Fires on EVERY run. Absence of this ping, on an external service, is
    the one signal the box cannot generate about itself once it's dead."""
    try:
        urllib.request.urlopen(f"{DEADMANS_SWITCH_URL}?status={status}", timeout=5)
    except Exception:
        pass  # best-effort — losing this ping is itself detected externally


def send_alert(message: str) -> None:
    """Primary path, then fallback ONLY if primary fails — never both."""
    try:
        _send_via_primary_channel(message)  # e.g. direct REST call to a messaging API
        return
    except Exception:
        pass
    try:
        _send_via_email_fallback(message)  # independent credential + transport
    except Exception:
        pass  # both down — rely on dead-man's-switch absence


def main() -> int:
    checks = [
        check_live_token("<API_KEY_ENV>", "<ping-url>"),
        check_fd_headroom(pid=_resolve_monitored_pid(), ceiling=10240),
        check_disk_free(),
        # ... more checks
    ]
    reds = [c for c in checks if not c.healthy]

    ping_deadmans_switch("red" if reds else "ok")  # unconditional, before any alert decision

    if not reds:
        MARKER_PATH.write_text(json.dumps({"ts": time.time(), "status": "ok"}))
        return 0  # silent — no message on a green run

    report = "\n".join(f"RED: {c.name} — {c.detail}" for c in reds)
    send_alert(report)
    MARKER_PATH.write_text(json.dumps({"ts": time.time(), "status": "red"}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


# NOTES
# -----
# - The dead-man's-switch ping is unconditional and comes BEFORE any decision
#   to alert — if the alert code itself throws, the external ping has already
#   gone out, so "the whole digest died silently" is still caught off-box.
# - FD headroom alerts at 70% of ceiling, not 100% — runway to intervene
#   before the wall.
# - The fallback path must use a genuinely different transport and credential,
#   or one outage takes both down — document that shared failure rather than
#   pretending it's fully redundant.
# - No subprocess call here is ever a mutating verb (start/restart/kill/delete).
#   A repair actor, if you have one, is a separate deterministic component
#   gated on its own evidence.
