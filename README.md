# Personal AI Chief-of-Staff — a build guide

A soup-to-nuts guide to standing up a persistent, always-on AI agent on a machine you own: one that reads your mail, runs your automations, remembers what you decided and why, and messages you when something needs you.

It is written for a competent generalist, not a systems engineer. You drive; your agent does the building. Most sections are a short brief for you and a prompt you hand to the agent.

**The setup instructions are the cheap half.** The expensive half — the part that took months and several outages to learn — is [LESSONS.md](LESSONS.md). If you read one file, read that one.

---

## What you end up with

- An agent running 24/7 on a dedicated machine, reachable by text message from anywhere.
- A memory architecture that separates identity, working context, and a searchable decision journal — so it knows *why* you chose something six months ago.
- Scheduled automations: morning briefings, monitors, digests, inbox triage.
- An approval gate that holds. Nothing consequential happens without you.
- A resilience layer: health monitoring, backups that verify themselves off-machine, and an external alarm for when the box goes dark.
- A test suite that guards all of it.

## What this is not

Not a product, not maintained software, not a turnkey install. It is a **pattern guide**: the shape of the thing, the decisions that matter, and the failure modes that are invisible until they aren't. The worked example uses a specific stack; keep the roles and swap the implementation.

Nothing here is drop-in production code. The skeletons in [`skeletons/`](skeletons/) are illustrative — they carry the non-obvious bits and deliberately leave load-bearing bodies unimplemented.

---

## What it costs, and how long it takes

Nobody else states this, and it is the first thing you actually want to know.

**Time.** A weekend gets you a working agent you can text, with a morning briefing. Another few evenings adds Google, memory and cost controls. The [resilience layer](docs/09-resilience.md) is a further evening and is not optional. Call it two to three weekends to a system you would trust unattended — most of it waiting on installs and OAuth consent screens rather than typing.

**Hardware.** A dedicated always-on machine. A base-spec Mac mini is more than enough — the agent is not compute-bound, it is waiting on API calls. Second-hand is fine. Add an external drive for [backups](docs/09-resilience.md).

**Running cost.** This is the one that varies wildly, so understand the drivers rather than trusting a number:

- **Always-loaded context is a per-turn tax.** Every token in your identity and memory files is re-sent on every single call, forever. This is why [memory](docs/06-memory.md) is disciplined about size — it is the difference between a rounding error and a real bill.
- **Scheduled jobs are the steady state.** A daily briefing is ~30 calls a month; a five-minute monitor is ~8,600. Put cheap models on the frequent things and expensive ones on the rare, considered things — that is what [cost governance](docs/07-cost.md) is for.
- **Conversation is spiky.** A long strategy session costs more than a week of automations.

Set a **hard spend cap on the API key** before you build anything (see [provider setup](docs/02-provider-and-security.md)), start it lower than you think you need, and raise it once you have a week of real usage. That converts an unknown into a bounded experiment. Check current model pricing directly with your provider — it changes often enough that any figure in a guide is wrong by the time you read it.

---

## How the build works

Every section is tagged for who does the work:

- **👤 YOU** — clicks, consent screens, passwords, physical access, and every consequential decision.
- **🤖 DELEGATE** — handed to a coding agent as a prompt. The guide supplies the prompt.

You need a terminal-based coding agent to drive this. That is a genuine prerequisite, not a nicety — the method is *you direct, it builds*, and without one you are hand-typing several hundred commands. See [foundation](docs/01-foundation.md).

**Run it one gate at a time.** Have the agent stop and show you before each consequential action. An agent that builds three things and reports success has handed you three unverified claims.

### How `docs/` and `prompts/` fit together

**The documents are the spine. You read them in order.** Each one explains a decision, then tells you what to hand off. Where a document says **🤖 DELEGATE**, that is the moment you paste its prompt.

**The prompts are attachments, not a separate track.** Nothing in [`prompts/`](prompts/) is meant to be run as its own sequence — each belongs to a document, and run out of order most of them configure something that isn't there yet. Their numbering is their own; it does not line up with the document numbers, so use this table rather than matching digits:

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

If you would rather see the prompts as a set, [`prompts/README.md`](prompts/README.md) lists all eight with what each configures.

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

**A note on the messaging bridge.** The worked example uses iMessage, which means macOS. The *role* — an inbound/outbound bridge that routes messages by sender — is the part that generalises, and Signal, Telegram and SMS gateways all fill it. If you are on Android or not on a Mac, everything from [interaction conventions](docs/04-interaction.md) onward applies unchanged; only [document 03](docs/03-messaging-and-service.md) needs substituting. Reaction-based approvals need a platform that supports per-message reactions — most do, plain SMS does not.

**Vocabulary**, if any of this is unfamiliar:

| | |
|---|---|
| **launchd** | macOS's service manager. It starts things at boot and restarts them when they crash. The Linux equivalent is systemd |
| **cron** | Scheduled jobs — "run this at 07:00 daily." Here it usually means your harness's own scheduler rather than Unix cron |
| **tmux** | Keeps a terminal session alive after you disconnect, so closing your laptop detaches rather than kills |
| **mosh** | An SSH replacement that survives network changes and sleep. Useful from a laptop that moves |
| **OAuth scopes** | The specific permissions a service grants an app. The trap in [05](docs/05-google-workspace.md) is that they are broader than their names suggest |
| **Dead man's switch** | A monitor where *absence* of a signal is the alarm — the only construction that survives the machine going dark |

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

- [`prompts/`](prompts/) — eight paste-ready prompts, in build order
- [`skeletons/`](skeletons/) — illustrative code for the resilience layer
- [LESSONS.md](LESSONS.md) — the operating principles

---

## Before you start

**Never paste a secret into a chat with your agent.** It lands in the model context, the provider's logs, and your session history. Type secrets by hand into config and shells. If you slip, rotate.

**Budget for the resilience layer.** It is section 09 because it depends on the rest, not because it is optional. The failure that costs you is always the silent one.

---

*Pattern guide, offered as-is. No warranty, no support. [MIT licensed](LICENSE) — fork it, argue with it, make it yours.*
