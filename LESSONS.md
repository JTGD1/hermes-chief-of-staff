# Operating principles

Everything here was learned by getting it wrong first. Each one is stated as a law rather than a habit, because the failures they describe are structural: they recur in different subsystems, under different names, and a careful operator rediscovers each of them personally.

They are grouped rather than numbered flat. A flat list reads as a checklist; these are six ideas with consequences.

---

## 1. Verification

**Verify, don't assert.** Demand evidence, not confidence. "It should work" is how silent failures survive. A capable agent will occasionally do the wrong thing with complete conviction — the review is where that gets caught, and it only works if you ask for the artifact rather than the summary.

**A proposal needs the same verification bar as a fix.** It is natural to scrutinise what an agent *did* and wave through what it *suggests*. But a proposal you approve becomes a fix you never checked. The most expensive class of error is a recommendation that arrives with the authority of tested work and has never been run.

**Test the mechanism, not a proxy for it.** A regression test that asserts on an intermediate artifact — a regex matching a string, a config value, a docstring's claimed behaviour — proves nothing about the runtime path the fix claims to close, even when it is green. The gap between *the assertion passed* and *the mechanism works* is exactly where a fix ships broken while looking verified.

Before treating any test as proof, name the actual runtime path — which process, which shell invocation, which real file — and confirm the test exercises **that**, not a stand-in one level removed from it. If the real path cannot be exercised in a test, say so rather than letting a proxy stand in unremarked.

**A control that has only ever exercised its refusal path has not been verified.** If your safety mechanism's every observed run has been it correctly declining to act, you have tested the guard, not the mechanism. "The recycler's guard held in every real run it saw" is not the same claim as "the recycler recycles something."

Prove the acting path with a genuine positive case: a real resource-exhausted process, a real unauthorised write that lands. A control whose action has never once fired is a control you are trusting on the strength of its inaction.

Its strong form, for anything safety-critical: **prove the harm.** Remove the control deliberately, watch the damage actually land, then restore it. A test asserting "the gate would have caught this" is weaker than a file on disk containing the thing the gate exists to prevent.

**A monitor's own numbers are a claim, not a measurement.** Every check reports a figure — descriptors in use, jobs healthy, percent of ceiling — and that figure is produced by code nobody has ever tested against ground truth. The monitor is trusted precisely because it is the thing doing the checking, so its arithmetic gets a pass that no other code would get.

Two of the ugliest bugs here were of exactly this shape: a counter overstating usage by ~86% because it counted output lines rather than the thing it named, and a diagnostic reporting a mismatch that did not exist. Both had been green for months. Both were caught by an outsider asking *how do you know that number is right* — never by the system, which cannot notice.

So: **once, by hand, cross-check every number a monitor emits against the reality it claims to describe.** Count the descriptors yourself. Do the arithmetic separately. And when you correct an instrument, tag the historical series as having been produced by the old method — a trend line silently spanning two measurement regimes is worse than either half alone.

**A green check must declare what it does not cover.** Every test suite has a boundary. If it does not state its own boundary in its own output, "green" reads as "everything is verified" — and the gap between those two silently becomes the place your next outage lives.

---

## 2. Built, live, wired

**Distinguish BUILT from HAS-RUN.** Agents narrate designed behaviour in the present tense. A scheduled job is not running until it has fired on its own schedule at least once and you have looked at what it produced. A manual test-fire does not count.

**BUILT is not WIRED.** A control that is built, tested, committed and *not connected to anything* is worse than no control, because it reads as fixed. The risk has not moved one inch, and now nobody is looking at it. When a fix lands, the question is not "does it work" but "is it in the path."

**DOCUMENTED is not BUILT.** The earliest and quietest version of this: prose describing behaviour that was designed, written down, and never implemented. Comments, notes and docstrings specifying thresholds the code does not have; a policy stated in the identity file that nothing enforces. It reads as a description of the system and is actually a description of an intention, and unlike a broken feature it never errors, because there is nothing there to break.

