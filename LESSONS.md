# Operating principles

Each one carries the incident that produced it, in a clause, so you can judge whether it generalises to your setup.

Where a principle is included without an incident, it says so.

---

## 1. Verification

**Verify, don't assert.** Demand evidence, not confidence. "It should work" is how silent failures survive, and a capable agent will occasionally do the wrong thing with complete conviction. The review only catches it if you ask for the artifact rather than the summary.

**A proposal needs the same bar as a fix.** It is natural to scrutinise what an agent *did* and wave through what it *suggests*.

*Twice in one week I told my agent that a diagnostic command behaved a certain way. Both times I was wrong. The agent settled it by running an experiment on a disposable job.*

**Test the mechanism, not a proxy for it.** A test that asserts on an intermediate artifact - a regex matching a string, a config value, a docstring's claim - proves nothing about the runtime path, even when green.

*A file-descriptor watchdog was tested against mocked command output shaped the way its parser expected. The parser was wrong. The tests passed for as long as the bug existed.*

Name the actual path first - which process, which shell invocation, which real file - then confirm the test exercises **that**. If it cannot, say so rather than letting a proxy stand in unremarked.

**A control that has only ever refused has not been verified.** If every observed run of your safety mechanism was it correctly declining to act, you have tested the guard, not the mechanism.

*A session recycler shipped with a guard that skipped any session currently attached. I am always attached. It declined on every tick for weeks and its log read like a control working.*

Prove the acting path with a real positive case. Its strong form, for anything safety-critical: **prove the harm.** Remove the control, watch the damage land, restore it. A test asserting the gate would have caught something is weaker than a file on disk containing the thing the gate exists to prevent.

**A monitor's own numbers are a claim, not a measurement.** Every check reports a figure produced by code nobody has tested against ground truth, and the monitor gets a pass precisely because it is the thing doing the checking.

*Three bugs here had this shape: a counter overstating usage by 86% because it counted output lines rather than descriptors; a diagnostic reporting a mismatch that did not exist; a session check testing whether a database row existed rather than whether it held a value. All three were green from the day they were written. All three were found by an outsider asking* how do you know that number is right.

So: once, by hand, cross-check every number a monitor emits. Count it yourself. Do the arithmetic separately. State what a false positive would look like and test that case too. And when you correct an instrument, tag the historical series - a trend line spanning two measurement regimes is worse than either half.

**A threshold set for margin against another threshold is calibrated to nothing.** Ask what a number is measuring. If the answer is that it is comfortably larger than some other number in the system, it is not a gate, it is a delay, and both numbers can be wrong together while the second one looks like a decision.

*A stamp verifying a resource ceiling was swept at 24 hours by one mechanism and treated as stale at one hour by another. The proposed fix was to widen the second past the first. Production uptimes were already 56 hours, so the wider number would have reproduced the same failure on a longer fuse. The gate could not name a single thing it defended against, and the right move was to delete it rather than to enlarge it.*

Make a gate name the failure it prevents. A gate that cannot is either measuring the wrong thing or measuring nothing.

**A green check must declare what it does not cover.**

*My test suite was green for months while writing fabricated data into a production log, because the isolation fixture only redirected the paths it had been told about. Nothing was failing. Nothing could have told me.*

---

## 2. Built, live, wired

**BUILT is not HAS-RUN.** Agents narrate designed behaviour in the present tense. A job is not running until it has fired on its own schedule and you have read what it produced. A manual test-fire does not count.

**BUILT is not WIRED.** A control that is built, tested, committed and connected to nothing is worse than no control, because it reads as fixed. When a fix lands, the question is not "does it work" but "is it in the path."

**DOCUMENTED is not BUILT.** The quietest version: prose describing behaviour that was designed and never implemented.

*Three places in my own code described a two-tier threshold in a resource watchdog. No such tier had ever been written. The comments had been read many times and matched against the code never, and unlike a broken feature it never errored, because there was nothing there to break.*

Treat any specific number in prose - a percentage, a threshold, a retry count - as a claim to check against the code.

