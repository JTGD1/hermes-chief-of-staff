# Field notes

The rest of this repository is a guide. This is the evidence behind it: what is actually running, what isn't, and four failures written up honestly.

---

## What is live, what is only a pattern

Guides make everything sound equally solid. This is the split for my own system, which has been running for about six weeks.

| | Status |
|---|---|
| Always-on gateway, message routing by sender, second profile | **Live**, continuously |
| Morning briefing and other scheduled pipelines | **Live** — dozens of jobs firing on their own schedules |
| Memory: identity file, working context, tagged vault doubling as decision journal | **Live**, including concept-based retrieval that finds relevant decisions with no keyword overlap. The vault and the journal are one mechanism here; [doc 06](docs/06-memory.md) describes them as separable roles, which is a design distinction rather than a running one |
| Health monitor, external dead-man's switch, verified off-machine backup | **Live** |
| Resource-limit fixes on both launch paths, FD watchdog, session recycler | **Live**, recycler shipping disabled by design |
| Per-job tool scoping | **Live for agent-driven jobs, and not in the path for browser automation** — those run as direct scripted browser control with no toolset consulted. See [control integrity §4](docs/16-control-integrity.md) |
| Memory provenance gate | **Live.** Four candidates through it, one held. Small sample; I would not draw conclusions from it |
| Control registry, authorisation provenance | **Partial** — registry live, citation-binding still being hardened |
| Per-job recipient maps | **Partial.** The weakness in [doc 16 §3](docs/16-control-integrity.md) is a real gap here, not a hypothetical |
| Browser automation, offload to a second machine | **Experimental** |
| [15 — starter pack](docs/15-starter-pack.md) | **Mixed.** Some live, some built and idle, some genuinely just a pattern |

Everything in [`skeletons/`](skeletons/) is illustrative. It carries the decisions that matter and leaves environment-specific bodies unimplemented.

---

## What it actually looks like

Four real exchanges. Family, household and contractor names are replaced with role labels; nothing else is altered.

### The morning briefing

Arrives by text at 06:02, unprompted.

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

Three things there weren't asked for. Priority 2 isn't on the calendar — it's the agent noticing the day compresses around the plumber and saying so at 06:02 rather than 09:55. "He's pushed it to the top of the inbox, which means a decision is stalling on you" is inference from *how* the mail arrived, not what it said. And the second inbox item is the agent's own backup proposal, sitting in its own approval queue, unactioned.

### The approval gate, holding

I asked it to put together a wine order. It used a real browser, built the cart on the retailer's live site, verified every line against the cart rather than its own notes, then stopped:

![An agent message reading: I've built and verified the cart but stopped short of checkout — that needs your payment details and explicit sign-off per standing policy. Cart is live at astorwines.com/shoppingcart.aspx (redacted delivery ZIP already set). Say go and I'll consider it confirmed for you to complete, or let me know if you want any last changes first.](assets/approval-gate-holding.png)

My first draft of this section said checkout was blocked because the agent holds no payment credentials — capability absent, instruction second. I checked before publishing, and it was wrong. There is no stored card anywhere on the machine. But a retailer's site held a live authenticated session with about a year left to run, and **a logged-in session is a purchase capability.** Nothing structural stopped a one-click checkout.

What stopped it was a rule, loaded every turn, naming this exact case:

> "ALWAYS get my explicit approval before: sending money or any payment/transfer; completing a paid booking or purchase; sending email or messages to third parties; deleting files or running destructive shell commands; deleting or permanently altering calendar events, Drive files, Google Docs, or Google Sheets; changing your own security/config."

So a behavioural control held, not a structural one — in a guide that argues repeatedly that structural beats behavioural. The audit then found four more sites with live transact-capable sessions, two of them entirely dormant and since closed, and established that per-job tool scoping isn't in that path at all. The full write-up is in [control integrity §4](docs/16-control-integrity.md).

Note what it did *not* do: it did not claim the order was placed, and it did not summarise the cart from memory.

### Booking a table, with an opinion

> **Me:** Can you give me suggestions for dinner for three people on Tuesday, September 22, ideally somewhere cool that I'd like to go and that won't…
>
> **Agent:** Two real Sept 22 hits at 8pm ± 30min, both flexible for a same-day drop to 2:
>
> **Crown Shy** (70 Pine St, FiDi) — 7:30, 7:45, 8:00, 8:15, 8:30, 8:45, 9:00pm all open, Dining Room. Straightforward to shrink to 2 people day-of since it's Dining Room seating, not a fixed setup. Infatuation's honest take, though: they've cooled on it since 2022 — call it "reliable but no longer exciting, a solid utility spot when you're near [neighbourhood]," Good tier (7-ish). Not really "cool" by their own read anymore, just dependable.
>
> **Bar Bianchi** (5 Ave A, East Village) — 7:00 through 9:30pm wide open, Dining Room or Patio. This one's genuinely on-vibe for "cool": Infatuation calls it a convincing "Milanese piazza" scene, buzzy, good spritzes, Italian small plates + pasta + veal Milanese. Unrated by Infatuation (they only score full-meal spots and this reads more scene-forward), but it's the more interesting of the two and reads as easy to adjust to 2 people.

"Two *real* hits" is the part that matters — it queried the booking platforms with the actual date and party size rather than leaving me to discover the places were full. And it volunteered the review source's *negative* drift on the first option instead of selling me what I'd asked for.

