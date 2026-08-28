"""launchd resource limits + the two-launch-paths ulimit fix.

Covers M3 (resource hygiene) — see ../docs/09-resilience.md

THE TRAP
--------
A daemon launched by launchd gets its FD ceiling from the plist (the OS applies
it via setrlimit() before your code runs). But an interactive process launched
from a shell (tmux, ssh, terminal) inherits the *shell's* `ulimit -n` — usually
the OS default (256 on macOS), which the plist never touches because launchd
never spawned it. If your agent has *two* launch paths — a supervised daemon
AND a user-invoked CLI/TUI — you need two independent fixes.

PATH A — the launchd plist
--------------------------
Belongs in the generator if the plist is generated, not the installed file — a
"refresh if stale" mechanism will silently strip a hand-added block.

```xml
<key>SoftResourceLimits</key>
<dict>
    <key>NumberOfFiles</key>
    <integer>10240</integer>
</dict>
<key>HardResourceLimits</key>
<dict>
    <key>NumberOfFiles</key>
    <integer>10240</integer>
</dict>
```

- launchd applies these before exec, at spawn. The process can't raise its own
  ceiling past what launchd already granted — an in-code setrlimit() can only
  move the *soft* limit up toward the *hard* limit already set here, never past
  it.
- Set soft == hard deliberately, so the ceiling is fixed and known rather than
  something the process must remember to raise.
- Do NOT look for /proc/self/limits — it does not exist on macOS. Two service
  manager commands are commonly suggested instead, and both have caveats that
  are worth testing rather than trusting:

    launchctl print gui/$(id -u)/<service-label>   # no root needed
    launchctl procinfo <pid>                       # needs root on modern macOS

  `procinfo` is the deeper answer but is usually gated, so any verification
  step depending on it tends to get quietly skipped. `print` is the one you
  will actually run.

  Tested directly, on a disposable throwaway job: editing a plist's
  NumberOfFiles on disk *without restarting the service* left `launchctl
  print` still reporting the OLD value. So `print` reflects what launchd has
  loaded for the running instance — not the file you just edited. That is
  useful, and it is the opposite of what you might assume from a command that
  names a service rather than a pid. Assume nothing here; run the experiment
  on a throwaway job once and know for your own OS version.

  THE VERIFICATION THAT ACTUALLY SETTLES IT
  -----------------------------------------
  Have the process report its own limits, and pin the report to the process.
  At startup, write a stamp containing getrlimit(RLIMIT_NOFILE), the pid, and
  the process start time. To verify, read the stamp and confirm its start time
  matches `psutil.Process(pid).create_time()` exactly.

  The start-time match is the load-bearing part. Without it a stamp from a
  long-dead process whose pid has been recycled reads as current, and you have
  confidently verified a ceiling belonging to something that no longer exists.
  Give the stamp a freshness window too, and remember that window when you
  hand-check it — a stale-looking stamp is more often expiry than a bug.

  A note on getrlimit(), because it is easy to state this wrongly: called from
  inside the process it DOES report the kernel-enforced limits accurately. It
  is answering a narrower question — what this process ended up with — and
  cannot tell you WHY. It will not reveal that the plist you edited was never
  read because the service started from a different path. To verify a
  CONFIGURATION took effect, ask the service manager; to verify what a running
  process actually has, a pinned self-report is the strongest evidence you
  can get without root.

PATH B — the interactive/CLI entrypoint
---------------------------------------
Raise the soft limit in-process, at the very top of the command's main
function. That is the code below.

UNDEFINED BY DESIGN
-------------------
`_resolve_target_from_config` is environment-specific and is yours to supply.

⚠️ ILLUSTRATIVE, NOT DROP-IN. This carries the non-obvious decisions and
deliberately leaves environment-specific bodies unimplemented. It has not been
run in your environment and is not a maintained package.
"""


def apply_nofile_soft_limit(config=None) -> bool:
    """Best-effort raise of this process's own RLIMIT_NOFILE soft limit.

    Must NEVER raise — a denied setrlimit() or a missing `resource` module
    (Windows) must fail open, not block startup."""
    try:
        import resource
    except ImportError:
        return False  # non-POSIX platform

    try:
        # INSIDE the guard, deliberately. This reads config — a file that can
        # be missing, malformed, or on a path that raises. The docstring above
        # promises this function never raises, and a call sitting outside the
        # try quietly breaks that promise: a bad config file would abort
        # startup, which is precisely the failure mode "fail open" exists to
        # prevent. Any line that can raise belongs under the guard, including
        # the ones that look like plain lookups.
        target = _resolve_target_from_config(config)  # e.g. 4096, from a config knob
        if target is None:
            return False  # explicit opt-out (target set to 0/false/null)

        soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
        if soft == resource.RLIM_INFINITY or soft >= target:
            return False  # already fine — don't lower anything
        new_soft = target if hard == resource.RLIM_INFINITY else min(target, hard)
        if new_soft <= soft:
            return False  # hard limit already caps us below target
        resource.setrlimit(resource.RLIMIT_NOFILE, (new_soft, hard))
        return True
    except Exception:
        return False  # sandboxed/denied — fail open, never block the service


def cmd_chat(args):
    # Call this FIRST, before anything opens a file handle or socket —
    # every dispatch path that reaches this entrypoint needs the same floor.
    try:
        apply_nofile_soft_limit()
    except Exception:
        pass

    ...  # TODO: implement — this is load-bearing, see note below
    # (rest of the interactive entrypoint)


# NOTES on Path B
# ---------------
# - Raises the *soft* limit only, up to the shell's inherited hard limit — it
#   claims headroom that already exists but wasn't claimed; it can't create
#   headroom past the hard ceiling.
# - Never lowers an existing higher soft limit (the `soft >= target` guard), so
#   calling it twice is a no-op, not a downgrade.
# - If a shared function serves both a "server" entrypoint and the plain
#   interactive one, wire it into BOTH call sites explicitly — the exact gap
#   this closes is a daemon path that had the plist while the interactive path
#   was never touched.
