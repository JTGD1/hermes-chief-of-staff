#!/usr/bin/env python3
"""Age-based recycler for a long-running interactive session (e.g. a
multiplexer pane). Kills and relaunches sessions past an age cap, but ONLY
if genuinely idle — never mid-work. Ships DISABLED; enable after review.

Covers M3 (resource hygiene) — see ../docs/09-resilience.md

UNDEFINED BY DESIGN: `TRACKED_SESSIONS` — an iterable of
(session_name, relaunch_cmd, state_path) tuples — is yours to supply.
"""

import subprocess, time
from pathlib import Path

MAX_SESSION_AGE_HOURS = 30
ACTIVITY_GRACE_MINUTES = 15
RELAUNCH_TIMEOUT_S = 20


def session_info(session_name: str):
    """Returns (pid, attached: bool, created_ts) or None. `attached` is the
    multiplexer's own exact state flag (0/1) — never a heuristic guess."""
    ...  # TODO: implement — this is load-bearing, see note below
    # (query the multiplexer for pane pid / attached flag / created time)


def minutes_since_last_activity(state_path: Path) -> float | None:
    """None if it genuinely can't be determined — the CALLER treats None as
    'recently active' (skip), never as 'safe.'"""
    if not state_path.is_file():
        return None
    try:
        ...  # TODO: implement — this is load-bearing, see note below
        # (query durable state that tracks last real activity)
    except Exception:
        return None


def recycle_session(session_name, relaunch_cmd) -> tuple[bool, str]:
    """Kill -> relaunch -> VERIFY. The multiplexer accepting the launch is NOT
    proof of success — a relaunch that immediately crashes still returns 0.
    Poll for a genuinely new, alive PID before declaring success."""
    subprocess.run(["<multiplexer>", "kill-session", "-t", session_name], capture_output=True)
    time.sleep(1)

    launch = subprocess.run(
        ["<multiplexer>", "new-session", "-d", "-s", session_name, *relaunch_cmd],
        capture_output=True, text=True, timeout=15,
    )
    if launch.returncode != 0:
        return False, f"relaunch command rejected: {launch.stderr.strip()}"

    deadline = time.time() + RELAUNCH_TIMEOUT_S
    while time.time() < deadline:
        info = session_info(session_name)
        if info is not None:
            pid, _, _ = info
            # Confirm alive at the OS level, not just that the multiplexer
            # still has a pane record pointing at a dead pid.
            alive = subprocess.run(["ps", "-p", str(pid)], capture_output=True, text=True)
            if alive.returncode == 0 and str(pid) in alive.stdout:
                return True, f"relaunched, new pid={pid}"
        time.sleep(2)

    return False, f"no live pane confirmed within {RELAUNCH_TIMEOUT_S}s — may be down"


def main() -> int:
    now = time.time(); alerts = []
    for session_name, relaunch_cmd, state_path in TRACKED_SESSIONS:
        info = session_info(session_name)
        if info is None:
            continue  # doesn't exist — nothing to recycle
        pid, attached, created_ts = info
        if created_ts is None:
            continue  # can't determine age — fail closed, don't guess
        if (now - created_ts) / 3600.0 < MAX_SESSION_AGE_HOURS:
            continue  # under the cap

        # GUARD — both must be clear before touching a live session.
        # Fails CLOSED: unknown activity counts as "active."
        rec = minutes_since_last_activity(state_path)
        recently_active = (rec is None or rec < ACTIVITY_GRACE_MINUTES)
        if attached or recently_active:
            continue  # guard held — skip, try next tick

        ok, detail = recycle_session(session_name, relaunch_cmd)
        age = (now - created_ts) / 3600.0
        if ok:
            alerts.append(f"{session_name}: recycled after {age:.1f}h — {detail}")
        else:
            # Kill-without-confirmed-restart = session offline. Alert LOUDLY
            # with the exact manual recovery command — never leave unreported.
            alerts.append(
                f"ALERT: {session_name} recycle FAILED (age {age:.1f}h) — {detail}. "
                f"Manual relaunch: <multiplexer> new-session -d -s {session_name} "
                f"'{' '.join(relaunch_cmd)}'"
            )

    if alerts:
        print("\n".join(alerts))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


# NOTES
# -----
# - The attached-check uses the multiplexer's own exact attached flag, not an
#   inference from CPU/terminal size/last keystroke — a false "not attached"
#   kills a live conversation.
# - Fail-closed on unknown: if the activity signal can't be determined, treat it
#   as "recently active" and skip. An unknown is never "probably safe."
# - Kill-then-relaunch is irreversible for in-flight work — this class of script
#   SHIPS DISABLED and is reviewed before its schedule goes live, because the
#   blast radius of a false-negative guard is a live session going down mid-task.
# - Log every decision (skipped/recycled/failed), not just failures — absence of
#   a recent recycle on a well-over-cap session is itself a signal for a
#   freshness check.