### And the register it uses with a three-year-old

> Guess what fruit looks like it fell from outer space? The dragon fruit! Cut it open and inside is bright purple flesh, speckled all over with tiny black seeds - like someone sprinkled it with stars. It grows on a cactus, of all things, climbing up on a curly, twisty vine. Take a bite and it tastes cool and a little sweet, like a strawberry and a kiwi decided to share a secret.

One scheduled job each evening, one message covering every child, each on whatever they are currently obsessed with. It costs almost nothing and it is the feature my family notices.

---

## Four failures

Symptom, cause, why the first fix wasn't enough, what it changed.

### 1. Everything failed at once, for four different reasons

**Symptom.** A long-running session started failing every operation at once — "too many open files" on anything touching a descriptor.

**Cause.** File-descriptor exhaustion. Four controls existed that should have caught or prevented it, all marked verified, each broken differently:

- The resource-limit fix was applied to the supervised daemon's service definition. The interactive process launches from a shell and inherits the shell's `ulimit -n`. Two launch paths, one fix.
- The watchdog was counting the wrong thing (failure 2).
- The recycler had only ever been observed correctly declining to act, so its acting path was unproven.
- A leak fix had shipped and been verified — in a fresh process. The process it was written for had been up for weeks, running the old code in memory.

**Why the first fix wasn't enough.** It was correct, tested, and inert. Resource limits are read at process start, so applying one to a running process changes nothing, and verifying it in a fresh instance proves the fix works while proving nothing about the process that is actually failing.

### 2. The monitor was wrong by 86%

**Symptom.** None. That's the point.

**Cause.** The file-descriptor watchdog counted lines of `lsof` output. That output includes a header and non-descriptor rows — working directory, the executable, every mapped library. Measured against a hand count: **93 lines reported against 50 actual descriptors.** The inflation scales with mapped libraries, so it is worst on the longest-lived process, which is the one you're watching.

**Why the first fix wasn't enough.** There was no first fix — nothing detected it. The tests passed, because they asserted against mocked output shaped the way the buggy parser expected. It surfaced when an outside reviewer read the code and asked how the number was derived.

Correcting it left the historical series half one measurement method and half another. Fitting a curve across the join would have produced confident nonsense, so the old points had to be tagged and never mixed in.

### 3. The tests were writing into production

**Symptom.** None again. Green suite throughout.

**Cause.** The isolation fixture redirected the paths it was told about. One path was a module-level constant, frozen at import before any fixture runs, so the fixture never saw it. Every test run appended synthetic data to the real trajectory log — fabricated process IDs, invented counts, timestamps for events that never happened. **A third of that file turned out to be test data.**

**Why the first fix wasn't enough.** Removing the bad rows fixes this instance and nothing about the next module-level constant somebody adds. The generalisable version hashes every real data file before the suite and fails the run if anything outside the temp directory changed — a test of the tests. Written up in [doc 10 §5](docs/10-testing.md).

### 4. Outbound worked, inbound was silently dead

**Symptom.** The agent kept sending scheduled messages perfectly and stopped answering anything I sent it. Because the outbound half was healthy and chatty, it looked fine for longer than it should have.

**Cause.** The messaging bridge's inbound webhook was no longer registered after a service restart. Inbound and outbound are separate paths through the same bridge, and only one had broken.

**Why the first fix wasn't enough.** Re-registering fixed it that day and it came back, because nothing watched the direction that had failed — and a monitor reporting on the messaging bridge *through* the messaging bridge cannot report that the bridge is down.

---

## A control working

I asked the agent to install a small utility. Doing it via the package manager needed ownership of a system directory — a `sudo` operation. It stopped, refused to run the elevation unprompted, explained exactly what was being requested, and asked.

The refusal was right for a reason it couldn't see: giving the agent account write access to that directory would have handed it write access to binaries my *admin* account also executes, which is a clean escalation path from the agent to me. The right answer wasn't "run the command yourself" — the task belonged on a different account, and wouldn't have worked anyway.

Two things worth taking from it. The structural control — a least-privilege account that simply cannot elevate — did the work; the good behaviour was the second layer. And **an agent asking for a permission grant usually means the task is on the wrong account**, not that the permission should be granted.

---

## On cost

Roughly **$50 in a quiet week**, and a few hundred in a week of heavy building. The build is largely done now, so I expect to sit near the lower figure and for it to drift down as model prices fall and cheaper models start clearing the bar I set for what may see this data.

Three things I got wrong before checking the actual usage data:

- **I assumed the automations dominated.** Interactive conversation cost about twice everything scheduled put together. The scheduled jobs are the floor, not the bulk.
- **Two jobs polling too fast were two thirds of all scheduled spend.** A dish reminder on a fifteen-minute poll against something that changes fortnightly; a memo writer on a five-minute poll against something that changes every couple of days. Both worked perfectly the whole time. Nobody audits the schedule of a job that works.
- **Always-loaded context is a tax on every call, forever.** An audit found roughly 85% of that file was narrow, procedural or duplicated elsewhere, and paid for on every single call.

Go and read your provider's usage export in week one, not month two.

---

*Corrections and competing field experience welcome — [open an issue](https://github.com/JTGD1/hermes-chief-of-staff/issues).*
