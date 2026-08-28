# Personal AI Chief-of-Staff — a field guide

**An incident-derived field guide to turning [Nous Research's Hermes Agent](https://github.com/NousResearch/hermes-agent) into a persistent, self-hosted personal chief of staff.**

The official quickstart gets an agent running. This covers the harder part: approval boundaries, memory that survives a year, cost control, monitoring that notices its own death, backups that prove themselves, untrusted input, self-modification, and stopping controls from silently drifting into decoration.

It is a **pattern guide and set of worked examples** — not a turnkey installer, not maintained software, not an independently audited security system. The implementation is Hermes-specific. Most of the operating principles are not.

**The setup instructions are the cheap half.** The expensive half — the part that took several outages and a lot of wrong answers to learn — is [LESSONS.md](LESSONS.md). If you are here to build one of these, read that one first. If you are here to work out whether any of this is real, keep reading: the next screen is a briefing it sent me this morning.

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

**It already knows.** Not "it has a long context window" — it has a memory architecture I designed, holding who my family are, what we decided weeks ago and I have completely forgotten, what I am working on, and the constraints I would otherwise re-explain every single time. The gap between a very capable assistant that starts cold and a mediocre one that already has the context is not close. Most of the value in this repository is in [document 06](docs/06-memory.md) for that reason.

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
| Curious what one actually does | [What it does](#what-it-does) — a real briefing, then what it cost |
| Ready to build one | [Foundation](docs/01-foundation.md), then follow the **Next** block at the end of each document |
| Sceptical that any of this is real | [FIELD-NOTES](FIELD-NOTES.md) — what is live vs. only a pattern, and four failures with numbers |
| An engineer or security reviewer | [LESSONS](LESSONS.md), [testing](docs/10-testing.md), [untrusted input](docs/12-untrusted-input.md), [control integrity](docs/16-control-integrity.md) |
| Here for the operating principles only | [LESSONS.md](LESSONS.md) — it stands alone |

---

## What it does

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

Three things there weren't asked for, and they are the reason this is worth building rather than buying.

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
| **Secret store** | Somewhere credentials live that is not a file in your repo. On macOS the built-in one is the **Keychain**, reachable from a shell with the `security` command |
| **`.env`** | A plain text file of `KEY=value` lines that a program reads at startup. Convenient, and the single most common way a secret reaches a public git host |
| **Deploy key** | An SSH key granting access to *one* repository rather than your whole account. What you use so a machine can push backups without holding your GitHub login |
| **plist** | macOS's config file format, XML. A launchd service is defined by one |
| **File descriptor** | A slot the OS gives a process for each open file, socket or pipe. There is a hard ceiling per process (`ulimit -n`), and hitting it breaks everything at once |
| **CDP** | Chrome DevTools Protocol — how a program drives a real browser that is already running and already logged in |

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

**Running cost.** Roughly **$50 in a quiet week** and a few hundred in a week of heavy building, on my own setup — one person, dozens of scheduled jobs, daily conversational use. The build is largely done now, so I expect to sit near the lower figure, and for it to drift down as model prices fall and cheaper models start clearing the bar I set for what may see this data.

*(These come from the provider's own per-call estimates rather than a reconciled invoice, so treat them as the right order of magnitude.)*

Three things about that surprised me, and they are more useful than the totals:

- **I guessed low.** My estimate before looking was about a fifth of the real number. Budget higher than feels right, and read your provider's usage export in week one rather than month two.
- **Conversation is the bulk, not the automations.** Interactive use cost roughly twice everything scheduled put together. The scheduled jobs are the floor.
- **Two jobs polling too fast were two thirds of all scheduled spend.** A dish reminder on a fifteen-minute poll, against something that changes about once a fortnight. A memo writer on a five-minute poll, against something that changes every couple of days. Both worked perfectly the whole time — nobody audits the schedule of a job that works. For every scheduled job, write down how often the thing it watches *actually* changes and compare. That is the whole of [cost governance](docs/07-cost.md), and it found more money in an afternoon than model tiering ever did.

**Always-loaded context is the other tax.** Every token in your identity and memory files is re-sent on every call, forever. An audit here found 85% of that file did not need to be there. This is why [memory](docs/06-memory.md) is disciplined about size.

Routing frequent, mechanical jobs to cheaper models cuts all of this materially. Two trades come with it: capability falls off on exactly the multi-step reasoning that makes an agent useful rather than irritating, so put cheap models on fetching and formatting rather than judgement — and data-retention and training terms vary enormously between providers. **Read them before you point a personal agent at one**, because this system will see your calendar, your mail, and everything you have ever told it.

Set a **hard spend cap on the API key** before you build anything (see [provider setup](docs/02-provider-and-security.md)), start it lower than you think you need, and raise it once you have a week of real usage. That converts an unknown into a bounded experiment. Check current model pricing directly with your provider — it changes often enough that any figure in a guide is wrong by the time you read it.

---

## How the build works

Every section is tagged for who does the work:

- **👤 YOU** — clicks, consent screens, physical access, and every consequential decision. Things an agent cannot do, or must never do.
- **🤖 DELEGATE** — handed to a coding agent as a prompt. The guide supplies the prompt.
- **🔍 ASK, THEN TYPE** — the agent finds it, *you* enter it. This is the category most guides miss, and it is where secrets live: your agent can tell you exactly which file, which key name and what format, **without ever seeing the value**. You then type the value yourself, in a shell it is not watching. Where a step is tagged this way, the guide supplies the question to ask.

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

## How to actually work through this

**Read the documents in order, 01 to 16.** Each one explains a decision, then ends with a **Next** block telling you exactly what to run and where to go. Follow that and you cannot get lost — there is no point at which you have to work out for yourself which prompt applies.

**The prompts are attachments, not a separate track.** Nothing in [`prompts/`](prompts/) is meant to be run as its own sequence: each belongs to a document, and run out of order most of them configure something that does not exist yet. Their numbering is their own and does **not** line up with the document numbers, which is why the Next block names the prompt explicitly rather than leaving you to match digits.

| Read this document | Then run |
|---|---|
| [01 — Foundation](docs/01-foundation.md) | two prompts inline in the document |
| [02 — Provider and security](docs/02-provider-and-security.md) | [01 — identity & approval](prompts/01-identity-and-approval.md), then [06 — quality rules](prompts/06-quality-rules.md) |
| [03 — Messaging and always-on](docs/03-messaging-and-service.md) | [04 — daily briefing](prompts/04-daily-briefing.md) |
| [04 — Interaction conventions](docs/04-interaction.md) | nothing new — adds to the identity file |
| [05 — Google Workspace](docs/05-google-workspace.md) | [05 — email security](prompts/05-email-security.md) |
| [06 — Memory](docs/06-memory.md) | [02 — memory & decision journal](prompts/02-memory-and-decision-journal.md) |
| [07 — Cost](docs/07-cost.md) | [03 — cost & session controls](prompts/03-cost-and-session-controls.md) |
| [08 — Automation](docs/08-automation.md) | nothing new — explains the pattern behind prompt 04 |
| [09 — Resilience](docs/09-resilience.md) | [07 — health & backup](prompts/07-resilience.md), then [08 — resource hygiene](prompts/08-resource-hygiene.md) |
| [10](docs/10-testing.md) · [11](docs/11-self-modification.md) · [12](docs/12-untrusted-input.md) · [14](docs/14-upstream-drift.md) · [16](docs/16-control-integrity.md) | prompts inline — they need their chapter's argument to be safe to run |

**Document 09 is the finish line for the core build.** At that point you have something you could reasonably leave running. 10 to 12 are what keep it honest and are the sections most builds skip. 13 to 16 are additive, in any order.

---

## Before you start — six conventions

These apply to every document. They are here rather than repeated everywhere, and they answer most of the questions a first build actually raises.

### 1. Three windows, and every block says which

The build involves three different places you type things. Almost every confusion in a build like this comes from pasting into the wrong one, so each code block and each italic 🤖 question in this guide is labelled:

| | Where | What it is |
|---|---|---|
| **(A)** | **Your coding agent** | The terminal-based coding agent you already had *before* Hermes existed. It does the building. Unless a block says otherwise, run it where it can reach the Mac — SSHed in, or installed on the Mac itself under the `agent` account |
| **(B)** | **A terminal on the Mac, as `agent`** | A plain shell. No agent in it, nothing watching. Where every secret goes |
| **(C)** | **Hermes' own session** | The agent you are building, once it exists. All eight files in [`prompts/`](prompts/) go here, and so do the inline prompts from document 10 onward |

A few blocks are **(B-admin)** — a terminal on the Mac as your *administrator* account, for the handful of things a Standard account cannot do. They say so.

### 2. Anything in brackets is yours to replace

`<angle brackets>` and `[SQUARE BRACKETS]` both mean *substitute your own value, brackets included*. **If you are about to run a command that still contains a `<` or a `[`, you have missed one.** Some of these fail loudly; `git remote add` will accept a placeholder silently and confuse you two commands later.

### 3. Pasting into a terminal is fine. Pasting into a chat is not

This trips people because the guide says both "paste this" and "type it by hand," and the reason is not obvious.

**Pasting into a terminal (B) is always safe** and usually safer than typing, because you cannot fat-finger it. **Pasting a secret into a conversation with a model (A or C) is the thing to never do** — that text goes to the provider, into their logs, and into your session history, and cannot be recalled.

One exception, for a different reason: when copying a **password out of a styled document or web page**, type it instead. Rich text substitutes smart quotes and look-alike characters, and the failure looks like a wrong password rather than a mangled one.

### 4. Using nano, if you have no editor preference

Several steps ask you to edit a file. `nano` is on every Mac and needs no setup:

```
nano <the-file>        open it
                       type your change; arrow keys to move, no mouse
Ctrl+O  then  Enter    write it out (save)
Ctrl+X                 exit
```

Ctrl+C does *not* exit, which is the usual moment of panic.

Separately: **a block beginning `cat > somefile <<'EOF'` must be pasted whole**, including the final `EOF` line. Type it a line at a time and you will get a bare `>` prompt with no explanation.

### 5. Never paste a secret into a chat with your agent

Keys, passwords, tokens. They go into a config file or the Keychain **by hand, in a (B) terminal**. If your agent needs a secret, it reads it at runtime; it never receives the value from you in conversation. If you slip, rotate the key — do not just delete the message.

### 6. Budget for the resilience layer

It is document 09 because it depends on the rest, not because it is optional. The failure that costs you is always the silent one.

---

## On authorship, and on AI

This guide describes a system I run and failures I hit personally. I used AI coding agents heavily to build it, test it, argue with it, and edit this material — including having a second agent review the guide and find real errors in it, some of which are written up in [FIELD-NOTES](FIELD-NOTES.md).

That is part of the point rather than an asterisk on it. Modern coding agents meaningfully expand what a technically fluent non-engineer can build and operate directly, and this repository is both a useful guide and a worked example of that shift. The claims, the judgment and the recommendations are mine, and so are any errors — [tell me about them](https://github.com/JTGD1/hermes-chief-of-staff/issues).

---

*Pattern guide, offered as-is. No warranty, no support. [MIT licensed](LICENSE) — fork it, argue with it, make it yours.*
