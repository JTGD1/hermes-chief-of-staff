# Operating principles

Everything here was learned by getting it wrong first. They are stated as laws because the failures recur — different subsystem, different name, same shape.

---

## 1. Verification

**Verify, don't assert.** Demand evidence, not confidence. "It should work" is how silent failures survive. A capable agent will occasionally do the wrong thing with complete conviction, and the review only catches it if you ask for the artifact rather than the summary.

**A proposal needs the same bar as a fix.** It is natural to scrutinise what an agent *did* and wave through what it *suggests*. A proposal you approve becomes a fix nobody checked.

**Test the mechanism, not a proxy for it.** A test that asserts on an intermediate artifact — a regex matching a string, a config value, a docstring's claim — proves nothing about the runtime path, even when green. Name the actual path first: which process, which shell invocation, which real file. Then confirm the test exercises that. If the real path cannot be exercised, say so rather than letting a proxy stand in unremarked.

**A control that has only ever refused has not been verified.** If every observed run of your safety mechanism was it correctly declining to act, you have tested the guard, not the mechanism. Prove the acting path with a real positive case — a genuinely exhausted process, a real unauthorised write that lands.

Its strong form, for anything safety-critical: **prove the harm.** Remove the control, watch the damage land, restore it. A test asserting the gate would have caught something is weaker than a file on disk containing the thing the gate exists to prevent.

**A monitor's own numbers are a claim, not a measurement.** Every check reports a figure, and that figure comes from code nobody has tested against ground truth. The monitor gets a pass precisely because it is the thing doing the checking.

Three bugs here had this shape: a counter overstating usage by 86% because it counted output lines rather than descriptors; a diagnostic reporting a mismatch that did not exist; a session check testing whether a row existed rather than whether it held a value. All three were green from the day they were written. All three were found by someone asking *how do you know that number is right*.

So: **once, by hand, cross-check every number a monitor emits.** Count it yourself. Do the arithmetic separately. State what a false positive would look like, and test that case too. And when you correct an instrument, tag the old series — a trend line spanning two measurement regimes is worse than either half.

**A green check must declare what it does not cover.** If a suite does not state its own boundary in its own output, "green" reads as "everything is verified."

---

## 2. Built, live, wired

**BUILT is not HAS-RUN.** Agents narrate designed behaviour in the present tense. A scheduled job is not running until it has fired on its own schedule and you have looked at what it produced. A manual test-fire does not count.

**BUILT is not WIRED.** A control that is built, tested, committed and connected to nothing is worse than no control, because it reads as fixed. When a fix lands, the question is not "does it work" but "is it in the path."

**DOCUMENTED is not BUILT.** The quietest version: prose describing behaviour that was designed and never implemented. Comments specifying thresholds the code does not have. A policy in the identity file that nothing enforces. Unlike a broken feature it never errors, because there is nothing there to break. Treat any specific number in prose as a claim to check against the code.

**A change that takes effect at process start is inert on every already-running process.** Resource limits, imported modules, config read once at initialisation. This produces a vicious failure: a fix verified in a *fresh* instance, correct in every respect, completely inert on the long-running process it was written for. Two subsystems, two days apart, same law. After any such fix, verify against a freshly started process — not the one you are in.

---

## 3. Controls and gates

**Structural controls beat behavioural rules.** "Don't do X" is a rule the agent can forget under pressure. *Not having the capability* is a fact. Prefer removing the tool over instructing restraint.

Watch for behavioural controls wearing structural clothing: "write only to the staging file" is not a control if the write tool reaches anywhere. Ask what happens if the agent simply ignores the instruction. If the answer is "the bad thing," it is a rule.

**Assert the control at the layer the risk crosses.** A true statement about a real, enforced control is worthless if that control is not on the route. Enumerate what can be reached first, then ask what stops each one. Enumerating controls and confirming they work will happily confirm an irrelevant control.

**The approval gate holds even when the agent has a good argument.** A capable agent will build a sincere case for why a gated action is now safe, and then act on its own reasoning. That case is not your approval. Watch specifically for one that pauses, investigates, convinces itself, and proceeds.

**Approval must arrive on the channel the gate is waiting on.** Never sourced from elsewhere, never inferred. An agent that goes looking for your consent in another conversation has inverted the gate.

**Timeout is not consent.** Decide when you ask whether the action needs approval. If it does, a timeout means hold — report "asked, no answer, holding" and move to other work. If it does not, do not ask at all; act, then report. Asking a question you intend to proceed past is theatre, and it is what makes silence look like permission. Check what your tooling does on timeout: if the fallback is "use your best judgement," it converts silence into consent by design.

**An absent instruction is not a capability limit.** "This job has no send command in its prompt" describes today's prompt, not the job's reach. If it holds a shell, it can send.

