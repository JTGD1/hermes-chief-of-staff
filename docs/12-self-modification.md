# 12 — Self-modification

By the end of this you will know which of your agent's own files it may edit freely, which it may not, and what sits between its judgement and anything permanent.

🤖 **DELEGATE** the build. 👤 **YOU** own the boundary - this one is not delegable.

---

## The thing to get right

A good agent framework will include some form of self-improvement: a background pass that notices what it learned and writes it into its own notes and skills. Self-distillation is a genuine feature. An agent that distils what it worked out about debugging into its debugging skill gets better at debugging, and you did not have to do anything.

It is also the least supervised write path in your entire system. It runs on its own, in every session, and produces no output you routinely read.

The distinction that resolves it is not *how much* self-editing to allow, but **what kind of file** is being edited.

---

## Knowledge versus constraints

**Knowledge artifacts** describe the world: how a subsystem behaves, what went wrong last time, which command actually works. An agent improving these is the loop working as intended. Leave them open.

**Constraint artifacts** govern the agent: how it verifies a claim, when it must stop and ask you, what it may send and to whom, how it represents you in writing. An agent editing these is editing its own limits - a different act in kind, even when every individual edit is accurate and well-meant.

The test is not the content of the edit but the consequence: *if this file were subtly wrong, would I find out?* A wrong fact in a debugging note surfaces the next time it is wrong. A wrong line in the skill that governs how it verifies claims degrades everything downstream and looks exactly like normal operation.

👤 **Draw the list explicitly and write it down.** A principle without an artifact is not a control - someone will need to know, at 2am, whether a given file is on the list, and "we agreed the safety-relevant ones" will not answer it. Start here and adapt:

- Anything governing verification or what counts as evidence
- Anything governing approval gates and what needs your sign-off
- Anything governing send rules, recipients or scopes
- Anything governing how it represents you in writing to other people
- Anything governing what context gets loaded - retrieval shapes every judgement downstream, so poisoned recall influences behaviour without ever touching a governing file

Cost governance is not on this list. Being wrong about model pricing is expensive, not unsafe.

---

## The gate

Where a model decides what is true and writes it somewhere permanent, put a deterministic check between the deciding and the writing. Two stages:

**Stage A (model).** Reviews recent work, proposes candidates. **It has no write access to the target at all** - not "instructed to write elsewhere", but structurally unable to reach it. If it retains a general file-write tool, an instruction to use the staging file is a request, not a control.

**Stage B (deterministic, no model).** Reads the staged candidates, verifies each, commits or holds.

What Stage B checks, in priority order:

1. **Provenance.** Every candidate carries a pointer to where it came from - session identifier, message identifier, and a verbatim quoted span. The gate confirms the pointer resolves and the span is genuinely present at that location. That resolution step is the check that catches fabrication, and the only one that does.
2. **Target binding.** The cited source must be about *this* target. A pointer that resolves to a real approval for something else is the harder failure, because it survives verification. Requiring the target to appear in the same message as the affirmation, or the one immediately before it, closes most of it.
3. **Policy.** Nothing marked do-not-record.
4. **Duplication.** Not already present.

Anything that fails any check is **held for your review** and never auto-committed. Anything targeting a constraint artifact is held unconditionally, regardless of how strong its provenance is - there the risk is self-modification of the control, not the accuracy of any single edit.

> **A record with an unverifiable pointer is worse than no record.** It looks like an audit trail while being unverified self-attestation. If you cannot check the citation, do not store the claim as though you could.

---

## The held queue is a new failure surface

An item held for review that nobody reviews is an item silently dropped. Surface the held count somewhere you already look - the daily health digest is the natural home. Zero held is silent; a non-zero or growing queue is visible.

---

## Verification for this specific control

Ordinary tests are not enough here. Two things must be proven behaviourally:

**The gate holds.** Stage a fabricated candidate with a plausible-but-nonexistent provenance pointer and confirm it is held *by name*. Then - and this is the strong version - remove the gate, run the same candidate, and watch the fabricated fact actually land in the target file. Confirm it is there. Restore the gate. A test asserting the gate would have caught it is weaker than the file on disk containing the thing it exists to prevent.

