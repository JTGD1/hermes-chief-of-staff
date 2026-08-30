# Build your own AI chief of staff

A step-by-step guide to running an always-on AI assistant on a machine you own, and that could potentially change your life. Mine texts me a briefing at 06:02, books restaurants, keeps my kids entertained, remembers decisions I have forgotten, runs research jobs overnight, and never forgets a birthday.

Built on [Nous Research's Hermes Agent](https://github.com/NousResearch/hermes-agent). This guide covers everything above that line: the architecture, the controls, the automations, and the mistakes.

### Written for people who are not engineers

If you can open a terminal on your Mac and follow instructions, you can follow this. There is no code to write.

The method is the one I actually used. You keep an AI assistant open in a chat window (Claude, ChatGPT, Cursor, whatever you have) and it tells you what to type. Every step here names the window to type it in, the thing to type, what a working result looks like, and what to do when it doesn't. When you get stuck, [there is a template](docs/01-foundation.md#1-what-you-need-beside-you-and-how-to-use-it) for asking your assistant to unstick you.

### What it takes

| | |
|---|---|
| **Time** | A weekend to something you can text. Two or three to something you'd trust unattended |
| **Hardware** | Any Mac you can leave switched on. A second-hand Mac mini is plenty |
| **Running cost** | About **$50 a week** in model usage once it is built ([where that goes](#cost-effort-to-build)) |
| **Prerequisites** | [Five things](docs/01-foundation.md#prerequisites), all of which you probably already have |

**[→ Start with document 01](docs/01-foundation.md)**, and follow the *Next* block at the end of each one. Seventeen documents, in order.

---

## What it actually does

Example: this arrives by text at 06:02, unprompted, every day. Names of family, household and contractors are replaced with role labels; nothing else is altered.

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

Every chat app offers a morning brief now. Most produce something that would suit anybody. This one knows which subway line I take and whether it is running this morning, that the kids go out before nine, and that UV 6.7 means sunscreen on two of the three. It pulls the two or three things worth reading from a list I curate. It suggests date ideas for my wife, both for this week and for gaps in the calendar a month out. On Fridays it ranks things to do with the children against the weekend forecast, which is how we ended up at an open-studios weekend and, memorably, a goat-eating contest on the Upper West Side. Both were a mile away, and both would have passed us entirely.

All of that comes from a model that was told, once, where I live and who lives with me.

Three things in the message above were not asked for at all.

Priority 2 is not on the calendar. The agent read three separate entries, worked out that the day compresses around the plumber, and told me at 06:02 instead of at 09:55, which is when I would have worked it out myself.

The line about the contractor pushing mail to the top of the inbox is inference from *how* the mail arrived, not from what it said.

The second inbox item is the agent's own proposal, a backup plan it wrote, sitting in its own approval queue. It tells me what it wants to do and then waits.

Through the day I message it like a person: it drafts, looks things up, runs jobs on a schedule, and tells me when something is wrong. Anything consequential is either held for approval or structurally unavailable to the job that would do it.

### Knowing what to order, and then not ordering it

I gave it an export of wines I had tried and rated, with no notes, just names and scores. It ran a structured conversation off the back of that: did I prefer this one or that one, what did I notice about the ones I rated highest. **At no point did I have to describe anything in wine vocabulary**, which is why I had never got anywhere with this before. Then:

> Find outrageous value: wines I am highly likely to enjoy, including ones I have never tried but probably would. Must deliver to New York. Prefer first-time-customer or case discounts.

That is a request I could not have written for a search box, because the useful half of it lives in the profile rather than in the words. What came back was a cart of things I would not have found, at prices I would not have got, several of which I now buy repeatedly.

Then it stopped. It used a real browser, built the cart on the retailer's live site, verified every line against the cart rather than its own notes, and would not complete the purchase:

![An agent message reading: I've built and verified the cart but stopped short of checkout — that needs your payment details and explicit sign-off per standing policy. Cart is live at (retailer and delivery ZIP redacted). Say go and I'll consider it confirmed for you to complete, or let me know if you want any last changes first.](assets/approval-gate-holding.png)

There is no stored card anywhere on the machine, but the retailer's site held a live authenticated session, and **a logged-in session is a purchase capability.** Nothing structural stopped a one-click checkout. What stopped it was a standing rule, loaded every turn, naming this exact case. A behavioural control held where no structural one existed, and the audit that followed found four more sites with live transact-capable sessions, two of them dormant and since closed. Written up in [control integrity §4](docs/17-control-integrity.md).

### Bedtime facts, because I ran out

My children ask for a fact every night and they pick the topic. We did space for three months. Then the three-year-old asked for facts about the colour purple, every night, for a month. I was empty inside a week.

So there is a job that texts them to me at 19:30: my phone, which means my watch, which means I can read one off my wrist in a dark room without waking anybody. The older one gets something different in the same message, pitched for a clever nearly-six-year-old, on whatever she currently cares about. The register is set once in the job's prompt rather than negotiated nightly.

It costs almost nothing to run. It is the feature my family notices, and the only one they would object to losing.

**What you end up with, if you build it:**

- An agent running 24/7 on a dedicated machine, reachable by text message from anywhere.
- A memory architecture separating identity, working context, and a searchable decision journal, so it knows *why* you chose something six months ago and not just what.
- Scheduled automations: briefings, monitors, digests, inbox triage.
- Approval and capability controls on consequential actions, with the gaps written down.
- A resilience layer: health monitoring, backups verified off-machine, and an external alarm for when the box goes dark.
- A test suite guarding all of it.

---

## Why bother, when the chat apps are this good?

The gap narrowed through 2026. You can do a great deal from a phone app now. Four things are different here.

**It already knows things.** There is a memory architecture underneath holding who my family are, what we decided a month ago that I have since forgotten, and the constraints I would otherwise repeat every time. Most of the value in this guide is in [document 06](docs/06-memory.md) and [07](docs/07-seeding.md) for that reason: the architecture, and then actually filling it.

**The store is on hardware I own, and the aggregate never leaves in one piece.** Every call still goes to a model provider and none of this is local inference, so the difference is not where the computing happens. It is where the accumulated store lives. Memory, journal, conversation history, credentials and logged-in sessions all sit on a machine in my flat rather than in a consumer product's account, so each call gets assembled from the slice one job needs: the thing booking a table has no business with anything financial. A consumer assistant with persistent memory holds the lot in one account, indexed together, on someone else's terms. Narrow assembly is a discipline here before it is a mechanism, and the [security section](#security-model-limits) says where it stops.

**No model family owns it.** Everything routes through a provider gateway, so the model is a setting rather than a commitment: a cheap one for the bedtime facts, a strong one for anything that matters, a different vendor entirely the week somebody ships something better. Today's ranking will not be next year's, and open weights may end up mattering more than either. Switching stays cheap because the part holding the accumulated value, the memory and the rules and the journal, is mine and stays put. I am still dependent on somebody's API, so this is optionality inside a market rather than independence, and prompts tuned to one family do not transfer for free.

**It is on my wrist.** It talks over ordinary text messages, so it is wherever my phone is. With three young children you frequently have one hand free, and most of what I send it is dictated: watch voice-to-text for short things, [Wispr Flow](https://wisprflow.ai) for a paragraph. I use it when I think of something rather than when I sit down.

### What that adds up to

Over breakfast recently, my wife and I worked out that it was our seventh wedding anniversary. Neither of us had remembered. Wool, apparently, is the seventh-year gift.

Then I left, on a bike, to work. Somewhere on 6th Avenue I dictated a single message from my watch: find a stylish cashmere or merino sweater, use what you already know about her taste, in her size, and look at the team-colours line from that sports-merchandise brand, since she keeps borrowing mine. Check what is genuinely in stock and what it costs. Email me the options.

By the time I sat down at my desk, a ranked shortlist was in my inbox. Real products, live prices, sizes actually available, direct links. Five minutes later a face-saving surprise was on its way.

Small, and exactly the kind of thing that quietly stops happening when family life is full.

Apple, Google and the rest will ship a version of this, probably inside a year, and theirs will be slicker than mine. Theirs will also be the walled-garden version: their model, their store, their terms. In the meantime this takes half a weekend, and you come out of it understanding how it works.

---

## How/where to begin

| If you are… | Start here |
|---|---|
| Curious what one actually does | [What it does](#what-it-actually-does), a real briefing and then what it cost |
| Ready to build one | [Foundation](docs/01-foundation.md), then follow the **Next** block at the end of each document |
| Sceptical that any of this is real | [What is live and what is only a pattern](#what-this-repo-is-and-isnt), an honest status table for my own system |
| An engineer or security reviewer | [LESSONS](LESSONS.md), [testing](docs/11-testing.md), [untrusted input](docs/13-untrusted-input.md), [control integrity](docs/17-control-integrity.md) |
| Here for the operating principles only | [LESSONS.md](LESSONS.md), which stands alone |

---

## What this repo is (and isn't)

It is a **pattern guide and set of worked examples**, not a turnkey installer, not maintained software, not an independently audited security system. The implementation is Hermes-specific; most of the operating principles are not.

The operating principles are in [LESSONS.md](LESSONS.md), where every principle carries the incident that produced it.

**What is live in my own system, and what is only a pattern.** Read the guide against this:

| | Status |
|---|---|
| Always-on gateway, message routing by sender, second profile | **Live**, continuously |
| Morning briefing and other scheduled pipelines | **Live**, dozens of jobs on their own schedules |
| Memory: identity file, working context, tagged vault doubling as decision journal | **Live**, including concept-based retrieval that finds decisions with no keyword overlap |
| Health monitor, external dead-man's switch, verified off-machine backup | **Live** |
| Resource-limit fixes on both launch paths, FD watchdog, session recycler | **Live**, recycler shipping disabled by design |
| Per-job tool scoping | **Live for agent-driven jobs, not in the path for browser automation**, which runs as direct scripted control with no toolset consulted ([control integrity §4](docs/17-control-integrity.md)) |
| Per-job recipient maps | **Live**, verified with a real refusal and watched for drift |
| Memory provenance gate | **Live.** Four candidates through it, one held. Small sample |
| Control registry, authorisation provenance | **Partial.** Registry live, citation-binding still being hardened |
| Retrieval and miss logging | **Not built.** Prescribed in [doc 06](docs/06-memory.md), and [doc 07](docs/07-seeding.md)'s first verification test assumes it |
| Browser automation, offload to a second machine | **Experimental** |
| [16 — starter pack](docs/16-starter-pack.md) | **Mixed.** Some live, some built and idle, some genuinely just a pattern |

Everything in [`skeletons/`](skeletons/) is illustrative: it carries the decisions that matter and leaves environment-specific bodies unimplemented.

> **Last tested:** August 2026 · **Environment:** Mac mini (Apple silicon) · macOS 26 · Hermes Agent 0.20 · BlueBubbles 1.9 · OpenRouter
>
> No patch levels or commit hashes, deliberately: they date within weeks, and publishing the exact build of a machine like this narrows the guesswork for anyone who wants to probe one. Agent frameworks and platform behaviour move fast, so confirm commands, and anything security-sensitive, against current upstream documentation rather than trusting a guide's snapshot.

---

## Who does what

Three layers:

| Layer | Whose |
|---|---|
| Agent harness, messaging gateway, skills system, job scheduler, memory primitives, tool surface | **[Hermes Agent](https://github.com/NousResearch/hermes-agent) / Nous Research** |
| Personal configuration, integrations, operating architecture, automations, controls, monitoring, and the failures that produced them | **Mine**, built on top of Hermes |
| This guide, its prompts, reference patterns and failure analysis | **This repo makes the layer above yours** |

---

## Security model / limits

This is a personal system I run for myself. It has not been independently audited.

**What it defends against:** an agent that is honest but wrong, acting on a misread instruction, a hallucinated fact, or a prompt injected into content it was asked to summarise. Plus the ordinary operational failures: a credential leaked into a backup, a control relaxed during debugging, a monitor that stopped monitoring.

**The philosophy:** prefer removing a capability over instructing restraint. A job with no send tool cannot send, whatever a prompt talks it into. Where a restriction is only behavioural, this guide says so.

**Where the guarantees stop:**

- **Approval is scoped, not universal.** Hermes prompts on a curated set of dangerous command patterns, and its own documentation is explicit that this is *"a guardrail against an honest-but-wrong agent… not a sandbox against a deliberately adversarial process"* ([Hermes security docs](https://hermes-agent.nousresearch.com/docs/user-guide/security)). Different tools and integrations have different approval semantics. Anything you need held must be held by a control you can name.
- **Behavioural rules are defence in depth, not boundaries.** Instructions in an identity file shape behaviour reliably enough to be worth writing and never reliably enough to be the only thing standing between you and a bad outcome.
- **A compromised host defeats everything above it.** Application-layer controls assume the machine and its credentials are yours. If the box is taken or the account is owned, none of this helps, which is why [disk encryption](docs/01-foundation.md) is treated as a real decision rather than a checkbox.
- **Untrusted content is handled structurally where practical**, with capabilities removed from jobs that read the outside world, and by convention where not. [Document 13](docs/13-untrusted-input.md) says which is which.
- **Per-job tool scoping does not cover every path.** In my own system it governs agent-driven jobs and is simply *not in the path* for browser automation, which runs as direct scripted control of the browser with no toolset gating at all. That is a control asserted at the wrong layer, found by audit rather than by design, and it is written up in [control integrity](docs/17-control-integrity.md).
- **Do not give an agent autonomous authority over anything irreversible.** Custody keys, payments, trading, transfers, deletions that cannot be undone. The failure mode is unbounded and the upside is convenience.

If you find something in here that is wrong or overclaimed, [open an issue](https://github.com/JTGD1/hermes-chief-of-staff/issues).

---

## Cost: $  + Effort to Build

**Time.** A weekend gets you a working agent you can text, with a morning briefing. Another few evenings adds Google, memory and cost controls. The [resilience layer](docs/10-resilience.md) is a further evening and is not optional. Call it two to three weekends to something you would trust unattended, most of it waiting on installs and consent screens rather than typing.

**Hardware.** A dedicated always-on machine. A base-spec Mac mini is more than enough, since the agent is waiting on API calls rather than computing. Second-hand is fine. Add an external drive for [backups](docs/10-resilience.md), and a UPS if you turn on disk encryption.

**Running cost.** Roughly **$50 in a quiet week**, and a few hundred in a week of heavy building. The build is largely done now, so I expect to sit near the lower figure and for it to drift down as prices fall. *(These are the provider's own per-call estimates rather than a reconciled invoice: right order of magnitude, not audited.)*

Three things about that:

- **I guessed low**, by about a factor of three. Read your provider's usage export in week one, not month two.
- **Conversation is the bulk, not the automations.** Interactive use cost roughly twice everything scheduled put together.
- **Two jobs polling too fast were two thirds of all scheduled spend.** A dish reminder on a fifteen-minute poll against something that changes fortnightly; a memo writer on a five-minute poll against something that changes every couple of days. Both worked perfectly the whole time, and nobody audits the schedule of a job that works. For every scheduled job, write down how often the thing it watches *actually* changes and compare. [Cost governance](docs/08-cost.md) is that exercise, and it found more money in an afternoon than model tiering ever did.

**Always-loaded context is the other tax.** Every token in your identity and memory files is re-sent on every call, forever. An audit here found 85% of that file did not need to be there.

Set a **hard spend cap on the API key** before you build anything ([provider setup](docs/02-provider-and-security.md)), lower than you think you need. That converts an unknown into a bounded experiment. Routing frequent mechanical jobs to cheaper models cuts all of this materially, but capability falls off on exactly the multi-step reasoning that makes an agent useful, so put cheap models on fetching and formatting rather than judgement. Read the provider's data-retention terms before pointing a personal agent at one.

---

## GET STARTED: Read in this order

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

**Keep it honest**, the sections most builds skip and shouldn't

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

- [LESSONS.md](LESSONS.md), the operating principles, each with the incident that produced it
- [`prompts/`](prompts/), nine paste-ready prompts attached to the documents that use them
- [`skeletons/`](skeletons/), illustrative code for the resilience layer

---

## How to work through it

**Read the documents in order, 01 to 17.** Each explains a decision, then ends with a **Next** block naming exactly what to run and where to go next.

Start with [01 — Foundation](docs/01-foundation.md). It opens with the conventions the whole guide depends on: the windows you will be typing into, how placeholders work, when to paste and when to type, and the vocabulary. Ten minutes there saves an evening later.

Document 10 is the finish line for the core build. At that point you have something you could reasonably leave running. 11 to 13 are what keep it honest. 14 to 17 are additive, in any order.

All you need beside you is an AI assistant in a chat window. I used Claude, in Cowork; ChatGPT, Cursor or Claude Code do the same job, and it does not have to run commands for you. This took several hundred exchanges with an assistant, translating what the machine said back into plain language, choosing between options it offered, diagnosing errors, and checking whether "done" meant done. [Foundation §1](docs/01-foundation.md#1-what-you-need-beside-you-and-how-to-use-it) has the paste-ready template for when you are stuck. Give it this guide's URL, say which window you are in, and paste the whole error.

---

## On authorship, and on AI

This guide describes a system I run and failures I hit personally. I used AI coding agents heavily to build it, test it, argue with it, and edit this material, including having a second agent review the guide and find real errors in it.

The claims, the judgment and the recommendations are mine, and so are any errors. [Tell me about them](https://github.com/JTGD1/hermes-chief-of-staff/issues).

---

*Pattern guide, offered as-is. No warranty, no support. [MIT licensed](LICENSE). Fork it and make it yours.*
