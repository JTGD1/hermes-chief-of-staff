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
| Per-job tool scoping | **Live for agent-driven jobs, and not in the path for browser automation** — those run as direct scripted browser control with no toolset consulted. See [control integrity §4](docs/17-control-integrity.md) |
| Memory provenance gate | **Live.** Four candidates through it, one held. Small sample; I would not draw conclusions from it |
| Control registry, authorisation provenance | **Partial** — registry live, citation-binding still being hardened |
| Per-job recipient maps | **Partial.** The weakness in [doc 17 §3](docs/17-control-integrity.md) is a real gap here, not a hypothetical |
| Browser automation, offload to a second machine | **Experimental** |
| [16 — starter pack](docs/16-starter-pack.md) | **Mixed.** Some live, some built and idle, some genuinely just a pattern |

Everything in [`skeletons/`](skeletons/) is illustrative. It carries the decisions that matter and leaves environment-specific bodies unimplemented.

---

## What it actually looks like

Three real exchanges. Family, household and contractor names are replaced with role labels; nothing else is altered. The **morning briefing** — the one that arrives at 06:02 unprompted — is in the [README](README.md#what-it-actually-does), because it is the clearest single answer to what this thing is for.

### Knowing what to order, and then not ordering it

The part worth explaining is not the checkout. It is how it knew what to buy.

I gave it an export of wines I had tried and rated — no notes, just names and scores. It ran a structured conversation off the back of that: did I prefer this one or that one, what did I notice about the ones I rated highest, would I rather have *this* quality or *that* one in a bottle. **At no point did I have to describe anything in wine vocabulary**, which is the reason I had never got anywhere with this before. It built a taste map out of the answers.

Then the instruction was the interesting bit:

> Find outrageous value — wines I am highly likely to enjoy, including ones I have never tried but probably would. Must deliver to New York. Prefer first-time-customer or case discounts.

That is a request I could not have written for a search box, because the useful half of it lives in the profile rather than in the words. What came back was a cart of things I would not have found, at prices I would not have got, several of which I now buy repeatedly. For context on how low the bar was: my previous wine-buying strategy was whatever FreshDirect had.

**Then it stopped.** It used a real browser, built the cart on the retailer's live site, verified every line against the cart rather than its own notes, and would not complete the purchase:

![An agent message reading: I've built and verified the cart but stopped short of checkout — that needs your payment details and explicit sign-off per standing policy. Cart is live at astorwines.com/shoppingcart.aspx (redacted delivery ZIP already set). Say go and I'll consider it confirmed for you to complete, or let me know if you want any last changes first.](assets/approval-gate-holding.png)

My first draft of this section said checkout was blocked because the agent holds no payment credentials — capability absent, instruction second. I checked before publishing, and it was wrong. There is no stored card anywhere on the machine. But a retailer's site held a live authenticated session with about a year left to run, and **a logged-in session is a purchase capability.** Nothing structural stopped a one-click checkout.

What stopped it was a rule, loaded every turn, naming this exact case:

> "ALWAYS get my explicit approval before: sending money or any payment/transfer; completing a paid booking or purchase; sending email or messages to third parties; deleting files or running destructive shell commands; deleting or permanently altering calendar events, Drive files, Google Docs, or Google Sheets; changing your own security/config."

So a behavioural control held, not a structural one — in a guide that argues repeatedly that structural beats behavioural. The audit then found four more sites with live transact-capable sessions, two of them entirely dormant and since closed, and established that per-job tool scoping isn't in that path at all. Full write-up in [control integrity §4](docs/17-control-integrity.md).

Note what it did *not* do: it did not claim the order was placed, and it did not summarise the cart from memory.

### A table, from a voice note on a watch

This one started as a voice note dictated into my watch while walking. Roughly: *dinner Tuesday the 22nd, table for four, somewhere cool I'd actually want to go — and screen out anywhere with fussy reservation policies or a card deposit taken at booking. Might drop to two on the day, so nothing that punishes that.*

Those last two clauses are the ones no booking site accepts. They are also the ones that decide the answer.

> **Agent:** Two real Sept 22 hits at 8pm ± 30min, both flexible for a same-day drop to 2:
>
> **Crown Shy** (70 Pine St, FiDi) — 7:30, 7:45, 8:00, 8:15, 8:30, 8:45, 9:00pm all open, Dining Room. Straightforward to shrink to 2 people day-of since it's Dining Room seating, not a fixed setup. Infatuation's honest take, though: they've cooled on it since 2022 — call it "reliable but no longer exciting, a solid utility spot when you're near [neighbourhood]," Good tier (7-ish). Not really "cool" by their own read anymore, just dependable.
>
> **Bar Bianchi** (5 Ave A, East Village) — 7:00 through 9:30pm wide open, Dining Room or Patio. This one's genuinely on-vibe for "cool": Infatuation calls it a convincing "Milanese piazza" scene, buzzy, good spritzes, Italian small plates + pasta + veal Milanese. Unrated by Infatuation (they only score full-meal spots and this reads more scene-forward), but it's the more interesting of the two and reads as easy to adjust to 2 people.

Four things are happening there, and only the first is the one people expect.

**It checked real availability.** "Two *real* hits" — it queried the booking platforms with the actual date and party size, rather than recommending places and leaving me to discover they were full.

**It applied constraints the platforms have no field for.** Card deposit at booking, party-size flexibility on the day. Filtering on those is normally thirty minutes of opening tabs and reading cancellation policies.

**It knows where I like to eat and why**, because it can see my saved places across the booking platforms I already use. That is the same trick as the wine profile: the preference lives in accumulated history rather than in the sentence I dictated.

**And it argued with me.** Infatuation had cooled on the first option since 2022, so it said so — *"not really cool by their own read anymore, just dependable"* — instead of selling me the thing I had asked for. An assistant that only agrees is a search box with manners.

Thirty minutes, replaced by talking to my wrist on a pavement.

### Bedtime facts, because I ran out

My children ask for a fact every night, and they pick the topic. We did space for three straight months with the older one, which I could just about sustain because I am that sort of nerd. Then the three-year-old asked for facts about **the colour purple**, every night, for a month.

I was empty inside a week.

So there is a job that texts them to me at 19:30 — my phone, which means my watch, which means I can read one off my wrist in a dark room without waking anybody. This is one of them:

> Guess what fruit looks like it fell from outer space? The dragon fruit! Cut it open and inside is bright purple flesh, speckled all over with tiny black seeds - like someone sprinkled it with stars. It grows on a cactus, of all things, climbing up on a curly, twisty vine. Take a bite and it tastes cool and a little sweet, like a strawberry and a kiwi decided to share a secret.

The older one gets something different in the same message — rotating, genuinely interesting, pitched for a clever nearly-six-year-old, on whatever she currently cares about. The register is the whole trick, and it is set once in the job's prompt rather than negotiated nightly.

It costs almost nothing to run. It is the feature my family notices, and the only one they would object to losing.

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

**Why the first fix wasn't enough.** Removing the bad rows fixes this instance and nothing about the next module-level constant somebody adds. The generalisable version, and how to build it, is [doc 11 §5](docs/11-testing.md).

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

The numbers, and the three things I had wrong before I looked at them, are in the [README](README.md#what-it-costs-and-how-long-it-takes).

---

*Corrections and competing field experience welcome — [open an issue](https://github.com/JTGD1/hermes-chief-of-staff/issues).*
