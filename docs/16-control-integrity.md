# 16 — Control integrity: knowing your restrictions are still restrictions

By the end of this you will know which of your restrictions are actually load-bearing, have them checked against live configuration rather than against your notes, and have a record of who authorised each change to them.

🤖 **DELEGATE** the build. 👤 **YOU** own the list of what counts as a control.

---

## The problem this solves

You will accumulate restrictions: this job cannot send, that profile cannot read the other's mail, this address is only reachable by one automation, this loop cannot write to these files.

Each was a deliberate decision. Six months later, three things have happened and none of them announced itself.

- A restriction was relaxed during debugging and never restored.
- A new job was added and nobody applied the pattern to it.
- Your notes say one thing and the running system does another, because a change was made in a conversation and never reached the record.

None of these produce an error. The system works. It is simply no longer protected in the way you believe it is, and you will find out when something exercises the gap.

---

## 1. A registry of load-bearing controls

One file listing every restriction that is actually doing safety work: what it is, what it protects, what happens if it stops.

**Assert the actual control, not a proxy for it.** This is the part that goes wrong. It is tempting to record something coarse and correlated — "this job holds a limited toolset" — when the thing genuinely protecting you is narrower and elsewhere: a recipient allowlist, a path restriction, a scope on a credential.

A broad capability is not a restriction. If a job holds a general shell, recording its toolset tells you nothing about what it can reach. Record the mechanism that would actually stop the bad outcome, and if there isn't one, the honest entry is *"not currently controlled."*

**Check against live configuration, never against the registry's own claim.** A registry that validates itself is a document, not a control. Every check reads the running system fresh and compares.

**Make a missing entry the alarm.** A registry listing what it covers will drift the first time someone adds something and forgets to register it — and silent under-coverage is the failure mode you are building this to prevent. So build the checker to **enumerate what exists and require an entry for each**. A new job or a new profile that nobody registered should fail the check loudly, not pass by absence.

If you run more than one profile, the enumeration must walk profiles too. The most likely gap is not a breach — it is that everything covers the profile you set up first.

Feed the result into the [health monitor](09-resilience.md). Healthy is silent; any drift surfaces.

---

## 2. Authorisation provenance

The registry tells you what the controls are. This tells you **who changed them.**

The failure it prevents: your durable notes say a destructive job is paused pending review, the live system says it is enabled and running, and nothing reconciles the two. Perhaps you approved it in a conversation that never reached the record. Perhaps it re-enabled itself. Without a record you cannot tell — and *"I probably approved that"* is not a satisfying answer about a job that kills processes.

For any change to a security-relevant setting or to the state of a consequential job, record:

- **What changed**, from what to what
- **Who authorised it** — `human`, `agent-autonomous`, or `agent-acting-on-instruction`
- **The citation** — session, message, and the verbatim text of the authorisation
- **When**, absolute

Then two rules make it real:

**The citation must resolve.** A pointer to a message that does not exist, or to a message not containing the quoted text, fails. An unverifiable record is worse than no record — it furnishes an audit trail that has never been audited.

**The citation must be about *this* change.** The harder failure, because it survives naive checking: a pointer that resolves perfectly to a genuine approval *for something else*. Requiring the target to appear in the same message as the approval, or the one immediately before it, closes most of it. It does not close everything — a single "yes" answering two named things in one message binds to both — so state that limit rather than pretending it is solved.

> This is the same shape as the [memory provenance gate](11-self-modification.md), applied to configuration rather than facts. If you have built one, build the other from the same code.

**One structural note that makes this much easier:** if approvals arrive as [message reactions](04-interaction.md), the binding problem largely disappears. A reaction is attached to a specific message by construction — it cannot refer to the other thing you were asked about.

---

## 3. Per-job scoping, and why global allowlists are weaker than they look

A worked example of asserting the actual control.

The usual pattern for restricting where an agent can send is a global allowlist of approved recipients. It feels like a control. It is one, but a coarse one: **any job that can reach the send mechanism can reach every approved address.**

So if one automation legitimately mails a work address, and fourteen other jobs hold a shell, all fifteen can mail that work address. The restriction you thought you had — *only the digest sends there* — is not enforced anywhere. It is true today as an accident of which prompts happen to contain a send command, and prompts change.

**An absent instruction is not a capability limit.** "This job has no send command" describes today's prompt, not the job's reach.

The fix is a **per-job recipient map**: this job may reach these addresses, and no others. Then the guarantee is structural rather than circumstantial.

Two things to get right if you build it:

- **The job's identity must be reliable.** If the scope check depends on a job correctly identifying itself, that identity signal is now a security control and needs the same scrutiny — including under concurrency, where per-run state can leak between sibling jobs or go missing entirely. A leak that *denies* a legitimate send is annoying. The same leak in the other direction *authorises* one.
- **Verify with a refusal, not an absence.** The test is a job that is not permitted attempting the address and being *refused*, with a real error. A job that simply never tries proves nothing.

