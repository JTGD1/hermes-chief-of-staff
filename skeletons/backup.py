#!/usr/bin/env python3
"""Deterministic backup: secret-scan (hard gate) -> commit -> push ->
verify remote HEAD == local HEAD via a fresh query (not the exit code) ->
fail-safe (loud alert, no retry) on mismatch.

Covers M2 (backup) — see ../docs/09-resilience.md

Exit codes: 0 success/no-op · 1 secret hard-gate hit · 2 config error ·
            3 local commit safe but remote sync unconfirmed

UNDEFINED BY DESIGN: `SECRET_PATTERNS` (a {name: compiled_regex} mapping) is
yours to supply — and see the recurring trap in the notes at the bottom before
you write it.
"""

import subprocess, sys
from pathlib import Path

REPO = Path("<repo-path>")
EXPECTED_REMOTE = "<exact-expected-remote-url>"  # byte-for-byte match required
BRANCH = "main"


def run_git(*args, check=True):
    return subprocess.run(["git", "-C", str(REPO), *args],
                          capture_output=True, text=True, check=check)


def check_remote() -> int | None:
    """Refuse to sync to anything other than the one pre-verified remote."""
    r = run_git("remote", "get-url", "origin", check=False)
    if r.returncode != 0 or r.stdout.strip() != EXPECTED_REMOTE:
        return 2
    return None


def staged_files() -> list[str]:
    """Dry-run listing — what .gitignore actually lets through, so the ignore
    file and the scanner are two independent layers, not one re-checking the other."""
    r = run_git("add", "-A", "-n")
    return [l.split("'", 1)[1].rsplit("'", 1)[0] for l in r.stdout.splitlines() if "'" in l]


def scan_for_secrets(paths: list[str]) -> dict[str, list[str]]:
    """{path: [pattern_names]} — non-empty means REFUSE. Key by filename, not a
    flat 'file: hit' list (which lets a consumer misattribute hits downstream)."""
    hits = {}
    for rel in paths:
        content = (REPO / rel).read_text(errors="ignore")
        matched = [name for name, pat in SECRET_PATTERNS.items() if pat.search(content)]
        if matched:
            hits[rel] = matched
    return hits


def main() -> int:
    if (err := check_remote()) is not None:
        print("ALERT: remote missing or drifted — refusing to sync.", file=sys.stderr)
        return err

    candidates = staged_files()
    if candidates:
        secret_hits = scan_for_secrets(candidates)
        if secret_hits:
            # HARD GATE: refuse-on-hit. Nothing staged/committed/pushed.
            # No override path — a human resolves this.
            print("ALERT: secret-shaped content detected — commit ABORTED.", file=sys.stderr)
            for path, patterns in secret_hits.items():
                print(f"  {path}: {patterns}", file=sys.stderr)
            return 1

        run_git("add", "-A")
        run_git("commit", "-m", f"backup: {len(candidates)} file(s) changed")

    push = run_git("push", "origin", BRANCH, check=False)
    if push.returncode != 0:
        print(f"ALERT: push failed — local commit safe, remote stale:\n{push.stderr}", file=sys.stderr)
        return 3

    # THE ACTUAL PROOF: query the remote's ref directly (uncached) and
    # byte-compare to local HEAD. A push exit code of 0 is not enough.
    local_head = run_git("rev-parse", "HEAD").stdout.strip()
    ls_remote = subprocess.run(
        ["git", "ls-remote", EXPECTED_REMOTE, f"refs/heads/{BRANCH}"],
        capture_output=True, text=True,
    )
    # Empty output is the case that matters most and the one a naive
    # .split()[0] turns into an IndexError traceback: unreachable remote,
    # expired auth, or a branch that does not exist there. Those are exactly
    # the conditions this check exists to catch, so they must produce the
    # designed ALERT — not a stack trace that a cron wrapper may swallow.
    fields = ls_remote.stdout.split()
    if not fields:
        print("ALERT: could not read remote HEAD — ls-remote returned nothing. "
              f"stderr: {ls_remote.stderr.strip() or '(empty)'}")
        return 3
    remote_head = fields[0]

    if remote_head != local_head:
        # FAIL-SAFE ON MISMATCH — urgent, never "probably fine."
        print(f"ALERT: push reported success but remote HEAD ({remote_head}) "
              f"!= local HEAD ({local_head}) — off-box copy NOT confirmed.", file=sys.stderr)
        return 3

    print(f"committed & pushed — off-machine verify CONFIRMED: {local_head}")
    return 0


if __name__ == "__main__":
    sys.exit(main())


# NOTES
# -----
# - `git ls-remote` is a fresh network round-trip against the remote's real ref
#   table — the only step here that is external proof of what landed.
#   Everything before it (commit, push exit code) is local state or a return
#   code that can lie.
# - The scan runs against the dry-run staged list, not a full-tree scan and not
#   a re-derivation of .gitignore — that keeps the two layers independent.
# - Refuse-on-hit has no override baked in. A hit is a human decision (rephrase
#   the source, or an explicitly-named allowlist entry) — never an automatic
#   bypass. RECURRING TRAP: if you paste a literal example of your own
#   secret-shaped pattern into a comment or docstring in this codebase, the
#   scanner triggers on itself; fix it in the source text, don't broaden the
#   scanner's exceptions.
# - Consider NOT doing the first push automatically: if the remote branch
#   doesn't exist yet, stop after the local commit and let a human verify the
#   remote/auth once — then automation takes over every run after.
