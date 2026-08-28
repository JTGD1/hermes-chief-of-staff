"""
Provenance gate for self-written memory and skills.

Illustrative skeleton. Structure and the non-obvious bits, not drop-in code.

Maps to: docs/11-self-modification.md

THE SHAPE
---------
Two stages, and the split is the whole point.

  Stage A (model)  proposes candidates -> writes to a STAGING file only.
                   It holds NO write access to the target. Not "instructed
                   to write elsewhere" — structurally unable to reach it.
                   If Stage A retains a general file-write tool, this gate
                   is decorative.

  Stage B (this)   deterministic, no model. Verifies each candidate and
                   either commits it or holds it. Never both.

WHY PROVENANCE IS THE PRIMARY CHECK
-----------------------------------
A policy scan catches disallowed content. A duplicate check catches
redundancy. NEITHER CATCHES FABRICATION — a plausible, novel, policy-clean
invention passes both and lands in the file every future decision reads.

Provenance is the only check that asks the question that matters: did this
actually happen. Everything else is secondary.

TARGET BINDING IS THE HARD PART
-------------------------------
A pointer that resolves to a real affirmation about SOMETHING ELSE survives
naive verification. That failure is worse than a dead pointer, because it
looks clean. The adjacency rule below is a floor, not a solution — it does
not close the case of one affirmation answering two named targets in a
single message. Know that limit; do not pretend it is closed.

UNDEFINED BY DESIGN
-------------------
  resolve_span()          reads your session store; only you know its shape
  load_constraint_list()  your explicit list of constraint artifacts
  DO_NOT_RECORD_PATTERNS  your policy patterns
  commit_to_target()      the only write path to the real files
  surface_held_count()    routes into your health digest

⚠️ ILLUSTRATIVE, NOT DROP-IN. This carries the non-obvious decisions and
deliberately leaves environment-specific bodies unimplemented. It has not been
run in your environment and is not a maintained package.
"""

import json
from dataclasses import dataclass
from pathlib import Path

STAGING = Path("~/agent/staging/candidates.jsonl").expanduser()
HELD = Path("~/agent/staging/held.jsonl").expanduser()

# Adjacency window for target binding: the target must appear in the same
# message as the affirmation, or the one immediately before it. Widening
# this weakens the binding — do not widen it to make a candidate pass.
BINDING_WINDOW = 1


@dataclass
class Candidate:
    target_file: str        # where this wants to be written
    claim: str              # the fact or edit itself
    session_id: str         # provenance: which session
    message_id: str         # provenance: which message
    quoted_span: str        # provenance: verbatim text, not a paraphrase
    target_id: str          # what this claim is ABOUT


def verify(cand: Candidate, constraint_files: set[str]) -> tuple[bool, str]:
    """Return (may_auto_commit, reason). Order matters — cheapest and most
    decisive first. Any failure holds; nothing 'mostly passes'."""

    # 0. Constraint artifacts are held unconditionally, however strong the
    #    provenance. Here the risk is self-modification of the control, not
    #    the accuracy of one edit. This check comes FIRST so that no amount
    #    of good provenance can talk its way past it.
    if cand.target_file in constraint_files:
        return False, "target is a constraint artifact — always held"

    # 1. Provenance resolves.
    span = resolve_span(cand.session_id, cand.message_id)  # noqa: F821
    if span is None:
        return False, "provenance pointer does not resolve"

    # 2. Provenance MATCHES. A pointer to a real message proves nothing if
    #    the quoted text is not actually in it. Compare verbatim.
    if cand.quoted_span not in span.text:
        return False, "quoted span not present at cited location"

    # 3. Target binding. The cited source must be about THIS target.
    if not _target_is_adjacent(cand, span):
        return False, "cited source is not about this target"

    # 4. Policy.
    if _matches_any(cand.claim, DO_NOT_RECORD_PATTERNS):  # noqa: F821
        return False, "matches do-not-record policy"

    # 5. Duplication.
    if _already_present(cand):
        return False, "already recorded"

    return True, "verified"


def _target_is_adjacent(cand: Candidate, span) -> bool:
    """Target id must appear in the affirming message or the one immediately
    before it.

    KNOWN GAP, stated rather than hidden: a single affirmation answering two
    named targets in one message binds to both. Narrow, real, unclosed.
    """
    # TODO: implement — this is load-bearing. Walk back BINDING_WINDOW
    # messages in the same session and test for cand.target_id.
    ...