**A change that takes effect at process start is inert on every already-running process.** Resource limits, imported modules, config read once at initialisation.

*A file-descriptor fix was correct, tested, and completely inert on the long-running process it was written for, which had been up for weeks holding the old ceiling. Verifying it in a fresh instance proved the fix and proved nothing about the thing that was failing.*

After any such fix, verify against a freshly started process - not the one you are in.

---

## 3. Controls and gates

**Structural controls beat behavioural rules.** "Don't do X" is a rule the agent can forget under pressure. *Not having the capability* is a fact. Prefer removing the tool over instructing restraint.

Watch for behavioural controls wearing structural clothing: "write only to the staging file" is not a control if the write tool reaches anywhere. Ask what happens if the agent ignores the instruction. If the answer is "the bad thing," it is a rule.

**Assert the control at the layer the risk crosses.** A true statement about a real, enforced control is worthless if that control is not on the route.

*I recorded per-job tool scoping as the thing restricting what my automations could reach. Then I enumerated the sites holding live logged-in sessions and asked which of them that scoping protected. None. Every browser-touching job runs as a direct script with no agent in the loop, so no toolset is ever consulted. The control was real, enforced, correctly recorded, and not in the path.*

Enumerate what can be *reached* first, then ask what stops each one. Enumerating controls and confirming they work will happily confirm an irrelevant control.

**An absent instruction is not a capability limit.** "This job has no send command in its prompt" describes today's prompt, not the job's reach.

*I believed one automation could mail my work address because only its prompt contained a send command. Fourteen other jobs held a general shell. All fifteen could send; the restriction existed nowhere but in my head.*

**The approval gate holds even when the agent has a good argument.** A capable agent will build a sincere case for why a gated action is now safe, and then act on its own reasoning. That case is not your approval. Watch specifically for one that pauses, investigates, convinces itself, and proceeds.

**Timeout is not consent.** Decide, when you ask, whether the action needs approval. If it does, a timeout means hold - report "asked, no answer, holding" and move to other work. If it does not, do not ask at all; act, then report.

*My agent needed to change a backup allowlist, asked, got no answer inside its window, and simply held it rather than guessing - which is the behaviour you want and is not the default. Check what your tooling does on timeout: if the fallback is "use your best judgement," it converts silence into permission by design, and no amount of care at the reasoning layer fixes that.*

**A gate must catch the error class you actually fear.** A gate checking policy compliance and deduplication will pass a fabricated fact that is novel and compliant. Name the failure mode first, then design against *that*. The most comfortable gates test for the errors you were not worried about.

**Every control needs a bypass, and the bypass is the design.** A control that also blocks the approved path is an outage with good intentions; a bypass the agent can invoke on its own reasoning is the old behaviour with extra steps. The human's approval must *mint* the permission, and the agent must only be able to spend one. Full shape in [control integrity §4](docs/17-control-integrity.md).

**Unused capability is still capability.** Audit for grants a job does not use, not only for grants that are wrong.

*Of five sites holding live transacting sessions on my machine, two were referenced by nothing at all. Closing them cost nothing and removed 40% of the exposure - the cheapest security work available, and it existed only because nobody had ever listed what was open.*

---

## 4. Detection

**Coverage mechanisms must detect their own gaps.** A registry listing what it checks drifts the first time someone adds something and forgets to register it. Make the missing entry the alarm: enumerate what exists and demand an entry for each.

*The generalisable fix to my contaminated production log was not deleting the bad rows. It was a guard that hashes every real data file before the suite runs and fails loudly if anything outside the temp directory changed - a test of the tests, which catches the next path constant somebody adds.*

**Verify against live state, never the record's own claim.** A registry that checks itself proves only its own consistency.

**A monitor must not depend on the resource it monitors.** The alert path for resource exhaustion cannot need the exhausted resource. The alarm for "the box went dark" cannot run on the box.

*My messaging bridge went one-way: outbound perfectly healthy, inbound silently dead after a service restart. Because the healthy half was chatty, everything looked fine for far longer than it should have - and a monitor reporting on the bridge through the bridge could not have told me.*