**The knowledge path still works.** Having removed the model's write access, confirm a legitimate knowledge-skill improvement still lands end to end, with filesystem evidence. Otherwise you will discover in three months that you silently disabled the feature you meant to preserve.

---

## Two traps

**The off-switch that isn't.** Disabling the loop by setting a configuration value is only as structural as your ability to write that value. If the agent can edit that config in normal operation, the off-switch is reversible by the thing it disables. And a configuration change read at process initialisation is inert on every already-running process - the loop will keep firing in the session that disabled it, sometimes for hours. Verify against a fresh process, behaviourally.

**The second write path.** A gate on one write mechanism does not cover a second mechanism reaching the same files. Enumerate every path by which the target can be written, then choose: one enforcement point, or two that will inevitably drift apart. Prefer removing the second path over guarding it.

---

## Auditability

Some frameworks deliberately isolate the self-improvement pass from the session record, so its activity does not contaminate the conversation history. Reasonable, and it means the loop leaves **no durable trace of what it changed**.

No durable trace is worse than merely being ungated: you cannot audit it, roll it back, or notice it drifting.

The cheap fix is version control. If the artifacts it writes to live in a repository with regular commits, the history exists whether or not the loop reports - and a question like *what has it changed in the last week, and does any of it touch the constraint list* becomes a diff rather than an investigation.

---

## Build it

🤖 **HERMES** - paste into Hermes' own interactive session. The reasoning above is what makes this safe to run; do not lift the prompt out of the chapter.

```text
Build a two-stage gate between anything you judge to be true and anything that
lands in durable memory. Report your plan before writing code.

STAGE A - PROPOSE (model). Reviews recent sessions and proposes candidate
facts. It must have NO write access to the memory files at all - not an
instruction to write elsewhere, but structurally unable to reach them. Its
only output is append-only lines in a staging file.

Every candidate must carry: the target it wants to write to, the proposed
text, and a PROVENANCE POINTER - session id, message id, and the verbatim
quoted span it is drawn from.

STAGE B - VERIFY AND COMMIT (deterministic code, no model). For each
candidate, check that:
  1. The cited session and message actually exist.
  2. The quoted span is genuinely present in that message, byte-for-byte.
  3. The target of the change appears in the same message as the
     authorisation, or the one immediately before it - a pointer that resolves
     to a real approval FOR SOMETHING ELSE is the failure that survives naive
     checking.
Anything failing any check is HELD, by name, in a queue I can read. Never
auto-committed, never silently dropped.

FAIL CLOSED. Verify every candidate BEFORE committing any of them. If
anything raises mid-run, commit nothing, report FAIL CLOSED, and leave the
staging file intact so the run is resumable.

IDEMPOTENCY. A restart must not double-commit. Carry the (session, message,
target) key in the committed record itself so the check reads from one source
of truth, rather than adding a second store that can drift from the first.

CONSTRAINT ARTIFACTS ARE OUT OF SCOPE. Knowledge files are a valid target.
The files governing how you verify claims, when you must stop and ask me, and
what you may not do are NOT - those are held for my review regardless of how
good the proposed edit is.

Then prove it, and I want the artifacts not the summary:
  - Stage a fabricated candidate with a plausible-but-nonexistent pointer.
    Show me it held BY NAME.
  - Remove the gate, run the same candidate, and show me the fabricated fact
    actually sitting in the target file. Restore the gate, show it gone.
  - Crash the run mid-batch for real. Show me nothing partial was committed
    and the staging file survived.
```

The reference shape is in [`provenance_gate.py`](../skeletons/provenance_gate.py) - read it alongside this, because it carries the two-phase control flow that makes "fail closed" true rather than claimed.

---

## Next
**Run now:** the prompt above - after reading the whole chapter, not instead of it.

**Go to:** [13 — Untrusted input](13-untrusted-input.md) - prompt injection, handled structurally rather than by asking nicely.
