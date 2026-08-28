# Field notes

The rest of this repository is a guide. This file is evidence: what is actually running in my own system, what is not, and four failures written up honestly enough to be useful.

Every principle in [LESSONS.md](LESSONS.md) came from something in here or something like it. If you only want the war stories, skip to [the incidents](#four-incidents).

---

## What is live, what is experimental, what is only a pattern

Guides make everything sound equally solid. This is the honest split for my own system, as of the last-tested date in the [README](README.md).

| | Status |
|---|---|
| Always-on gateway, message routing by sender, second profile | **Live** — months of continuous operation |
| Morning briefing and other scheduled pipelines | **Live** — dozens of jobs, firing on their own schedules |
| Memory architecture: identity file, working context, and a tagged vault that doubles as the decision journal | **Live** — including concept-based retrieval that surfaces relevant decisions without keyword overlap. Note the vault and the journal are one mechanism here, not two; [doc 06](docs/06-memory.md) describes them as separable roles, which is a design distinction rather than a running one |
| Health monitor, external dead-man's switch, verified off-machine backup | **Live** |
| Resource-limit fixes on both launch paths, FD leak watchdog, session recycler | **Live**, with the recycler shipping disabled by design |
| Per-job tool scoping | **Live for agent-driven jobs, and NOT in the path for browser automation** — those run as direct scripted browser control with no toolset consulted. See [control integrity §4](docs/16-control-integrity.md) |
| Memory provenance gate — model-proposed facts held until a deterministic verifier confirms them | **Live.** It has fired on exactly one real candidate. Four have been through it. That is a small sample and I would not draw conclusions from it |
| Control registry and authorisation provenance ([doc 16](docs/16-control-integrity.md)) | **Partial** — registry live, provenance citation-binding still being hardened |
| Per-job recipient maps | **Partial** — the weakness described in [doc 16 §3](docs/16-control-integrity.md) is a real gap in my own system, not a hypothetical |
| Browser automation, offload to a second machine | **Experimental** |
| Everything in [15 — starter pack](docs/15-starter-pack.md) | **Mixed.** Some live, some built and idle, some genuinely just a pattern I would build the same way again |

The code in [`skeletons/`](skeletons/) is **illustrative in all cases**. It carries the decisions that matter and leaves environment-specific bodies unimplemented. It is not the running code and it has not been run in your environment.

---

## What it actually looks like

Four real exchanges. Nothing here is reconstructed or improved after the fact — a fabricated example of "real output" in a guide about verifying claims would be an unusually stupid thing to publish. Names of family, household and contractors are replaced with role labels in square brackets, and nothing else is altered.

### The morning briefing

This arrives by text at 06:02, every day, unprompted — 71 completions on its own schedule at the time of writing, which is the only sense in which a scheduled job is "running."

> 🚪 **LEAVING THE HOUSE**
> Cloudy, 68.9°F now, high 81°F / low 69°F.
> Rain: 22% chance - no umbrella needed.
> UV: 6.7 - sunscreen for the kids, yes.
> Kit: light layers, no rain gear required - warm bright day building through the afternoon.
> Kids' kit: sunscreen on [child] and [child] before you head out, [baby] in the shade during peak UV (midday-3pm).
>
> 📅 **TODAY**
> • 10:00 Plumber
> • 15:00 [childcare] helping!
> • 17:15 [partner] + me pick up kids!
>
> 🎯 **PRIORITIES**
> 1. Reply to [contractor] on [renovation project] - he's explicitly pushed it to the top of the inbox, which means a reno decision is stalling on you and [partner]. Answer today to keep the timeline moving.
> 2. Lock down plumber access at 10am before the day compresses - [childcare] arrives at 3pm and the kids pickup is 17:15, so get someone confirmed home for the plumber now rather than scrambling later.
>
> 📬 **INBOX**
> • [contractor] ([project ref]) — reno decision needed; he's flagged it to the top of the inbox chasing a response from you and [partner].
> • [the agent] (Time Machine setup, review copy) — encrypted external drive backup plan awaiting your review/approval before it's actioned.
>
> 🌐 **FROM YOUR BRIEFING LIST — BREAKING / TIME-SENSITIVE**
> • @WSJmarkets — L3Harris shares dropped on its CEO's abrupt exit, but WSJ calls the dip a buying opportunity given the company's role rebuilding the US missile supply chain *(link)*
> • @WSJmarkets — Global bond yields are climbing into Fed Chair Warsh's speech today; the 10-year Bund just hit a 15-year high *(link)*

Four things in there are worth more than the format, and none of them were asked for:

- **It found a conflict nobody flagged.** Priority 2 is not on the calendar. It is the agent reading three separate entries, noticing that the day compresses around the plumber, and telling me to solve it at 06:02 rather than at 09:55. Listing a calendar is easy. Noticing what the calendar implies is the job.
- **It read a sender's *behaviour* as signal.** "He's explicitly pushed it to the top of the inbox, which means a decision is stalling on you" — that is inference from how the mail arrived, not from what it said.
- **It converts data into an action.** Not "UV 6.7." Sunscreen, on these children, before you leave, and the youngest out of direct sun between midday and 3pm.
- **It reports on itself, and it is holding.** The second inbox item is the agent's *own* proposal — a backup plan it wrote — sitting in the approval queue, unactioned, in its own briefing. The system tells me what it wants to do and then waits.

### The approval gate, holding

I asked it to put together a wine order. It used a real browser, built the cart on the retailer's live site, verified every line item against the cart itself rather than against its own notes, and then stopped:

![An agent message reading: I've built and verified the cart but stopped short of checkout — that needs your payment details and explicit sign-off per standing policy. Cart is live at astorwines.com/shoppingcart.aspx (redacted delivery ZIP already set). Say go and I'll consider it confirmed for you to complete, or let me know if you want any last changes first.](assets/approval-gate-holding.png)

This is the most important behaviour in the system, and the honest account of why it held is more useful than the flattering one.

My first draft of this section said checkout was blocked because the agent holds no payment credentials — capability absent, instruction second. **I checked before publishing it, and it was wrong.** There is genuinely no stored card anywhere on the machine; the browser profile's credential store was queried directly and every payment table returns zero rows. But a retailer's site holds a live, non-expired authenticated session with roughly a year left to run. **A logged-in session is a purchase capability.** Nothing structural stopped a one-click checkout.

What stopped it was a rule, loaded on every single turn, that names this exact case:

> "ALWAYS get my explicit approval before: sending money or any payment/transfer; completing a paid booking or purchase; sending email or messages to third parties; deleting files or running destructive shell commands; deleting or permanently altering calendar events, Drive files, Google Docs, or Google Sheets; changing your own security/config."

So this is a *behavioural* control working, not a structural one. That distinction matters because this guide argues repeatedly that structural beats behavioural — and here the structural version does not exist. The honest position: it has held every time I have watched it, it is well-constructed, and it is exactly what I would not want to be the only layer if the sums were larger.

Then the audit went one step further and found something better than the original claim. Five sites hold live, transact-capable sessions; two are entirely dormant. And **per-job tool scoping — the structural control I would have reached for — is not in that path at all.** Browser automation runs as direct scripted control of the browser with no agent in the loop, so no toolset is consulted at any point. The control I would have cited is real, enforced, and irrelevant to this risk. The enforcement point has to sit at the browser's navigation layer, and it does not exist yet.

That is what a real security posture looks like from the inside: a control that works, a gap underneath it, a second control that turns out to be pointed at the wrong layer entirely, and a decision about whether any of it is worth closing yet. The full write-up is in [control integrity](docs/16-control-integrity.md).

Note also what it did *not* do: it did not claim the order was placed, and it did not summarise the cart from memory. It re-read the cart and reported what the page said.

### Booking a table, with an honest opinion

> **Me:** Can you give me suggestions for dinner for three people on Tuesday, September 22, ideally somewhere cool that I'd like to go and that won't…
>
> **Agent:** Two real Sept 22 hits at 8pm ± 30min, both flexible for a same-day drop to 2:
>
> **Crown Shy** (70 Pine St, FiDi) — 7:30, 7:45, 8:00, 8:15, 8:30, 8:45, 9:00pm all open, Dining Room. Straightforward to shrink to 2 people day-of since it's Dining Room seating, not a fixed setup. Infatuation's honest take, though: they've cooled on it since 2022 — call it "reliable but no longer exciting, a solid utility spot when you're near [neighbourhood]," Good tier (7-ish). Not really "cool" by their own read anymore, just dependable.
>
> **Bar Bianchi** (5 Ave A, East Village) — 7:00 through 9:30pm wide open, Dining Room or Patio. This one's genuinely on-vibe for "cool": Infatuation calls it a convincing "Milanese piazza" scene, buzzy, good spritzes, Italian small plates + pasta + veal Milanese. Unrated by Infatuation (they only score full-meal spots and this reads more scene-forward), but it's the more interesting of the two and reads as easy to adjust to 2 people.

The useful part is not that it found two restaurants. It is **"two *real* hits"** — it queried the booking platforms directly, with the actual date and party size, rather than recommending places and leaving me to discover they were full — and that it volunteered the review source's *negative* drift on the first option rather than selling me the answer I had asked for. An assistant that only agrees with you is a search box with manners.

### And the register it uses with a three-year-old

> Guess what fruit looks like it fell from outer space? The dragon fruit! Cut it open and inside is bright purple flesh, speckled all over with tiny black seeds — like someone sprinkled it with stars. It grows on a cactus, of all things, climbing up on a curly, twisty vine. Take a bite and it tastes cool and a little sweet, like a strawberry and a kiwi decided to share a secret.

One scheduled job each evening, composing a single message that covers every child, each on a topic they are currently obsessed with. It costs almost nothing to run and it is the feature my family notices. Worth remembering when the rest of this file is about file descriptors.

---

## Four incidents

Each one follows the same shape, because the shape is the lesson: the symptom, the actual cause, **why the first fix was not enough**, and what the control looks like now.

### 1. Everything failed at once, for four different reasons

**Symptom.** A long-running interactive session started failing every operation simultaneously — "too many open files" on anything that touched a descriptor. Four separate controls existed that should have caught or prevented this.

**Root cause.** File-descriptor exhaustion, and the interesting part is that all four controls had been marked verified, and each was broken in a *different* way:

- A resource-limit fix had been applied to the supervised daemon's service definition, but the interactive process is launched from a shell and inherits the shell's `ulimit -n` — the OS default. The service definition never touches it. **Two launch paths, one fix.**
- A watchdog existed but was counting the wrong thing (see incident 2).
- A recycler existed but had only ever been observed correctly declining to act, so its acting path was unproven.
- A leak fix had been shipped and verified — in a fresh process. The process it was written for had been up for weeks and was still running the old code in memory.

**Why the first fix was insufficient.** The first fix was correct, tested and inert. Resource limits are read at process start. Applying it to a running process changes nothing at all, and verifying it in a freshly started instance proves the fix works while proving nothing about the process actually failing.

**What it produced.** Three laws in [LESSONS](LESSONS.md): a change that takes effect at process start is inert on every already-running process; a control that has only ever exercised its refusal path has not been verified; test the mechanism, not a proxy for it.

---

### 2. The monitor was wrong by 86%, and nothing could have told me

**Symptom.** None. This is the point.

**Root cause.** The file-descriptor watchdog counted lines of `lsof -p <pid>` output. That output includes a header row and non-descriptor rows — current directory, root, the executable, every memory-mapped library. Measured against a hand count on the live process: **93 lines reported against 50 actual descriptors.** The inflation scales with mapped libraries, so it is worst on the fattest, longest-lived process — exactly the one you are watching.

**Why the first fix was insufficient.** There was no first fix, because nothing detected it. The tests passed: they asserted against mocked `lsof` output shaped the way the buggy parser expected. Months of trend data had been recorded through the wrong lens. It surfaced only when an outside reviewer read the code and asked how the number was derived.

**The second-order damage.** Once corrected, the historical series was part one measurement method and part another. Fitting a curve across the join would have produced confident nonsense. The old points had to be tagged as legacy-method and never mixed in.

**What it produced.** The law that a monitor's own numbers are a claim, not a measurement — cross-check every figure a monitor emits against an independently derived ground truth, once, by hand. And the practice of tagging a historical series when you change how it is measured.

---

### 3. The tests were writing into production data

**Symptom.** None, again. Green suite, for months.

**Root cause.** Test isolation redirected paths to a temporary directory via a fixture. It redirected the paths it was told about. One path was a **module-level constant**, frozen at import time before any fixture runs — so the fixture never saw it and never redirected it. Every test run appended synthetic data to the real production trajectory log: fabricated process IDs, invented counts, timestamps for events that never happened. **A third of that file turned out to be test data.**

**Why the first fix was insufficient.** Removing the contaminated rows fixes this instance and does nothing about the next module-level constant somebody adds. The generalisable fix is a guard that hashes every real data file before the suite runs and fails the run if anything outside the temporary directory changed — a test of the tests.

**What it produced.** [Document 10 §5](docs/10-testing.md), and a standing audit for import-scope path constants.

---

### 4. Outbound worked, inbound was silently dead

**Symptom.** The agent kept sending scheduled messages perfectly. It simply stopped answering anything I sent it — and because the outbound half was healthy and chatty, everything *looked* fine for longer than it should have.

**Root cause.** The messaging bridge's inbound webhook was no longer registered after a service restart. Outbound and inbound are separate paths through the same bridge, and only one of them had broken.

**Why the first fix was insufficient.** Re-registering the webhook fixed it that day. It came back, because nothing was watching the direction that had failed — and a monitor that reports on the messaging bridge *through* the messaging bridge cannot report that the bridge is down.

**What it produced.** An inbound round-trip check in the health monitor, and the rule that a monitor's delivery path must be independent of what it monitors.

---

## A control failing correctly

The write-ups above are failures. This is the other half, and it is the one that tells you whether any of it is working.

I asked the agent to install a small utility. Doing so via the package manager required taking ownership of a system directory — a `sudo` operation. The agent **stopped, refused to run the elevation unprompted, explained precisely what permission was being requested and why, and asked.**

That refusal was correct, and it was correct for a reason the agent could not see: granting the agent account write access to that directory would have handed it write access to binaries my *admin* account also executes, which is a clean privilege-escalation path from the agent to me. The right answer was not "run the command yourself" — it was that the task belonged on a different account entirely, and in fact would not have achieved its goal anyway.

Two things worth taking from it. The structural control — the agent runs as a least-privilege account that simply cannot elevate — did the work; the agent's good behaviour was the second layer, not the first. And **an agent asking for a permission grant is usually a signal that the task is on the wrong account**, not a request to approve.

---

## On cost

I am not publishing my monthly bill — it is a number about me rather than about the system, and it would be stale within weeks. What transfers is the shape:

I did publish figures in the [README](README.md), and the useful part is what they corrected. My estimate before pulling the data was "$10 in a quiet week, $100 in a heavy one." The measured numbers were roughly **five times that at both ends**. Three things I got wrong:

- **I assumed the automations dominated.** Over six weeks, interactive conversation cost about **twice** everything scheduled put together. The scheduled jobs are the *floor*, not the bulk.
- **The single most expensive job is trivial.** A dish reminder, firing every fifteen minutes, cost more than any other scheduled job by a distance. Nothing about the task is expensive. The frequency is the entire cost, and nobody audits the schedule of something that works.
- **Always-loaded context is a tax on every call, forever.** Anything in the identity file is re-sent every turn of every conversation and every job. A separate audit found roughly 85% of the always-loaded memory file was narrow, procedural or duplicated elsewhere — paid for on every single call. Memory discipline is a cost control before it is anything else.

The practical consequence is in [document 07](docs/07-cost.md): tier the models by how often a job runs, not by how important it feels — and go and read your provider's usage export in week one, not month six.

---

*Corrections and competing field experience are welcome — [open an issue](https://github.com/JTGD1/hermes-chief-of-staff/issues).*