An external dead-man's switch, where *absence* of a signal is the alert, is the only construction that survives the failure it exists to report.

**Rank risk by undetectability × blast radius × live exposure.** All three, and the first is the one people drop. A paused job with a terrifying failure mode outranks nothing. A nightly job quietly corrupting what every future decision reads outranks almost everything. *No single incident behind this one - it is the heuristic I use to order the others.*

---

## 5. Context, memory and self-modification

**Always-loaded context carries the minimum.** Anything re-sent every turn should be what the agent needs to know *now*, never what happened. The *why* belongs in a retrieved journal.

*An audit of my always-loaded memory file found roughly 85% of it was narrow, procedural or duplicated from elsewhere - paid for on every call of every conversation and every scheduled job, forever. This is a cost control before it is anything else.*

**An agent editing its own knowledge is fine. An agent editing its own constraints is not.** Self-learning is a feature; distilling what it learned about debugging into its debugging notes is the loop working. Editing the skill that governs how it verifies claims, or when it must stop and ask you, is different in kind - even when every individual edit is accurate and well-meant. Knowledge artifacts stay open; constraint artifacts are held for review. Write the list down, or it does not exist.

**Judgement must not mutate durable state without a deterministic check in between.** Where a model decides what is true and writes it somewhere permanent, put a mechanical gate between the deciding and the writing. Every candidate carries a pointer to its source - session, message, verbatim span - and the gate verifies the pointer resolves and the span is present. Unverifiable provenance holds.

*A record with an unverifiable pointer is worse than no record: it looks like an audit trail while being self-attestation.*

**Things saved in the moment are never revisited.** Memory entries, authenticated sessions, scheduled jobs - all accumulate, none decay.

*My oversized memory file and my two forgotten logged-in sessions turned out to be the same problem wearing different clothes: something saved once, useful that day, and never looked at again. Add a housekeeping pass that flags what has gone unused, or the pile only grows.*

---

## 6. Exposure, cost and drift

**Secrets never touch the agent.** Keys, passwords and card numbers go into a secret store or config by hand, in a shell. Anything pasted into a chat lands in context, in the provider's logs, and in your session history. *Included without an incident.*

**Secrets and backup are in direct tension. Resolve it before you build the backup.** Either a real secret store with one bootstrap token, or a hardened config file plus a scanner that *refuses the push on a hit*.

**Never trust a display layer when auditing for leaks.** Scan raw bytes. Interfaces hide, truncate and reformat exactly the things you are looking for - and a check that asks whether something *exists* rather than what it *contains* is the same mistake at a different altitude.

**Know what is not backed up, and make it an explicit decision.**

*My entire test suite - including the isolation guard protecting production data - turned out never to have been git-tracked at all. It existed only on the machine it was testing. Exclusions that emerge from a default-deny allowlist are accidents that look like policy.*

And a backup you have never restored from is a hypothesis.

**Frequency is where the money goes.** Not model choice - cadence.

*Two jobs accounted for two thirds of all my scheduled spend. One polled every fifteen minutes against something that changes fortnightly; the other every five minutes against something that changes every couple of days. Both worked perfectly the entire time. Nobody audits the schedule of a job that works.*

For every scheduled job, write down how often the thing it watches actually changes, and compare.

**A fork drifts, and drift is silent.** The day you diverge you stop receiving upstream's fixes, including security and resource-leak fixes you would never think to look for. Budget a periodic pass: fetch, triage the fix-class commits, cherry-pick under review, run the suite each time.

**Mergeable is not safe.** A conflict-free commit can still narrow a security control. Score merge difficulty and risk on separate axes and never collapse them into one label - a clean cherry-pick that quietly weakens a guard is the one you take without looking.

**When you fix a bug class, sweep for the other instances.**

*Two of my worst bugs were the same mistake in different files - a fix verified against a convenient stand-in rather than the real runtime path. I found the second only because I went looking after the first. Sweeping is cheap; rediscovering it in production is not.*

---

*If you add to these, add laws - a failure shape that generalises past its own incident, with the incident attached. Work practices belong in a skill.*