def _matches_any(text: str, patterns) -> bool:
    # TODO: implement — this is load-bearing.
    ...


def _already_present(cand: Candidate) -> bool:
    # TODO: implement — this is load-bearing.
    ...


def main() -> int:
    # No staging file is a normal state, not an error — Stage A may simply
    # have had nothing to propose. Do not crash on a quiet night.
    if not STAGING.exists():
        print("committed=0 held=0 (no staging file)")
        return 0

    constraint_files = load_constraint_list()  # noqa: F821

    # PHASE 1 — VERIFY EVERYTHING BEFORE COMMITTING ANYTHING.
    #
    # The obvious implementation verifies and commits in one loop. Do not.
    # An exception on candidate 7 leaves candidates 1-6 already written and
    # the staging file un-cleared, so the next run re-commits them. That is a
    # partial write — precisely what "fail closed" is supposed to make
    # impossible. A gate whose own control flow can leave the target
    # half-updated is not a gate.
    to_commit, to_hold = [], []
    try:
        for line in STAGING.read_text().splitlines():
            if not line.strip():
                continue
            cand = Candidate(**json.loads(line))
            ok, reason = verify(cand, constraint_files)
            (to_commit if ok else to_hold).append((cand, reason))
    except Exception as exc:
        # Nothing has been written. Leave staging intact so the run is
        # retryable once the cause is fixed, and make the failure loud.
        print(f"FAILED during verification — nothing committed: {exc}")
        return 2

    # PHASE 2 — write. Held items FIRST: if this phase dies we would rather
    # have recorded too much for review than have silently dropped something.
    # An item held for review that nobody reviews is an item discarded — the
    # same failure this gate exists to prevent, arriving by another door.
    try:
        with HELD.open("a") as fh:
            for cand, reason in to_hold:
                fh.write(json.dumps({**cand.__dict__, "held_reason": reason}) + "\n")

        for cand, _ in to_commit:
            commit_to_target(cand)  # noqa: F821
    except Exception as exc:
        # Staging is deliberately NOT cleared. A partial commit is possible
        # here, so the run must be replayable — which is why
        # commit_to_target() has to be idempotent. See the notes below.
        print(f"FAILED during write — staging left intact for replay: {exc}")
        return 2

    STAGING.unlink()                        # consumed; never replayed
    surface_held_count(len(to_hold))        # noqa: F821  -> health digest

    print(f"committed={len(to_commit)} held={len(to_hold)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


# ---------------------------------------------------------------------------
# NOTES — the parts that are easy to get wrong
#
# FAIL CLOSED. Any error anywhere in this file means nothing is committed.
# A gate that crashes halfway and leaves a partial write is worse than one
# that never ran.
#
# COMMIT MUST BE IDEMPOTENT. Phase 2 can die partway. The run is then
# replayed with staging intact, so commit_to_target() will see candidates it
# has already applied. Make re-applying a no-op rather than a duplicate.
#
# THE STAGING FILE IS CONSUMED, NOT ARCHIVED IN PLACE. Leaving processed
# candidates where a later run can re-read them will eventually re-commit
# something you held.
#
# HELD ITEMS PERSIST ACROSS RUNS. Load, merge, save — and de-duplicate by a
# stable fingerprint, or the same held item accumulates every night until
# the queue is unreadable and you stop looking at it.
#
# VERIFYING THIS GATE. Two things must be proven behaviourally, not by unit
# test:
#   (a) Stage a fabricated candidate with a plausible-but-nonexistent
#       pointer. Confirm it is held BY NAME. Then remove the gate, run the
#       same candidate, and watch the fabricated fact actually land in the
#       target file. Confirm it is there. Restore the gate. That is the
#       strong form — proving the harm, not asserting it would have been
#       caught.
#   (b) Confirm a LEGITIMATE knowledge-artifact edit still lands end to end,
#       with filesystem evidence. Having removed Stage A's write access, it
#       is entirely possible to have silently disabled the feature you meant
#       to keep.
#
# THIS GATE'S OWN AUDIT TRAIL. If Stage A runs in an isolated context whose
# activity is not persisted to your session store, this gate's records may
# land in the same blind spot. Check where they actually write. A gate whose
# output cannot be found later is not an audit trail.
# ---------------------------------------------------------------------------