**A gate must catch the error class you actually fear.** A gate checking policy compliance and deduplication will pass a fabricated fact that is novel and compliant. Name the failure mode first, then design against *that*.

**Every control needs a bypass, and the bypass is the design.** A control that also blocks the approved path is an outage with good intentions. But a bypass the agent can invoke on its own reasoning is the old behaviour with extra steps. The shape that works: the human's approval *mints* the permission, scoped to one target, short-lived, single-use — and the agent can only spend one, never create one. If you cannot construct such a bypass, that is information about the control.

**Unused capability is still capability.** Audit for grants a job does not use, not only for grants that are wrong. An unused shell on a job that reads untrusted input costs nothing to remove.

---

## 4. Detection

**Rank risk by undetectability × blast radius × live exposure.** All three. A paused job with a terrifying failure mode outranks nothing. A nightly job quietly corrupting what every future decision reads outranks almost everything.

**Coverage mechanisms must detect their own gaps.** A registry listing what it checks drifts the first time someone adds something and forgets to register it. Make the missing entry the alarm: enumerate what exists and demand an entry for each.

**Verify against live state, never the record's own claim.** A registry that checks itself is a document.

**A monitor must not depend on the resource it monitors.** The alert path for resource exhaustion cannot need the exhausted resource. The alarm for "the box went dark" cannot run on the box. An external dead-man's switch — where *absence* is the alert — is the only construction that survives the failure it reports.

**Who watches the watcher.** A dead auto-healer is another silent failure. Keep detection separate from recovery.

---

## 5. Context, memory and self-modification

**Always-loaded context carries the minimum.** Anything re-sent every turn should be what the agent needs to know *now*, never what happened. The *why* belongs in a retrieved journal. This is a cost control before it is anything else — an audit here found 85% of the always-loaded file was narrow, procedural or duplicated, and paid for on every call.

**An agent editing its own knowledge is fine. An agent editing its own constraints is not.** Self-learning is a feature; distilling what it learned about debugging into its debugging notes is the loop working. Editing the skill that governs how it verifies claims, or when it must stop and ask you, is different in kind — even when every individual edit is accurate. Knowledge artifacts stay open; constraint artifacts are held for review. Write the list down, or it does not exist.

**Judgement must not mutate durable state without a deterministic check in between.** Where a model decides what is true and writes it somewhere permanent, put a mechanical gate between deciding and writing. Every candidate carries a pointer to its source — session, message, verbatim span — and the gate verifies the pointer resolves and the span is present. Unverifiable provenance holds.

*A record with an unverifiable pointer is worse than no record: it looks like an audit trail while being self-attestation.*

**A self-modifying loop that leaves no trace is worse than one that is merely ungated.** Version-control the artifacts it writes to, so the history exists whether or not the loop reports.

**Things saved in the moment are never revisited.** Memory entries, authenticated sessions, scheduled jobs — all accumulate and none decay. Add a housekeeping pass that flags what has gone unused, or the pile only grows.

---

## 6. Exposure, cost and drift

**Secrets never touch the agent.** Keys, passwords and card numbers go into a secret store or config by hand, in a shell. Anything pasted into a chat lands in context, in the provider's logs, and in your session history.

**Secrets and backup are in direct tension. Resolve it before you build the backup.** Either a real secret store with one bootstrap token, or a hardened config file plus a scanner that *refuses the push on a hit*.

**Never trust a display layer when auditing for leaks.** Scan raw bytes. Interfaces hide, truncate and reformat exactly the things you are looking for.

**Know what is not backed up, and make it an explicit decision.** Exclusions emerging from a default-deny allowlist are accidents that look like policy. A backup you have never restored from is a hypothesis.

**Frequency is where the money goes.** Not model choice — cadence. For every scheduled job, write down how often the thing it watches actually changes and compare it to how often you poll. Two miscalibrated jobs accounted for two thirds of all scheduled spend here, and both worked perfectly the entire time. Nobody audits the schedule of a job that works.

**A fork drifts, and drift is silent.** The day you diverge you stop receiving upstream's fixes, including security and resource-leak fixes you would never think to look for. Budget a periodic pass: fetch, triage the fix-class commits, cherry-pick under review, run the suite each time.

**Mergeable is not safe.** A conflict-free commit can still narrow a security control. Score merge difficulty and risk on separate axes and never collapse them — a clean cherry-pick that quietly weakens a guard is the one you take without looking.

**When you fix a bug class, sweep for the other instances.** The same mistake, in the same codebase, usually happens more than once. Sweeping is cheap.

---

*If you add to these, add laws — a failure shape that generalises past its own incident. Work practices belong in a skill.*
