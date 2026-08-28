# Foundation — machine, remote access, and install

By the end of this document you have a dedicated always-on Mac with a least-privilege agent account, reachable headlessly from your laptop, with the agent software installed and its health check passing.

**👤 YOU** for Parts A and most of B (physical, GUI, and first-boot work) · **🤖 DELEGATE** the shell config and the install itself.

---

## How to use this guide

**What you end up with:** a dedicated always-on machine running an AI agent you talk to over iMessage, that reads your calendar and email, drafts replies, sends you a morning briefing, runs scheduled automations, remembers your decisions, and stays cost-controlled — all behind a hard approval gate for anything consequential.

**The worked example** uses a **Mac mini + iMessage (via BlueBubbles) + OpenRouter**. The *roles* generalise: a dedicated always-on box, a messaging bridge, and a model provider. If your stack differs, keep the roles and swap the implementation.

**You drive, your agent builds.** This is *not* a type-every-command manual. It is written to be executed **with** an AI agent: you are the pilot, your agent does the mechanical work, and you review at each gate. Directing an agent and checking its work beats hand-typing setup commands.

*Which agent, when:*

- **Before Hermes exists**, use whatever coding agent you already have — a terminal agent is ideal here because it can run commands on the Mac. That agent runs the build steps with you.
- **Once Hermes is running**, it can help extend and maintain itself (the [prompts](../prompts/README.md), and changes down the line).

*Every step is tagged:*

- **👤 YOU** — physical, GUI, or security steps an agent cannot (or must never) do for you: first boot, System Settings toggles, Recovery-mode commands, QR/pairing, browser OAuth consent, and anything touching a secret. These are spelled out in detail, because nobody does them for you.
- **🤖 DELEGATE** — mechanical build steps. Paste the section — and the ready-made prompt where one is given — to your agent, let it work, and **review before you approve anything consequential.** The later documents are all 🤖; the [prompts](../prompts/README.md) are your paste-ready set for the "brain."

*The habit that matters most:* **verify, don't assume** — of your agent as much as of the system. When it says "done," make it *show* you the confirmation (see [lessons](../LESSONS.md)). A capable agent will occasionally do the wrong thing confidently; the gotchas in this guide are how you catch it. And run the build one gate at a time — have your agent stop and show you before each consequential action, rather than turning it loose on the whole guide.

**⚠️ Never paste a secret into your agent's chat** — API keys, passwords, tokens. Those go into a store or config *by hand* (see [security hardening](02-provider-and-security.md)). If your agent needs a secret, it fetches it at runtime; it never receives the value from you in conversation.

---

## Prerequisites — gather before you start