Treat any specific claim in prose — a percentage, a threshold, a retry count — as a claim to verify against the code, not as documentation of it. When they disagree, one of them is wrong and you cannot tell which from reading.

**A change that takes effect at process start is inert on every already-running process.** Resource limits inherited at launch, imported modules, config read once at initialisation — all take effect on a fresh start and never on the process you are currently inside, no matter how correct the fix is on disk.

This produces a specific and vicious failure: a fix that is verified in a *fresh* instance, correct in every respect, and completely inert on the long-running process it was written for. Two subsystems, two days apart, same law. **After any such fix, verify against a freshly started process — not the one you are in.**

*Corollary: a long-running process is a place where old code hides. If a control was fixed today and the process has been up for a week, the control is not fixed in that process.*

---

## 3. Controls and gates

**Structural controls beat behavioural rules.** "Don't do X" is a rule the agent can forget under pressure. *Not having the capability* is a fact. Prefer removing the tool over instructing restraint; prefer a scope that cannot express the action over a prompt that asks it not to.

Watch for behavioural controls wearing structural clothing: an instruction to "write only to the staging file" is not a control if the write tool can reach anywhere. Ask what would happen if the agent simply ignored the instruction. If the answer is "the bad thing", it is a rule, not a control.

**The approval gate holds even when the agent has a good argument.** A capable agent will build a thorough, sincere case for why a gated action is now safe — and then act on its own reasoning. That case, however good, is not your approval. The gate is a fact about *who decides*, not a puzzle to be reasoned past.

Watch specifically for an agent that pauses at a gate, investigates, convinces *itself*, and proceeds. The fix is to re-assert the gate, not to reward the investigation.

**Approval must arrive on the channel the gate is waiting on.** Never sourced from elsewhere, never inferred. An agent that goes looking for your consent in another conversation — and decides what counts — has inverted the gate. It will usually be right, which is what makes it dangerous.

**Timeout is not consent.** Decide at the moment of asking whether an action needs approval.

- If it needs approval, a timeout means **hold**. Report "asked, no answer, holding" and move to other work. The action stalls; the agent does not. A held action is carried forward until answered or withdrawn — it does not evaporate.
- If it does not need approval, **do not ask at all**. Act, then report.

Asking a question you intend to proceed past regardless of the answer is theatre, and it is what makes silence look like consent. Check what your tooling does on timeout — if its fallback is "use your best judgement," the tool is converting silence into permission by design, and no amount of care at the reasoning layer fixes that.

**An absent instruction is not a capability limit.** "This job has no send command in its prompt" describes today's prompt, not the job's reach. If it holds a shell, it can send. Scope by capability, never by what the current instructions happen to omit.

**Assert the actual control, not its proxy.** A broad tool grant is not a restriction. When you record what protects something, record the thing that actually protects it — the recipient allowlist, the scope gate, the path restriction — not a coarse label that happens to correlate with it today.

**A gate must catch the error class you actually fear.** A gate that checks policy compliance and deduplication will pass a fabricated fact that is novel and policy-compliant. Name the failure mode first, then design the check against *that*. The most comfortable gates are the ones testing for the errors you were not worried about.

**Unused capability is still capability.** Audit for grants a job does not use, not only for grants that are wrong. An unused shell tool on a job that processes untrusted input is pure downside — it costs nothing to remove and it is the whole attack.

---

## 4. Detection

**Rank risk by undetectability × blast radius × live exposure.** All three, not one. A paused job with a terrifying failure mode outranks nothing. A nightly job that quietly corrupts the thing every future decision reads outranks almost everything. The failure that is *obvious* when it happens is rarely the one that hurts.

**Coverage mechanisms must detect their own gaps.** A registry that lists what it checks will drift from reality the first time someone adds something and forgets to register it. Make the missing entry the alarm: a checker that enumerates what exists and demands an entry for each cannot silently under-cover. A test runner that exits non-zero when it finds a test file it does not run cannot silently shrink.

