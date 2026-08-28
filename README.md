# Personal AI Chief-of-Staff — a field guide

**An incident-derived field guide to turning [Nous Research's Hermes Agent](https://github.com/NousResearch/hermes-agent) into a persistent, self-hosted personal chief of staff.**

The official quickstart gets an agent running. This covers the harder part: approval boundaries, memory that survives a year, cost control, monitoring that notices its own death, backups that prove themselves, untrusted input, self-modification, and stopping controls from silently drifting into decoration.

It is a **pattern guide and set of worked examples** — not a turnkey installer, not maintained software, not an independently audited security system. The implementation is Hermes-specific. Most of the operating principles are not.

**The setup instructions are the cheap half.** The expensive half — the part that took several outages and a lot of wrong answers to learn — is [LESSONS.md](LESSONS.md). If you read one file, read that one.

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

I did not write Hermes Agent. I have run an agent environment at work for close to a year, stood this personal one up on top of Hermes, broke it in interesting ways, and wrote down what the breaking taught me.

---

## Why bother, when the chat apps are this good?

Fair question, and it got harder to answer through 2026. You can do a great deal from a phone app now. Three things are different here, and only the third is about capability.

**It already knows.** Not "it has a long context window" — it has a memory architecture I designed, holding who my family are, what I decided six months ago and *why*, what I am working on, and the constraints I would otherwise re-explain every single time. The gap between a very capable assistant that starts cold and a mediocre one that already has the context is not close. Most of the value in this repository is in [document 06](docs/06-memory.md) for that reason.

**The store is on hardware I own.** This matters more to me than it might to you, and it needs stating precisely rather than as a slogan. Every call still goes to a model provider — nothing here is local inference, and anyone claiming otherwise about a setup like this is confused or selling something. What is different is *where the accumulated store lives*: the memory, the decision journal, the conversation history, the credentials, the sessions. Those sit on a machine in my flat rather than in a consumer product's account, and I decide deliberately what goes into any given call's context. Financial, medical and family detail is in the store; only what a task actually needs reaches a provider. It also means third-party site access, logins and card details stay under my control rather than being handed to somebody's agent service. It is not flawless — the [security section](#security-model-and-its-limits) says where it stops — but it is deliberate.

**It is on my wrist.** Because it talks over ordinary text messages, it is wherever my phone and watch are. With three young children you frequently have exactly one hand free, and I am at a keyboard far less than I used to be. Most of what I send it is dictated — Apple Watch voice-to-text for short things, [Wispr Flow](https://wisprflow.ai) when I need to say a paragraph. That is not a small convenience. It is the difference between a tool you use when you sit down and a tool you use when you think of something.

### What that adds up to

Over breakfast, my wife and I worked out that it was our seventh wedding anniversary. Neither of us had remembered. Wool, apparently, is the seventh-year gift.

Then I left, on a bike, one hand on the bars. Somewhere on the ride I dictated a single message from my watch: find a stylish cashmere or merino sweater, use what you already know about her taste, in her size, and have a look at the team-colours line from that sports-merchandise brand — she keeps borrowing mine. Check what is genuinely in stock and what it costs. Email me the options.

By the time I sat down at my desk, a ranked shortlist was in my inbox. Real products, live prices, sizes actually available, direct links. Five minutes later a decent surprise was on its way.

Not world-changing. But exactly the kind of small, meaningful thing that quietly stops happening when family life is full — and it only worked because all three things above were true at once. It knew whose taste and whose size, without being told. It had permission to actually go and look, on real sites, with credentials I control. And I could reach it one-handed, from a bike, by talking.

---

## Read what you came for

| If you are… | Start here |
|---|---|
| Curious what a personal AI chief of staff actually does | [What it does](#what-it-does), then [FIELD-NOTES](FIELD-NOTES.md) |
| Ready to build one | [Foundation](docs/01-foundation.md) → [Resilience](docs/09-resilience.md), in order |
| An engineer or security reviewer | [LESSONS](LESSONS.md), [testing](docs/10-testing.md), [untrusted input](docs/12-untrusted-input.md), [control integrity](docs/16-control-integrity.md) |
| Here for the operating principles only | [LESSONS.md](LESSONS.md) — it stands alone |

---

## What it does

Concretely, on a normal morning:

At 07:00 an agent running on a Mac mini in my flat reads my calendar, scans overnight mail for the few things that actually need a decision, pulls the reasoning behind a choice I made four months ago because today's meeting depends on it, and texts me a briefing. Through the day I message it like a person. It drafts, it looks things up, it runs jobs on a schedule, it tells me when something is wrong. Actions with consequences either sit behind an explicit approval or are structurally unavailable to the job that would perform them.

What you end up with, if you build it:

- An agent running 24/7 on a dedicated machine, reachable by text message from anywhere.
- A memory architecture separating identity, working context, and a searchable decision journal — so it knows *why* you chose something six months ago, not just what.
- Scheduled automations: briefings, monitors, digests, inbox triage.
- Approval and capability controls on consequential actions, with the gaps written down.
- A resilience layer: health monitoring, backups verified off-machine, and an external alarm for when the box goes dark.
- A test suite guarding all of it.

[FIELD-NOTES.md](FIELD-NOTES.md) has what is actually live in my own system versus what is only a pattern here, plus write-ups of four real failures and one control working exactly as designed.

---

## Vocabulary

Worth fixing before anything else, because the words get used loosely everywhere else you will read about this:

| | |
|---|---|
| **Model** | The LLM itself. You rent it from a provider (OpenRouter, Anthropic, OpenAI) and it holds no state between calls |
| **Harness** | The program that runs the model in a loop, gives it tools, and remembers things. **Hermes is the harness. It is not the model** |
| **Tool** | A capability the harness exposes to the model — read a file, run a command, send a message |
| **Skill** | A packaged set of instructions and tools for a recurring job |
| **Scheduled job** | "Run this at 07:00 daily." Here it usually means the harness's own scheduler rather than Unix cron |
| **Memory** | Files the harness loads or retrieves so the agent knows things across sessions. Not a model feature — an architecture you design |
| **Approval gate** | A point where the agent must stop and ask you before acting |
| **launchd** | macOS's service manager: starts things at boot, restarts them when they crash. Linux equivalent is systemd |
| **tmux** | Keeps a terminal session alive after you disconnect |
| **mosh** | An SSH replacement that survives network changes and sleep |
| **OAuth scopes** | The permissions a service grants an app. The trap in [05](docs/05-google-workspace.md) is that they are broader than their names suggest |
| **Dead man's switch** | A monitor where *absence* of a signal is the alarm — the only construction that survives the machine going dark |

---

## Architecture

```
                    ┌─────────────────────────────┐
   your phone ──────┤  messaging bridge           │
    (SMS/iMessage)  │  (inbound + outbound)       │
                    └──────────────┬──────────────┘
                                   │
                    ┌──────────────▼──────────────┐
                    │  gateway (always-on daemon) │
                    │  routes by sender → profile │
                    └──────────────┬──────────────┘
                                   │
        ┌──────────────────────────┼──────────────────────────┐
        │                          │                          │
┌───────▼────────┐      ┌──────────▼─────────┐     ┌──────────▼─────────┐
│  interactive   │      │  scheduled jobs    │     │  knowledge layer   │
│  session       │      │  (cron pipelines)  │     │  identity / memory │
│  (terminal)    │      │  scoped toolsets   │     │  vault / skills    │
└────────────────┘      └────────────────────┘     └────────────────────┘
        │                          │                          │
        └──────────────────────────┼──────────────────────────┘
                                   │
                    ┌──────────────▼──────────────┐
                    │  resilience layer           │
                    │  health monitor · backups   │
                    │  external dead-man's-switch │
                    └─────────────────────────────┘
```

**A note on the messaging bridge.** The worked example uses iMessage, which means macOS. The *role* — an inbound/outbound bridge routing messages by sender — generalises, and Signal, Telegram and SMS gateways all fill it. On Android or off a Mac, everything from [interaction conventions](docs/04-interaction.md) onward applies unchanged; only [document 03](docs/03-messaging-and-service.md) needs substituting. Reaction-based approvals need a platform with per-message reactions — most have them, plain SMS does not.

---

## Security model, and its limits

This is a personal system I run for myself. It has not been independently audited, and this section exists so nobody has to guess where the edges are.

**What it is designed against.** An agent that is honest but wrong: acting on a misread instruction, a hallucinated fact, or a prompt injected into content it was asked to summarise. Plus the ordinary operational failures — a leaked credential in a backup, a control quietly relaxed during debugging, a monitor that stopped monitoring.

**The control philosophy, in one line:** prefer removing a capability over instructing restraint. A job that has no send tool cannot send, whatever a prompt talks it into. That is the difference this guide keeps returning to, and where a restriction is only behavioural it is labelled as such.

**Where the guarantees stop:**

- **Approval is scoped, not universal.** Hermes prompts on a curated set of dangerous command patterns, and its own documentation is explicit that this is *"a guardrail against an honest-but-wrong agent… not a sandbox against a deliberately adversarial process"* ([Hermes security docs](https://hermes-agent.nousresearch.com/docs/user-guide/security)). Different tools and integrations have different approval semantics. Anything you need held must be held by a control you can name.
- **Behavioural rules are defence in depth, not boundaries.** Instructions in an identity file shape behaviour reliably enough to be worth writing and never reliably enough to be the only thing standing between you and a bad outcome.
- **A compromised host defeats everything above it.** Application-layer controls assume the machine and its credentials are yours. If the box is taken or the account is owned, none of this helps — which is why [disk encryption](docs/01-foundation.md) is treated as a real decision rather than a checkbox.
- **Untrusted content is handled structurally where practical** — capabilities removed from jobs that read the outside world — and by convention where not. [Document 12](docs/12-untrusted-input.md) says which is which.
- **Per-job tool scoping does not cover every path.** In my own system it governs agent-driven jobs and is simply *not in the path* for browser automation, which runs as direct scripted control of the browser with no toolset gating at all. That is a control asserted at the wrong layer, found by audit rather than by design, and it is written up in [control integrity](docs/16-control-integrity.md) because it is the most instructive mistake in here.
- **Do not give an agent autonomous authority over anything irreversible.** Custody keys, payments, trading, transfers, deletions that cannot be undone. Not because the controls here are weak, but because the failure mode is unbounded and the upside is convenience.

If you find something in here that is wrong or overclaimed, [open an issue](https://github.com/JTGD1/hermes-chief-of-staff/issues) — corrections are the most useful thing anyone can send.

---

## What it costs, and how long it takes

Nobody else states this, and it is the first thing you actually want to know.

**Time.** A weekend gets you a working agent you can text, with a morning briefing. Another few evenings adds Google, memory and cost controls. The [resilience layer](docs/09-resilience.md) is a further evening and is not optional. Call it two to three weekends to a system you would trust unattended — most of it waiting on installs and OAuth consent screens rather than typing.

**Hardware.** A dedicated always-on machine. A base-spec Mac mini is more than enough — the agent is not compute-bound, it is waiting on API calls. Second-hand is fine. Add an external drive for [backups](docs/09-resilience.md), and a UPS if you turn on disk encryption.

**Running cost.** This varies wildly, so understand the drivers rather than trusting a number:

- **Always-loaded context is a per-turn tax.** Every token in your identity and memory files is re-sent on every single call, forever. This is why [memory](docs/06-memory.md) is disciplined about size — it is the difference between a rounding error and a real bill.
- **Scheduled jobs are the floor, and frequency is the whole story.** A daily briefing is ~30 calls a month; a five-minute monitor is ~8,600. Put cheap models on the frequent things and expensive ones on the rare, considered things — that is what [cost governance](docs/07-cost.md) is for.
- **Conversation is the bulk, not the spike.** I assumed the automations dominated. Measured over six weeks, interactive use cost roughly twice everything scheduled put together.

**A real anchor, since everyone asks and nobody publishes one.** These are my own numbers, pulled from seven weeks of provider usage data — one person, dozens of scheduled jobs, daily conversational use:

| | |
|---|---|
| Quiet week, scheduled jobs only | **≈ $57** |
| Heavy build week | **≈ $300–360** |
| Six-week split, scheduled vs interactive | **$419 / $812** |
| Largest single scheduled job, six weeks | **$143** |

*(Caveat, because it matters: these are the provider's own per-call cost estimates, not a reconciled invoice — this account's API returns zero for the actual-cost field, so treat them as the right order of magnitude rather than an audited number.)*

Three things in that table are worth more than the totals.

**I guessed, and I was wrong by 5x.** My honest estimate before pulling the data was "$10 quiet, $100 heavy." Reality was roughly five times that at both ends. If you are budgeting for one of these from intuition, budget higher — and go and read your provider's actual usage export in week one rather than in month six.

**Interactive cost twice as much as every scheduled job combined.** That surprised me and it inverts the usual advice. The automations are the *floor* — the quiet-week number is what they cost on their own — but the conversations are the bulk. A long strategy session costs more than a week of briefings.

**One job cost $143 in six weeks, and it is a dish reminder.** It fires every fifteen minutes. Nothing about the task is expensive; the *frequency* is the entire cost. That single line is the whole argument of [cost governance](docs/07-cost.md) in one number: tier your models by how often a job runs, not by how important it feels, and audit your schedule for jobs running far more often than the world they watch actually changes.

Routing the frequent, mechanical jobs to cheaper open-weight models through an aggregator cuts this materially, and that is a real option rather than a footnote. Two trades come with it. Capability falls off on exactly the multi-step reasoning that makes an agent useful rather than irritating, so put the cheap models on fetching and formatting, not on judgement. And data-retention and training terms vary enormously between providers — **read them before you point a personal agent at one**, because this system will see your calendar, your mail, and everything you have ever told it.

Set a **hard spend cap on the API key** before you build anything (see [provider setup](docs/02-provider-and-security.md)), start it lower than you think you need, and raise it once you have a week of real usage. That converts an unknown into a bounded experiment. Check current model pricing directly with your provider — it changes often enough that any figure in a guide is wrong by the time you read it.

---

## How the build works

Every section is tagged for who does the work:

- **👤 YOU** — clicks, consent screens, passwords, physical access, and every consequential decision.
- **🤖 DELEGATE** — handed to a coding agent as a prompt. The guide supplies the prompt.

You need a terminal-based coding agent to drive this. That is a genuine prerequisite, not a nicety — the method is *you direct, it builds*, and without one you are hand-typing several hundred commands. See [foundation](docs/01-foundation.md).

**Run it one gate at a time.** Have the agent stop and show you before each consequential action. An agent that builds three things and reports success has handed you three unverified claims.

Nothing here is drop-in production code. The skeletons in [`skeletons/`](skeletons/) are illustrative — they carry the non-obvious decisions and deliberately leave load-bearing bodies unimplemented.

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
| [07 — Cost](docs/07-cost.md) | Model tiering, session controls |
| [08 — Automation](docs/08-automation.md) | Six cron pipeline patterns, per-job scoping |
| [09 — Resilience](docs/09-resilience.md) | Health monitor, backup, resource hygiene |

**Keep it honest** — the sections most builds skip, and shouldn't

| | |
|---|---|
| [10 — Testing and verification](docs/10-testing.md) | The regression net, and how to prove a fix actually works |
| [11 — Self-modification](docs/11-self-modification.md) | When the agent edits its own skills and memory |
| [12 — Untrusted input](docs/12-untrusted-input.md) | Prompt injection, structurally rather than by asking nicely |

**Extend it**

| | |
|---|---|
| [13 — Advanced](docs/13-advanced.md) | Real web reading, a persistent browser, offload, second profiles |
| [14 — Upstream drift](docs/14-upstream-drift.md) | Staying current with a fork, without taking a fix that weakens you |
| [15 — Starter pack](docs/15-starter-pack.md) | Sixteen things worth building, and the trap in each |
| [16 — Control integrity](docs/16-control-integrity.md) | Knowing your restrictions are still restrictions |

**Reference**

- [LESSONS.md](LESSONS.md) — the operating principles
- [FIELD-NOTES.md](FIELD-NOTES.md) — what is live, what is pattern, and three real incidents
- [`prompts/`](prompts/) — eight paste-ready prompts
- [`skeletons/`](skeletons/) — illustrative code for the resilience layer

---

## How `docs/` and `prompts/` fit together

**The documents are the spine. You read them in order.** Each explains a decision, then tells you what to hand off. Where a document says **🤖 DELEGATE**, that is the moment you paste its prompt.

**The prompts are attachments, not a separate track.** Nothing in [`prompts/`](prompts/) is meant to be run as its own sequence — each belongs to a document, and run out of order most of them configure something that is not there yet. Their numbering is their own and does **not** line up with the document numbers, so use this table rather than matching digits:

| Read this document | Paste this prompt |
|---|---|
| [01 — Foundation](docs/01-foundation.md) | two short prompts inline in the document |
| [02 — Provider and security](docs/02-provider-and-security.md) | [1 — identity & approval](prompts/01-identity-and-approval.md), then [6 — quality rules](prompts/06-quality-rules.md) |
| [03 — Messaging and always-on](docs/03-messaging-and-service.md) | [4 — daily briefing](prompts/04-daily-briefing.md) |
| [04 — Interaction conventions](docs/04-interaction.md) | inline |
| [05 — Google Workspace](docs/05-google-workspace.md) | [5 — email security](prompts/05-email-security.md) |
| [06 — Memory](docs/06-memory.md) | [2 — memory & decision journal](prompts/02-memory-and-decision-journal.md) |
| [07 — Cost](docs/07-cost.md) | [3 — cost & session controls](prompts/03-cost-and-session-controls.md) |
| [08 — Automation](docs/08-automation.md) | explains the pattern behind prompt 4 — nothing new to paste |
| [09 — Resilience](docs/09-resilience.md) | [7 — health & backup](prompts/07-resilience.md), then [8 — resource hygiene](prompts/08-resource-hygiene.md) |
| [10](docs/10-testing.md) · [12](docs/12-untrusted-input.md) · [14](docs/14-upstream-drift.md) · [16](docs/16-control-integrity.md) | inline — these need their chapter's argument to be safe to run |

So: prompts 1 and 6 go in early, at document 02. Prompt 4 is run at document 03, and document 08 comes back afterwards to explain the pattern it used. Prompts 7 and 8 are last, deliberately — build the resilience layer once the core is stable.

---

## Before you start

**Never paste a secret into a chat with your agent.** It lands in the model context, the provider's logs, and your session history. Type secrets by hand into config and shells. If you slip, rotate.

**Budget for the resilience layer.** It is section 09 because it depends on the rest, not because it is optional. The failure that costs you is always the silent one.

---

## On authorship, and on AI

This guide describes a system I run and failures I hit personally. I used AI coding agents heavily to build it, test it, argue with it, and edit this material — including having a second agent review the guide and find real errors in it, some of which are written up in [FIELD-NOTES](FIELD-NOTES.md).

That is part of the point rather than an asterisk on it. Modern coding agents meaningfully expand what a technically fluent non-engineer can build and operate directly, and this repository is both a useful guide and a worked example of that shift. The claims, the judgment and the recommendations are mine, and so are any errors — [tell me about them](https://github.com/JTGD1/hermes-chief-of-staff/issues).

---

*Pattern guide, offered as-is. No warranty, no support. [MIT licensed](LICENSE) — fork it, argue with it, make it yours.*
