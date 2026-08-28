#!/usr/bin/env python3
"""Deterministic backup: secret-scan (hard gate) -> commit -> push ->
verify remote HEAD == local HEAD via a fresh query (not the exit code) ->
fail-safe (loud alert, no retry) on mismatch.

Covers M2 (backup) — see ../docs/09-resilience.md

Exit codes: 0 success/no-op · 1 secret hard-gate hit · 2 config error ·
            3 local commit safe but remote sync unconfirmed

UNDEFINED BY DESIGN: `SECRET_PATTERNS` (a {name: compiled BYTES regex} mapping
— rb"..." patterns, because the scan runs over raw bytes) is yours to supply —
and see the recurring trap in the notes at the bottom before you write it.

⚠️ ILLUSTRATIVE, NOT DROP-IN. This carries the non-obvious decisions and
deliberately leaves environment-specific bodies unimplemented. It has not been
run in your environment and is not a maintained package.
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


def changed_files() -> list[tuple[str, str]]:
    """[(status, path)] of everything git would include — what .gitignore
    actually lets through, so the ignore file and the scanner stay two
    independent layers rather than one re-checking the other.

    Use the MACHINE format. `git add -A -n` prints human prose ("add 'x'",
    "remove 'x'") that is localisable and quotes unpredictably; parsing it is
    a guess about output intended for a person. `--porcelain -z` is a
    stability contract: NUL-separated records, no quoting, no localisation.
    """
    r = run_git("status", "--porcelain=v1", "-z", "--untracked-files=all")
    tokens = [t for t in r.stdout.split("\0") if t]
    out, i = [], 0
    while i < len(tokens):
        tok = tokens[i]
        status, path = tok[:2], tok[3:]
        if status[0] in ("R", "C"):
            i += 1  # rename/copy emits a second record: the ORIGINAL path
        out.append((status, path))
        i += 1
    return out


def scan_for_secrets(entries: list[tuple[str, str]]) -> dict[str, list[str]]:
    """{path: [pattern_names]} — non-empty means REFUSE. Key by filename, not a
    flat 'file: hit' list (which lets a consumer misattribute hits downstream).

    SCAN BYTES, NOT DECODED TEXT. `read_text(errors="ignore")` silently drops
    every byte that is not valid UTF-8, so a key inside a binary, a UTF-16
    file, or anything with an odd encoding can vanish between reading and
    matching — the scanner returns clean and the secret ships. Read bytes and
    write SECRET_PATTERNS as byte regexes (rb"..."), so what you match is what
    git will actually commit.
    """
    hits = {}
    for status, rel in entries:
        if "D" in status:
            continue  # deleted — there is no file to open, and nothing to leak
        p = REPO / rel
        if not p.is_file() or p.is_symlink():
            continue  # directories, submodule gitlinks, dangling links
        try:
            content = p.read_bytes()
        except OSError as e:
            # Unreadable file on the commit path is a REFUSAL, not a skip. A
            # scanner that silently passes what it could not read is not a gate.
            hits[rel] = [f"UNREADABLE: {type(e).__name__}"]
            continue
        matched = [name for name, pat in SECRET_PATTERNS.items() if pat.search(content)]
        if matched:
            hits[rel] = matched
    return hits


def main() -> int:
    if (err := check_remote()) is not None:
        print("ALERT: remote missing or drifted — refusing to sync.", file=sys.stderr)
        return err

    candidates = changed_files()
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
# - HOME-ROLLED PATTERNS ARE THE WEAK LINK. A hand-written regex set catches
#   the shapes you thought of and nothing else, and provider key formats change
#   without telling you. For anything you actually care about, run a maintained
#   scanner — Gitleaks, git-secrets, trufflehog — as the gate, and keep your own
#   patterns only for the house-specific shapes a general scanner cannot know
#   about (an internal token prefix, a particular file that must never be
#   committed). Two layers, one of them maintained by someone else.
# - Consider NOT doing the first push automatically: if the remote branch
#   doesn't exist yet, stop after the local commit and let a human verify the
#   remote/auth once — then automation takes over every run after.