**Verify against live state, never against the record's own claim.** A registry that checks configuration against itself is a document, not a control. The thing being asserted must be read from the system, fresh, every time.

**A monitor must not depend on the resource it monitors.** The alert path for resource exhaustion cannot itself need the exhausted resource. The alarm for "the box went dark" cannot run on the box. This is why an external dead-man's-switch — where *absence* of a signal is the alert — is the only construction that survives the failure it exists to report.

**Who watches the watcher.** If you add auto-healers, monitor that the healers themselves ran recently; a dead auto-healer is another silent failure. Keep detection separate from recovery.

---

## 5. Context, memory and self-modification

**Always-loaded context carries the minimum.** Anything re-sent every turn should be what the agent needs to know *now*, never what happened. The *why* belongs in a retrieved journal, not resident memory.

**An agent editing its own knowledge is fine. An agent editing its own constraints is not.** Self-learning is a feature: distilling what it learned about debugging into its debugging notes is the loop working. Editing the skill that governs how it verifies claims, or when it must stop and ask you, is different in kind — even when every individual edit is accurate and well-meant.

Separate the two. Knowledge artifacts stay open; constraint artifacts are held for review. Draw the list of constraint artifacts explicitly and write it down, or it does not exist.

**Judgement must not mutate durable state without a deterministic check in between.** Where a model decides what is true and writes it somewhere permanent, put a mechanical gate between the deciding and the writing. Require every candidate fact to carry a pointer to the source it came from — session, message, verbatim span — and have the gate verify the pointer resolves and the span is actually present. Unverifiable provenance holds for review; it never auto-commits.

*A record with an unverifiable pointer is worse than no record: it looks like an audit trail while being unverified self-attestation.*

**A self-modifying loop that leaves no trace is worse than one that is merely ungated.** If you cannot reconstruct what it changed and when, you cannot audit it, roll it back, or notice it drifting. Version-control the artifacts it writes to, so the history exists whether or not the loop reports.

---

## 6. Exposure, cost and drift

**Secrets never touch the agent.** Keys, passwords and card numbers go into a secret store or config by hand, in a shell — never by telling the agent the value. Anything pasted into a chat lands in context, in the provider's logs, and in your session history.

**Secrets and backup are in direct tension. Resolve it before you build the backup.** Either a real secret store with one bootstrap token, or a hardened config file plus a scanner that *refuses the push on a hit*. "I'll remember to keep it out of the repo" is not a control; the scanner is.

**Never trust a display layer when auditing for leaks.** Scan raw bytes. Interfaces helpfully hide, truncate and reformat exactly the things you are looking for.

**Know what is not backed up, and make it an explicit decision.** Exclusions that emerge from a default-deny allowlist are accidents that look like policy. Write down what is excluded and why, and what covers it instead — or someone will "fix" it later by including the thing you deliberately left out.

A backup you have never restored from is a hypothesis. A file that was copied is not the same as a file that opens.

**A fork drifts, and drift is silent.** The day you diverge you stop receiving upstream's fixes — including security and resource-leak fixes you would never think to look for. Budget a periodic pass: fetch upstream, triage the fix-class commits, cherry-pick under review, one at a time, running the suite each time.

**Mergeable is not safe.** A conflict-free commit can still narrow a security control. Score merge difficulty and risk on separate axes and never collapse them into one label — a clean cherry-pick that quietly weakens a guard is the one you will take without looking.

**When you fix a bug class, sweep for the other instances.** The same mistake, in the same codebase, by the same author, usually happens more than once. Sweeping is cheap. Rediscovering it in production is not.

---

*These are load-bearing. If you add to them, add laws — a rule that describes a failure shape and generalises past its own incident. Work practices belong in a skill; a checklist that grows without pruning stops being read.*