---

## 4. Worked example: a control asserted one layer too high

This one is mine, found by audit rather than design, and it is the most useful mistake in this guide because everything about it looked correct.

The registry recorded per-job tool scoping as the control restricting what automated jobs can reach. True, verifiable against live config, and enforced. Then a separate question — *which sites hold a live authenticated session that could transact?* — turned up five, two of them entirely dormant. Fine so far.

The problem was the next question. **Which of those sessions does per-job tool scoping protect?** None of them. Every browser-touching automation runs as a direct scripted control of the browser — a Playwright/CDP script, no agent in the loop — and therefore no toolset is consulted at any point. The control was real, enforced, correctly recorded, and **not in the path**.

Three things generalise:

- **Ask which layer the risk actually crosses.** The risk crossed the browser's navigation layer. The control sat at the agent's tool layer. Both are real; only one is on the route.
- **A path with no agent in it has no agent-level controls.** Anything that bypasses the model to act directly — a script, a webhook, a scheduled shell job — bypasses everything you enforce at the model's boundary along with it. These paths are easy to forget precisely because they are the reliable ones.
- **Enumerating the assets found it; enumerating the controls never would have.** Listing what could be reached, and only then asking what stops each one, is the direction that surfaces this. The reverse direction — listing controls and confirming they work — confirms a true fact about an irrelevant control.

The two dormant sessions were closed immediately — nothing referenced them, so it cost nothing, and the audit's first return was simply deleting two of the five things it had found. The finding worth keeping is the shape: **"we have per-job scoping" was a true sentence that answered a question nobody had asked.**

**One design trap, found while specifying the replacement.** An allowlist at the navigation layer blocks the agent from reaching transacting sites. But the standing approval rule exists precisely so that *when you say yes*, the thing can proceed — and a control that blocks the approved path too is not a control, it is an outage with good intentions. So the allowlist needs a bypass, and the bypass is the whole design.

Get it wrong and you have built nothing: a bypass the agent can invoke on its own reasoning is just the old behaviour with extra steps. The shape that works is the same one the [provenance gate](11-self-modification.md) uses — **the human's approval mints the permission; the agent can only consume it.** Concretely: scoped to one target, expiring in minutes, single-use, consumed on first navigation, and logged. The agent can never create one, only spend one that already exists.

If you cannot construct such a bypass for a given control, that is important information about the control rather than a detail to sort out later.

---

## 5. Two traps worth knowing

**An empty list is falsy.** If configuration expresses "this job may use these tools" as a list, then `if tools:` treats an explicitly empty list identically to an unset value — and unset usually means *the full default*. So the one job you most carefully restricted silently receives everything.

Check how your framework distinguishes "explicitly nothing" from "not specified". If it cannot, use a sentinel — a single harmless entry — and pin that behaviour with a test, so a future change that gives the sentinel real capability fails loudly. Better: fix the check to `if tools is not None:` and test that an empty list now means zero tools.

**Two enforcement points will drift apart.** If a restriction is enforced in two places, they will eventually disagree, and the weaker one is the one that matters. Prefer one enforcement point. When you find a second path to a protected resource, remove it rather than guarding it.

---

🤖 **Delegate (C)** — paste to Hermes' own session:

```text
Build a control-integrity layer in three parts.

1. A REGISTRY of every load-bearing restriction: what it is, what it protects,
   and what specifically enforces it. Record the ACTUAL enforcing mechanism —
   the allowlist entry, the scope, the path restriction — not a coarse proxy
   like "holds a limited toolset." Where nothing actually enforces something I
   believe is restricted, the entry is "not currently controlled" and I want to
   see that list.

2. A CHECKER that compares the registry against LIVE configuration, never
   against the registry's own claim. It must ENUMERATE what exists — every job,
   every profile — and require an entry for each, so anything unregistered
   fails loudly rather than passing by absence. Wire the result into the health
   digest: silent when clean, surfaces any drift.

3. AUTHORISATION PROVENANCE for changes to security-relevant settings and to
   the enabled state of consequential jobs. Record what changed, who authorised
   it (human / agent-autonomous / agent-acting-on-instruction), and a citation
   — session, message, verbatim quoted text — plus an absolute timestamp.

   Two checks on the citation: it must RESOLVE (the message exists and contains
   the quoted text), and it must be ABOUT THIS CHANGE (the target appears in
   the same message as the approval or the one immediately before it). An
   unverifiable record is worse than none.

Report before building. I want to see the registry's proposed contents, and
specifically the "not currently controlled" list, before any of it is wired in.
```

---

## Next
**Run now:** the prompt inline in this document. Ask for the "not currently controlled" list before anything is wired in.

**That is the end of the guide.** The operating principles behind all of it are in [LESSONS.md](../LESSONS.md); what is actually running in my own system, and four failures written up honestly, are in [FIELD-NOTES.md](../FIELD-NOTES.md).
