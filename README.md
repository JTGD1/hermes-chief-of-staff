# Build your own AI chief of staff

**A step-by-step guide to standing up an always-on AI assistant on a machine you own** — one that texts you a morning briefing before you get out of bed, books your restaurants, remembers why you decided things, runs jobs while you sleep, scours the internet for value on your behalf, and takes on the mundane work currently cluttering up your head. It asks before it spends anything.

Built on [Nous Research's Hermes Agent](https://github.com/NousResearch/hermes-agent). Everything above that line — the architecture, the controls, the automations, and the mistakes — is what this guide is about.

### Written for people who are not engineers

If you can open a terminal on your Mac and follow instructions, you can follow this. There is no code to write.

The method is simple, and it is the one I actually used: **you keep an AI assistant open in a chat window** — Claude, ChatGPT, Cursor, whatever you have — and it tells you exactly what to type. Every step here says which window to type it in, what to type, what a working result looks like, and what to do when it doesn't. When you get stuck, [there is a template](docs/01-foundation.md#1-what-you-need-beside-you-and-how-to-use-it) for asking your assistant to unstick you.

### What it takes

| | |
|---|---|
| **Time** | A weekend to something you can text. Two or three to something you'd trust unattended |
| **Hardware** | Any Mac you can leave switched on. A second-hand Mac mini is plenty |
| **Running cost** | About **$50 a week** in model usage once it is built, and I explain [where that goes](#what-it-costs-and-how-long-it-takes) |
| **Prerequisites** | [Five things](docs/01-foundation.md#prerequisites), all of which you probably already have |

**[→ Start with document 01](docs/01-foundation.md)**, and follow the *Next* block at the end of each one. Seventeen documents, in order, no guessing about what comes next.

---

## What it actually does

This arrives by text at 06:02, unprompted, every day. Names of family, household and contractors are replaced with role labels; nothing else is altered.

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

**Every chat app now offers a morning brief. This is not that**, and the difference is not the format — it is that this one knows where I live and what I care about. Local incident reports. Whether my line is running. Whether it will rain on the school run and whether the kids need sunscreen. The two or three things worth reading from a list I curate. Date ideas for my wife, both this week and for gaps in the calendar weeks out. On Fridays, a ranked set of things to do with the children at the weekend, conditioned on the forecast — which is how we ended up at an open-studios weekend and, memorably, a goat-eating contest on the Upper West Side. Only-in-New-York things that were happening a mile away and would otherwise have passed us entirely.

None of that is a smarter model. It is a model that has been told, once, where I live and who lives with me.

Three more things in the message above weren't asked for at all:

**Priority 2 isn't on the calendar.** It is the agent reading three separate entries, noticing the day compresses around the plumber, and saying so at 06:02 rather than at 09:55. Listing a calendar is easy. Noticing what a calendar implies is the job.

**"He's pushed it to the top of the inbox, which means a decision is stalling on you"** is inference from *how* the mail arrived, not from what it said.

**The second inbox item is the agent's own proposal** — a backup plan it wrote — sitting in its own approval queue, unactioned. It tells me what it wants to do and then waits.

Through the day I message it like a person: it drafts, looks things up, runs jobs on a schedule, and tells me when something is wrong. Anything consequential is either held for approval or structurally unavailable to the job that would do it.

**What you end up with, if you build it:**

- An agent running 24/7 on a dedicated machine, reachable by text message from anywhere.
- A memory architecture separating identity, working context, and a searchable decision journal — so it knows *why* you chose something six months ago, not just what.
- Scheduled automations: briefings, monitors, digests, inbox triage.
- Approval and capability controls on consequential actions, with the gaps written down.
- A resilience layer: health monitoring, backups verified off-machine, and an external alarm for when the box goes dark.
- A test suite guarding all of it.

[FIELD-NOTES.md](FIELD-NOTES.md) has three more real exchanges — including a screenshot of the approval gate refusing to complete a purchase — plus what is actually live versus only a pattern here, four failures written up honestly, and what it costs.

---

## Why bother, when the chat apps are this good?

Fair question, and it got harder to answer through 2026. You can do a great deal from a phone app now. Four things are different here, and only one of them is about capability.

**It already knows.** Not a long context window — a memory architecture holding who my family are, what we decided weeks ago and I have forgotten, and the constraints I would otherwise re-explain every time. An assistant that starts cold has to be told; this one has to be corrected. Most of the value here is in [documents 06](docs/06-memory.md) and [07](docs/07-seeding.md) for that reason — the architecture, and then actually filling it.

**The store is on hardware I own, and the aggregate never leaves in one piece.** Precisely, rather than as a slogan: every call still goes to a model provider, and nothing here is local inference. What differs is where the *accumulated* store lives — memory, journal, conversation history, credentials, logged-in sessions all sit on a machine in my flat rather than in a consumer product's account. So a call gets assembled from the slice a job needs, not from everything known about me: the thing booking a table has no business with anything financial. A consumer assistant with persistent memory holds the lot in one account, indexed together, on someone else's terms. Not flawless — narrow assembly is a discipline here before it is a mechanism, and the [security section](#security-model-and-its-limits) says where it stops.

**No model family owns it.** Everything routes through a provider gateway, so the model is a setting rather than a commitment: a cheap one for the bedtime facts, a strong one for anything that matters, a different vendor entirely the week somebody ships something better. Today's ranking will not be next year's, and open weights may end up mattering more than either. What makes switching cheap is that the part holding the accumulated value — the memory, the rules, the journal — is mine and stays put. Honest limit: I am still dependent on somebody's API, so this is optionality inside a market rather than independence, and prompts tuned to one family do not transfer for free.

**It is on my wrist.** It talks over ordinary text messages, so it is wherever my phone is. With three young children you frequently have one hand free, and most of what I send it is dictated — watch voice-to-text for short things, [Wispr Flow](https://wisprflow.ai) for a paragraph. That turns out to be the difference between a tool you use when you sit down and one you use when you think of something.

### What that adds up to

Over breakfast recently, my wife and I worked out that it was our seventh wedding anniversary. Neither of us had remembered. Wool, apparently, is the seventh-year gift.

Then I left, on a bike, to work. Somewhere on the ride on 6th Avenue I dictated a single message from my watch: find a stylish cashmere or merino sweater, use what you already know about her taste, in her size, and have a look at the team-colours line from that sports-merchandise brand — she keeps borrowing mine. Check what is genuinely in stock and what it costs. Email me the options.

By the time I sat down at my desk, a ranked shortlist was in my inbox. Real products, live prices, sizes actually available, direct links. Five minutes later a face-saving surprise was on its way.

Not world-changing. But exactly the kind of small, meaningful thing that quietly stops happening when family life is full.

Apple, Google and the rest will ship a version of this, probably inside a year, and theirs will be slicker than mine. It will also be the walled-garden version — their model, their store, their terms — which is the trade the three points above are about not making. In the meantime this takes half a weekend, and the part I did not expect to enjoy was coming out of it actually understanding how any of it works.

---

## Read what you came for

| If you are… | Start here |
|---|---|
| Curious what one actually does | [What it does](#what-it-actually-does) — a real briefing, then what it cost |
| Ready to build one | [Foundation](docs/01-foundation.md), then follow the **Next** block at the end of each document |
| Sceptical that any of this is real | [FIELD-NOTES](FIELD-NOTES.md) — what is live vs. only a pattern, and four failures written up honestly |
| An engineer or security reviewer | [LESSONS](LESSONS.md), [testing](docs/11-testing.md), [untrusted input](docs/13-untrusted-input.md), [control integrity](docs/17-control-integrity.md) |
| Here for the operating principles only | [LESSONS.md](LESSONS.md) — it stands alone |

---

## What this is, and is not

It is a **pattern guide and set of worked examples** — not a turnkey installer, not maintained software, not an independently audited security system. The implementation is Hermes-specific; most of the operating principles are not.

**The setup instructions are the cheap half.** The expensive half — the part that took several outages and a lot of wrong answers — is [LESSONS.md](LESSONS.md), where every principle carries the incident that produced it.

> **Last tested:** August 2026 · **Environment:** Mac mini (Apple silicon) · macOS 26 · Hermes Agent 0.20 · BlueBubbles 1.9 · OpenRouter
>
> No patch levels or commit hashes, deliberately: they date within weeks, and publishing the exact build of a machine like this narrows the guesswork for anyone who wants to probe one. Agent frameworks and platform behaviour move fast — confirm commands, and anything security-sensitive, against current upstream documentation rather than trusting a guide's snapshot.

---

## Who does what

Three layers, and it matters that you can tell them apart:

| Layer | Whose |
|---|---|
| Agent harness, messaging gateway, skills system, job scheduler, memory primitives, tool surface | **[Hermes Agent](https://github.com/NousResearch/hermes-agent) / Nous Research** |
| Personal configuration, integrations, operating architecture, automations, controls, monitoring, and the failures that produced them | **Mine**, built on top of Hermes |
| This guide, its prompts, reference patterns and failure analysis | **This repository** |

I have run an agent environment at work for close to a year, stood this personal one up on top of Hermes, broke it in interesting ways, and wrote down what the breaking taught me.

---

## Security model, and its limits

This is a personal system I run for myself. It has not been independently audited, and this section exists so nobody has to guess where the edges are.

**What it defends against:** an agent that is honest but wrong — acting on a misread instruction, a hallucinated fact, or a prompt injected into content it was asked to summarise — plus the ordinary operational failures: a credential leaked into a backup, a control relaxed during debugging, a monitor that stopped monitoring.

**The philosophy:** prefer removing a capability over instructing restraint. A job with no send tool cannot send, whatever a prompt talks it into. Where a restriction is only behavioural, this guide says so.

**Where the guarantees stop:**

- **Approval is scoped, not universal.** Hermes prompts on a curated set of dangerous command patterns, and its own documentation is explicit that this is *"a guardrail against an honest-but-wrong agent… not a sandbox against a deliberately adversarial process"* ([Hermes security docs](https://hermes-agent.nousresearch.com/docs/user-guide/security)). Different tools and integrations have different approval semantics. Anything you need held must be held by a control you can name.
- **Behavioural rules are defence in depth, not boundaries.** Instructions in an identity file shape behaviour reliably enough to be worth writing and never reliably enough to be the only thing standing between you and a bad outcome.
- **A compromised host defeats everything above it.** Application-layer controls assume the machine and its credentials are yours. If the box is taken or the account is owned, none of this helps — which is why [disk encryption](docs/01-foundation.md) is treated as a real decision rather than a checkbox.
- **Untrusted content is handled structurally where practical** — capabilities removed from jobs that read the outside world — and by convention where not. [Document 13](docs/13-untrusted-input.md) says which is which.
- **Per-job tool scoping does not cover every path.** In my own system it governs agent-driven jobs and is simply *not in the path* for browser automation, which runs as direct scripted control of the browser with no toolset gating at all. That is a control asserted at the wrong layer, found by audit rather than by design, and it is written up in [control integrity](docs/17-control-integrity.md) because it is the most instructive mistake in here.
- **Do not give an agent autonomous authority over anything irreversible.** Custody keys, payments, trading, transfers, deletions that cannot be undone. Not because the controls here are weak, but because the failure mode is unbounded and the upside is convenience.

If you find something in here that is wrong or overclaimed, [open an issue](https://github.com/JTGD1/hermes-chief-of-staff/issues) — corrections are the most useful thing anyone can send.

---

## What it costs, and how long it takes

**Time.** A weekend gets you a working agent you can text, with a morning briefing. Another few evenings adds Google, memory and cost controls. The [resilience layer](docs/10-resilience.md) is a further evening and is not optional. Call it two to three weekends to something you would trust unattended — most of it waiting on installs and consent screens rather than typing.

**Hardware.** A dedicated always-on machine; a base-spec Mac mini is more than enough, since the agent is waiting on API calls rather than computing. Second-hand is fine. Add an external drive for [backups](docs/10-resilience.md), and a UPS if you turn on disk encryption.

**Running cost.** Roughly **$50 in a quiet week**, and a few hundred in a week of heavy building. The build is largely done now, so I expect to sit near the lower figure and for it to drift down as prices fall. *(These are the provider's own per-call estimates rather than a reconciled invoice — right order of magnitude, not audited.)*

Three things about that surprised me, and they are more useful than the totals:

- **I guessed low** — by about a factor of three. Read your provider's usage export in week one, not month two.
- **Conversation is the bulk, not the automations.** Interactive use cost roughly twice everything scheduled put together.
- **Two jobs polling too fast were two thirds of all scheduled spend.** A dish reminder on a fifteen-minute poll against something that changes fortnightly; a memo writer on a five-minute poll against something that changes every couple of days. Both worked perfectly the whole time — nobody audits the schedule of a job that works. For every scheduled job, write down how often the thing it watches *actually* changes and compare. That is the whole of [cost governance](docs/08-cost.md), and it found more money in an afternoon than model tiering ever did.

**Always-loaded context is the other tax.** Every token in your identity and memory files is re-sent on every call, forever. An audit here found 85% of that file did not need to be there.

Set a **hard spend cap on the API key** before you build anything ([provider setup](docs/02-provider-and-security.md)), lower than you think you need. That converts an unknown into a bounded experiment. Routing frequent mechanical jobs to cheaper models cuts all of this materially — but capability falls off on exactly the multi-step reasoning that makes an agent useful, so put cheap models on fetching and formatting rather than judgement, and **read the provider's data-retention terms** before pointing a personal agent at one.

---

## Read in this order

**Build it**

| | |
|---|---|
| [01 — Foundation](docs/01-foundation.md) | Machine, accounts, remote access, install |
| [02 — Provider and security](docs/02-provider-and-security.md) | Model provider, spend caps, the approval gate, secrets |
| [03 — Messaging and always-on](docs/03-messaging-and-service.md) | The messaging bridge, launchd service, first briefing |
| [04 — Interaction conventions](docs/04-interaction.md) | Message reactions as an approval and status protocol |
| [05 — Google Workspace](docs/05-google-workspace.md) | OAuth, the scope trap, never-delete-email |
| [06 — Memory](docs/06-memory.md) | The knowledge architecture, and retrieval that works |
| [07 — Seeding](docs/07-seeding.md) | Filling the empty architecture: the interview, and what never goes in |
| [08 — Cost](docs/08-cost.md) | Model tiering, session controls |
| [09 — Automation](docs/09-automation.md) | Six cron pipeline patterns, per-job scoping |
| [10 — Resilience](docs/10-resilience.md) | Health monitor, backup, resource hygiene |

**Keep it honest** — the sections most builds skip, and shouldn't

| | |
|---|---|
| [11 — Testing and verification](docs/11-testing.md) | The regression net, and how to prove a fix actually works |
| [12 — Self-modification](docs/12-self-modification.md) | When the agent edits its own skills and memory |
| [13 — Untrusted input](docs/13-untrusted-input.md) | Prompt injection, structurally rather than by asking nicely |

**Extend it**

| | |
|---|---|
| [14 — Advanced](docs/14-advanced.md) | Real web reading, a persistent browser, offload, second profiles |
| [15 — Upstream drift](docs/15-upstream-drift.md) | Staying current with a fork, without taking a fix that weakens you |
| [16 — Starter pack](docs/16-starter-pack.md) | Sixteen things worth building, and the trap in each |
| [17 — Control integrity](docs/17-control-integrity.md) | Knowing your restrictions are still restrictions |

**Reference**

- [LESSONS.md](LESSONS.md) — the operating principles, each with the incident that produced it
- [FIELD-NOTES.md](FIELD-NOTES.md) — what is live, what is only a pattern, and four failures
- [`prompts/`](prompts/) — nine paste-ready prompts, attached to the documents that use them
- [`skeletons/`](skeletons/) — illustrative code for the resilience layer

---

## How to work through it

**Read the documents in order, 01 to 17.** Each explains a decision, then ends with a **Next** block naming exactly what to run and where to go. Follow that and you will not get lost.

**Start with [01 — Foundation](docs/01-foundation.md).** It opens with the conventions the whole guide depends on: the three windows you will be typing into, how placeholders work, when to paste and when to type, and the vocabulary. Ten minutes there saves an evening later.

**Document 10 is the finish line for the core build** — at that point you have something you could reasonably leave running. 11 to 13 are what keep it honest and are the sections most builds skip. 14 to 17 are additive, in any order.

**All you need beside you is an AI assistant in a chat window** — I used Claude, in Cowork; ChatGPT, Cursor or Claude Code do the same job. It does not have to run commands for you.

That is not a caveat, it is the method. This took several hundred exchanges with an assistant: translating what the machine said back into plain language, choosing between options it offered, diagnosing errors, and checking whether "done" meant done. [Foundation §1](docs/01-foundation.md#1-what-you-need-beside-you-and-how-to-use-it) has the paste-ready template for when you are stuck — give it this guide's URL, say which window you are in, and paste the whole error.

---

## On authorship, and on AI

This guide describes a system I run and failures I hit personally. I used AI coding agents heavily to build it, test it, argue with it, and edit this material — including having a second agent review the guide and find real errors in it, some of which are written up in [FIELD-NOTES](FIELD-NOTES.md).

That is part of the point rather than an asterisk on it. Modern coding agents meaningfully expand what a technically fluent non-engineer can build and operate directly, and this repository is both a useful guide and a worked example of that shift. The claims, the judgment and the recommendations are mine, and so are any errors — [tell me about them](https://github.com/JTGD1/hermes-chief-of-staff/issues).

---

*Pattern guide, offered as-is. No warranty, no support. [MIT licensed](LICENSE) — fork it, argue with it, make it yours.*
