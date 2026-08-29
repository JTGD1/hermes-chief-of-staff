# 15 — Upstream drift

By the end of this you will have a scheduled process that tells you which upstream fixes you are missing, ranks them by risk separately from difficulty, and never merges anything without you.

🤖 **DELEGATE** the build. 👤 **YOU** approve every cherry-pick.

---

## The problem

The day you customise or fork the software your agent runs on, you stop receiving upstream's fixes. Not the features - you probably do not want those - but the **security patches, resource leaks and correctness fixes you would never think to look for.**

Drift is silent by construction. Nothing errors. Your agent keeps working. Meanwhile a memory leak was fixed upstream eight months ago and you are still running the version with it, and when it finally takes your machine down you will spend two days diagnosing a bug that was solved before you hit it.

A fork a year old is routinely a few thousand commits behind. You cannot read a few thousand commits, and "I'll check periodically" is not a control.

---

## What to build

Three pieces. Detection is automated; the merge never is.

### 1. A customization map

Before you can triage anything you need a record of **what you changed and why**. One file: the paths you have modified, what the change does, and what would break if upstream's version replaced yours.

The customization map is the piece people skip, and the piece that makes the rest work. Without it, every incoming commit requires re-deriving whether it collides with something you care about. With it, collision detection is mechanical.

Write it when you make the change, not later. Reconstructed six months on, it is a guess.

### 2. A fix-class scanner

A scheduled job - weekly is right - that fetches upstream and classifies new commits, ignoring everything that isn't a fix.

**Categories worth keeping:** security, resource (leaks, exhaustion, limits), correctness bugs, performance. **Everything else is noise:** features, refactors, docs, cosmetics, dependency bumps with no security content.

Have it mail you the delta. Expect the first run to return a backlog in the hundreds - that is the point, and it is the only time you will look at that list, so budget an afternoon.

**Security commits are shown in full, never truncated.** A summarised security commit is a security commit you did not read.

### 3. A two-axis classifier

Classification is the part that matters, and getting it wrong is how a fork gets quietly weakened.

The obvious approach scores each commit on one axis - *can I merge this cleanly?* - and that single label then does duty for both "is it easy" and "is it safe." **They are unrelated questions.** Score them separately and never collapse them:

| | **SAFE** | **ESCALATE** |
|---|---|---|
| **CLEAN** (merges without conflict) | Take it under normal review | **Read every line before taking** |
| **CONFLICT** (touches your changes) | Manual merge, ordinary care | Manual merge, adversarial review |

> **Mergeable is not safe.** A commit that applies without a single conflict can still narrow a security control — and because it is clean, it is the one you take without looking.
>
> This is not hypothetical. A commit categorised as a routine security fix, applying with no conflicts, turned out on inspection to *narrow* an exfiltration guard in a way that let a specific invocation form bypass it. Nothing about "clean" would ever have surfaced that. Reading it did.

**Escalate on any of these**, regardless of how cleanly it merges:

- Touches a security-sensitive path - auth, scopes, allowlists, sandboxing, network egress
- The diff **narrows** a check rather than widening one: a pattern gets more specific, a condition gains an exception, a guard gains an early return
- Unknown or unusual provenance
- The commit message and the diff tell different stories

---

## The discipline around taking one

**Verify security-relevant commits empirically before merging.** Not by reading the message, and not by reading the diff alone - construct the input the guard is supposed to catch and confirm the patched version still catches it. That re-test is [testing](11-testing.md)'s rule applied to someone else's code: test the mechanism, not the claim about it.

**One at a time, with the suite green between each.** A batch that breaks something gives you no signal about which commit did it. Batch size is also why [testing](11-testing.md) comes first: *"cherry-pick under review, testing each"* is meaningless advice without a test command.

**Reject with a reason, and write it down.** A commit you decided not to take will reappear in every subsequent delta forever unless you record the decision. Keep a triage state file: what you have seen, what you took, what you rejected and why.

**Track what you have already triaged.** Otherwise every run re-presents the same backlog and you stop reading it - which is the actual failure mode, not any individual missed fix.

---

## The strategic question, deferred

Selective cherry-picking has a ceiling. Eventually the honest choice is between a large catch-up effort - heavy, conflict-prone against your customisations - and **shrinking the customisation surface** so the fork can track upstream closely.

Do not decide this early. Run the scanner for a couple of months first and let the data answer it: how much are you actually taking, and where do the conflicts cluster? If they cluster in two files, those two files are the decision. If they are everywhere, you have written a different product and should stop pretending otherwise.

---

🤖 **HERMES** - paste into Hermes' own interactive session:

```text
Build an upstream drift process in three parts.

1. A CUSTOMIZATION MAP: a single file recording every path where we diverge
   from upstream, what the change does, and what breaks if upstream's version
   replaces ours. Seed it from the current diff against upstream; flag any
   divergence you cannot explain rather than guessing at a rationale.

2. A WEEKLY SCANNER: fetch upstream, classify new commits into
   security / resource / bug / perf, discard features and cosmetics, and mail
   me the delta. Show security commits IN FULL - never truncated, never
   summarised. Keep a state file of what has already been triaged so each run
   shows me only what is new.

3. A TWO-AXIS CLASSIFIER: score every commit on mergeability (CLEAN /
   CONFLICT) and on risk (SAFE / ESCALATE) as SEPARATE fields. Never collapse
   them into one label - a clean merge is not a safe merge.

   Escalate on any of: touches a security-sensitive path; the diff NARROWS a
   check rather than widening one; unknown provenance; the commit message and
   the diff disagree.

Then STOP. You do not merge anything. Every cherry-pick comes to me
individually, with the diff, your two-axis score, and your reasoning. For
anything scored ESCALATE, verify empirically first - construct the input the
guard exists to catch and confirm the patched version still catches it - and
show me that result alongside the diff.
```

---

## Next
**Run now:** the prompt inline in this document, on whatever cadence you settle on.

**Go to:** [16 — Starter pack](16-starter-pack.md) - sixteen things worth building, and the trap inside each one.