- A **dedicated Mac** that can run 24/7 (a Mac mini is ideal; an always-on MacBook works). It will run headless once set up.
- A **spare email** for a **dedicated agent Apple ID** (do NOT use your personal Apple ID for the agent).
- A second spare email for a **dedicated agent Gmail** (the identity the agent sends *from* — see [Google Workspace](05-google-workspace.md)).
- An [**OpenRouter**](https://openrouter.ai) **account**, funded, with a spending-capped API key.
- Your phone, on the same network for setup, and a borrowed screen + keyboard for first boot.
- Optional: an Ethernet cable if the box will live near your router.

---

## Part A — Machine & macOS foundation

**👤 YOU — all hands-on at the machine.** Physical/GUI first-boot work; no agent does this for you. The security model starts here: the agent runs as a **least-privilege user**, not as you.

1. **First boot / macOS setup** on the dedicated Mac (borrowed screen + keyboard).
2. **Create two accounts** — *System Settings → Users & Groups → Add Account…* (click the padlock and authenticate first):
   - An **Administrator** account (you — management, installs, system settings).
   - A **Standard** (non-admin) account for the agent (call it e.g. `agent`). This is the account the agent runs under; a Standard account cannot install system software or change security settings — that's the point. Confirm it lists as "Standard," not "Admin."
3. **Auto-login** the agent account on boot, so the agent process comes back up unattended after a power cut. ⚠️ **This conflicts with FileVault — read step 5 before setting it.**
4. **Energy settings:** never sleep, restart automatically after a power failure, and (on Apple Silicon) disable "hard disk sleep." A chief-of-staff that naps is useless.
5. **Disk encryption (FileVault) — an unavoidable trade-off, and the guide will not pretend otherwise.**

   **macOS disables automatic login when FileVault is on.** The two cannot coexist. After a power cut the machine sits at the pre-boot unlock screen: no SSH, no launchd, no agent, no health monitor — until somebody physically types the password. On a headless box in a cupboard, that is an outage of indefinite length, and the monitoring that would tell you is behind the same locked screen.

   So choose deliberately:

   | | FileVault ON | FileVault OFF |
   |---|---|---|
   | Data at rest if the machine is stolen | Protected | Readable by anyone with the disk |
   | Recovery after unplanned power loss | **Manual, in person** | Automatic |
   | Auto-login | Unavailable | Available |

   **If the machine lives somewhere physically secure and you value uptime**, FileVault OFF plus auto-login is a defensible choice — but it means the disk is readable by anyone who takes it, including the conversation store, credentials and any records you have pulled down.

   **If it holds anything you would not hand to whoever takes the box** — medical records, financial documents, authenticated sessions — FileVault ON, and accept that a power cut needs you in the room. Mitigate what you can: a UPS removes most unplanned reboots, and `fdesetup authrestart` lets a *planned* reboot come back unattended. Neither helps with a genuine power failure.

   This decision recurs in [Google Workspace](05-google-workspace.md) and on the advanced path in [messaging](03-messaging-and-service.md), both of which push toward ON. Make it here, once, knowingly.

---

## Part B — Remote access (so you can run it headless)

**👤 YOU** for the installs and toggles (1–3); **🤖 DELEGATE** the shell config (4–5). You want to reach the box from your laptop without a monitor attached.

1. **👤** Install [**Tailscale**](https://tailscale.com) on both the dedicated Mac and your laptop, signed into the *same* account. This gives the Mac a stable private IP reachable from anywhere, no port-forwarding. Note the Mac's Tailscale IP (the `100.x.y.z` address).
2. **👤** Enable **Remote Login (SSH)** on the Mac: *System Settings → General → Sharing → Remote Login → on.*
3. **👤** From your laptop, confirm `ssh <agent-user>@<tailscale-ip>` reaches a shell.
4. Set up **shell aliases** so you're not typing the IP each time — one to reach the agent, one for a plain shell, one for admin.
5. **Keep-alive:** SSH keepalive settings so long sessions don't drop; a plain SSH session dies if your laptop sleeps (see the tmux note in [always-on service](03-messaging-and-service.md)). For roaming/flaky connections, **mosh** survives network changes and sleep far better — worth installing if you connect from a laptop that moves.

🤖 **Delegate 4–5** — paste to your agent *on your laptop*:

```text
Set up my SSH config for a remote Mac at <tailscale-ip>. In ~/.ssh/config add host
aliases: one for the agent user, one for the admin user, with ServerAliveInterval and
ServerAliveCountMax keepalive so long sessions don't drop. Check whether mosh is
installed and install it via brew if not (I connect from a laptop that moves). Show me
the config before writing it, then test that each alias connects.
```

**Recovery tip (you will need this):** if an interactive agent session inside tmux ever wedges — a stuck process eating input, a resource-exhausted TUI — don't fight the frozen window. Open a *fresh, independent* SSH session to the box: it's a new process with its own resources, gives you a clean shell, and from there you can restart the service or kill the stuck session. Also worth knowing: your **messaging bridge does not depend on this remote-access path** — the agent can keep answering texts even when you can't SSH in, and vice-versa. Diagnose them separately.

---

## Before Part C: the admin/Standard collision

There is a trap here that the `whoami` guard in the next section will walk you straight into.

A fresh Mac has no developer tools. Installing them — Xcode command-line tools, Homebrew, a Python toolchain — **requires admin**. But the agent must be installed and must run as the **Standard** account, and the prompt below correctly refuses to proceed if it finds itself running as admin. Those two facts collide, and the failure looks like the guide being wrong.

👤 **Do this first, logged in as your admin account:**

1. Install the Xcode command-line tools (`xcode-select --install`).
2. Install Homebrew, following the prompts — including the line it prints at the end about adding itself to your shell profile.
3. **Make Homebrew usable by the Standard account.** On Apple Silicon it installs to `/opt/homebrew`, which is readable by all users, but the agent account's shell will not have it on PATH. Add it to the agent's profile, or the agent will report perfectly reasonable "command not found" errors for things you know are installed.
4. Install anything needing admin now: `mosh` if you want it, `tmux`, and any system-level dependency your harness lists.

Then switch to the Standard agent account for everything below. The rule of thumb: **admin installs the tools, the Standard account installs and runs the agent.** When something fails with a permissions error during the build, that is the question to ask first — which account is this running as?

---

## What "Hermes" means in this guide

**Hermes is a placeholder, not a product endorsement.** It stands for *an agent harness of this class* — the worked example this guide was written against. Commands like `hermes doctor` are illustrative; yours will be spelled differently.

What matters is the **capability set**, because everything after this point assumes it. Before you commit to a harness, check it has:

- **An always-loaded identity file** the agent reads every turn and cannot rewrite — this is where the approval gate and your standing rules live. Without it, [self-modification](11-self-modification.md) has nowhere safe to put a constraint.
- **A scheduler** that runs jobs on a cron-like schedule, with per-job configuration.
- **Per-job tool scoping** — the ability to say *this job gets these tools and no others*. If a harness only has one global toolset, most of [untrusted input](12-untrusted-input.md) and [control integrity](16-control-integrity.md) is unavailable to you.
- **A messaging gateway** that routes inbound messages from a bridge to the agent, ideally multiplexed so you can add a [second profile](13-advanced.md) later.
- **Persistent memory and a searchable session history**, separable — see [memory](06-memory.md).
- **Shell and file tools**, since the agent does the building.

If your candidate lacks per-job tool scoping or an immutable identity file, the security half of this guide degrades from structural controls to polite requests. That is the question to ask first.

**You will also need a coding agent to drive the build** — a terminal-based one you can point at this machine. The 🤖 DELEGATE prompts throughout assume you have one and can run it. If you do not, that is step zero, and it is a genuine prerequisite rather than a nicety: the method here is *you direct, the agent builds*, and without one you are hand-typing several hundred commands.

---

## Part C — Install Hermes (as the agent user)

**🤖 DELEGATE — but log in as the agent user first (👤).** The install must run *as* the Standard agent account. Switch to that account (fast-user-switch, or `ssh <agent-user>@<tailscale-ip>`) before you hand this off. Install Hermes under the **Standard agent account**, not admin. Follow the official Hermes install for your platform. After install:

- Run `hermes doctor` — your health check. Green across Python env, config, API connectivity, and tool availability is the goal; note anything flagged.
- **Skip the browser/Playwright engine at first** if you only want messaging + briefings to start — it's an advanced add-on ([advanced add-ons](13-advanced.md)), and a lean agent is cheaper.

**If you run a fork or a customised build, read the drift note in [lessons](../LESSONS.md) before you install** — the version you stand up today starts drifting from upstream immediately, and upstream keeps shipping security and resource fixes you won't automatically get.

🤖 **Delegate the install** — logged in as the agent user, paste to your agent:

```text
Install Hermes on this Mac as the CURRENT user. First confirm with `whoami` that we are
the Standard agent account, NOT admin — stop if we are admin. Then follow the official
macOS installer. After install, run `hermes doctor` and show me the full output,
flagging anything not green. Do NOT enable the browser/Playwright engine. Stop after
doctor and show me the results before continuing.
```
