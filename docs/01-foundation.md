# Foundation — machine, remote access, and install

By the end of this document you have a dedicated always-on Mac with a least-privilege agent account, reachable headlessly from your laptop, with the agent software installed and its health check passing.

**👤 YOU** for Parts A and most of B (physical, GUI, and first-boot work) · **🤖 DELEGATE** the shell config and the install itself.

---

## How to use this guide

**What you end up with:** a dedicated always-on machine running an agent you talk to over iMessage — it reads your calendar and mail, drafts replies, sends a morning briefing, runs scheduled automations, remembers your decisions, and stays cost-controlled, behind an approval gate for anything consequential.

**The worked example** uses a **Mac mini + iMessage (via BlueBubbles) + OpenRouter**. The *roles* generalise: a dedicated always-on box, a messaging bridge, a model provider. If your stack differs, keep the roles and swap the implementation.

**You drive, your agent builds.** This is not a type-every-command manual. You are the pilot, your agent does the mechanical work, and you review at each gate.

*The habit that matters most:* **verify, don't assume** — of your agent as much as of the system. When it says "done," make it *show* you ([lessons](../LESSONS.md)). Run the build one gate at a time rather than turning it loose on the whole guide.

---

## Conventions — read these once

These apply to every document. They are here rather than repeated everywhere, and they answer most of the questions a first build actually raises.

### 1. Three windows, and every block says which

The build involves three different places you type things, and almost every confusion in a build like this comes from pasting into the wrong one. Where a block is not explicitly labelled, work it out from these — and if you cannot, that is a bug in the guide worth an issue:

| | Where | What it is |
|---|---|---|
| **(A)** | **Your coding agent** | The terminal-based coding agent you already had *before* Hermes existed. It does the building. Unless a block says otherwise, run it where it can reach the Mac — SSHed in, or installed on the Mac itself under the `agent` account |
| **(B)** | **A terminal on the Mac, as `agent`** | A plain shell. No agent in it, nothing watching. Where every secret goes |
| **(C)** | **Hermes' own session** | The agent you are building, once it exists. All eight files in [`prompts/`](../prompts/) go here, and so do the inline prompts from document 10 onward |

Some steps need **the Mac's admin account** rather than `agent` — anything with `sudo`, anything behind a padlock in System Settings, and the Homebrew install. Those say so in the surrounding text.

**A fourth place exists and the guide is honest that it is awkward: the Mac's screen.** Two chapters need a GUI on a machine you have made headless — granting the messaging bridge its macOS permissions, and setting up an encrypted backup drive. Turn on *System Settings → General → Sharing → **Screen Sharing*** while you still have a monitor attached, and you can reach it later from your laptop's Finder with `vnc://<tailscale-ip>`. Do that now; it is much harder to arrange after you have returned the borrowed screen.

### 2. Anything in brackets is yours to replace

`<angle brackets>` and `[SQUARE BRACKETS]` both mean *substitute your own value, brackets included*. **If you are about to run a command that still contains a `<` or a `[`, you have missed one.** Some of these fail loudly; `git remote add` will accept a placeholder silently and confuse you two commands later.

### 3. Pasting into a terminal is fine. Pasting into a chat is not

This trips people because the guide says both "paste this" and "type it by hand," and the reason is not obvious.

**Pasting into a terminal (B) is always safe** and usually safer than typing, because you cannot fat-finger it. **Pasting a secret into a conversation with a model (A or C) is the thing to never do** — that text goes to the provider, into their logs, and into your session history, and cannot be recalled.

One exception, for a different reason: when copying a **password out of a styled document or web page**, type it instead. Rich text substitutes smart quotes and look-alike characters, and the failure looks like a wrong password rather than a mangled one.

If you do slip and paste a secret into a chat, **rotate the key**. Deleting the message does not unsend it.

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

### 5. Budget for the resilience layer

It is document 09 because it depends on the rest, not because it is optional. The failure that costs you is always the silent one.

---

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

**A note on the messaging bridge.** The worked example uses iMessage, which means macOS. The *role* — an inbound/outbound bridge routing messages by sender — generalises, and Signal, Telegram and SMS gateways all fill it. On Android or off a Mac, everything from [interaction conventions](04-interaction.md) onward applies unchanged; only [document 03](03-messaging-and-service.md) needs substituting. Reaction-based approvals need a platform with per-message reactions — most have them, plain SMS does not.

---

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
| **OAuth scopes** | The permissions a service grants an app. The trap in [05](05-google-workspace.md) is that they are broader than their names suggest |
| **Dead man's switch** | A monitor where *absence* of a signal is the alarm — the only construction that survives the machine going dark |
| **Secret store** | Somewhere credentials live that is not a file in your repo. On macOS the built-in one is the **Keychain**, reachable from a shell with the `security` command |
| **`.env`** | A plain text file of `KEY=value` lines that a program reads at startup. Convenient, and the single most common way a secret reaches a public git host |
| **Deploy key** | An SSH key granting access to *one* repository rather than your whole account. What you use so a machine can push backups without holding your GitHub login |
| **plist** | macOS's config file format, XML. A launchd service is defined by one |
| **File descriptor** | A slot the OS gives a process for each open file, socket or pipe. There is a hard ceiling per process (`ulimit -n`), and hitting it breaks everything at once |
| **CDP** | Chrome DevTools Protocol — how a program drives a real browser that is already running and already logged in |

---

## Prerequisites — gather before you start

- A **dedicated Mac** that can run 24/7 (a Mac mini is ideal; an always-on MacBook works). It will run headless once set up.
- A **spare email** for a **dedicated agent Apple ID** (do NOT use your personal Apple ID for the agent).
- A second spare email for a **dedicated agent Gmail** (the identity the agent sends *from* — see [Google Workspace](05-google-workspace.md)).
- An [**OpenRouter**](https://openrouter.ai) **account**, funded, with a spending-capped API key.
- Your phone, on the same network for setup, and a borrowed screen + keyboard for first boot.
- **A spare phone number** for the agent's Apple ID two-factor — a cheap prepaid SIM or a second number you control. This bites in [document 03](03-messaging-and-service.md) and there is no way around it.
- **A second phone**, borrowed for five minutes, to prove the sender allowlist actually refuses a stranger ([03](03-messaging-and-service.md)).
- **A git host account** for the state backup, and a free **uptime/dead-man's-switch account** such as Healthchecks.io — both needed in [09](09-resilience.md).
- **An external drive** for whole-machine backup, and a **password manager** to hold its encryption password and your recovery key. Also [09](09-resilience.md).
- Optional: an Ethernet cable if the box will live near your router.

Gather these now. Four of the six only announce themselves halfway through, and two of them close a Saturday's work if you do not have them.

---

## Part A — Machine & macOS foundation

**👤 YOU — all hands-on at the machine.** Physical/GUI first-boot work; no agent does this for you. The security model starts here: the agent runs as a **least-privilege user**, not as you.

1. **First boot / macOS setup** on the dedicated Mac (borrowed screen + keyboard).
2. **Create two accounts** — *System Settings → Users & Groups → Add Account…* (click the padlock and authenticate first):
   - An **Administrator** account (you — management, installs, system settings).
   - A **Standard** (non-admin) account for the agent (call it e.g. `agent`). This is the account the agent runs under; a Standard account cannot install system software or change security settings — that's the point. Confirm it lists as "Standard," not "Admin."
3. **Auto-login** the agent account on boot, so the agent process comes back up unattended after a power cut. *System Settings → Users & Groups → Automatically log in as… → pick the agent account.* You will be asked for that account's password. ⚠️ **If the option is greyed out, FileVault is already on** — the two cannot coexist. Read step 5 before going further.
4. **Energy settings:** never sleep, wake after a power cut, and no disk sleep. A chief-of-staff that naps is useless.

   Some of this is in *System Settings → Energy* (Mac mini) or *Battery → Options* (laptop), but the panel differs by model and **"disable hard disk sleep" is not a checkbox on Apple silicon at all** — you will hunt for a control that does not exist. Set all three from a shell instead, as your **admin** account:

   ```bash
   sudo pmset -a sleep 0          # never sleep
   sudo pmset -a disksleep 0      # never spin down / idle the disk
   sudo pmset -a autorestart 1    # come back automatically after a power failure
   pmset -g                       # read it back and confirm
   ```

   `pmset -g` is the verification step, not a formality — `autorestart` is silently unsupported on some models, and you want to know that now rather than after an outage.
5. **Disk encryption (FileVault) — an unavoidable trade-off, and the guide will not pretend otherwise.**

   **macOS disables automatic login when FileVault is on.** That much has always been true and still is. After a power cut the machine boots to the pre-boot unlock screen and stays there until the volume is unlocked - no launchd, no agent, no health monitor.

   **What changed: you may not need to be in the room.** On **Apple silicon running macOS 26 (Tahoe) or later**, with **Remote Login enabled beforehand**, you can SSH to the machine at the pre-boot screen and unlock it with a local account password. macOS briefly drops the connection while it mounts the data volume, then comes back with the system fully up. That materially weakens the old argument for leaving FileVault off. See Apple's `apple_ssh_and_filevault(7)` man page.

   Before relying on it, understand the constraint that actually bites: **the pre-boot environment is not your running macOS.** Your VPN, your mesh network, your login items are all on the volume that is still locked, so none of them are running. If the only way you normally reach the box is an overlay network like Tailscale, that path does **not** exist at the unlock screen. You need a plain network address: the same LAN, a subnet router on a different device, or a port forward you are comfortable exposing. Apple does not document which interfaces come up pre-boot, so **test it once, deliberately** - reboot on purpose and unlock remotely - before you treat it as your recovery plan. An untested recovery path is not a recovery path.

   So choose deliberately:

   | | FileVault ON | FileVault OFF |
   |---|---|---|
   | Data at rest if the machine is stolen | Protected | Readable by anyone with the disk |
   | Auto-login | Unavailable | Available |
   | Recovery after unplanned power loss | **Remote unlock** on Apple silicon + macOS 26 + Remote Login, *if* you can reach it without a VPN. Otherwise in person | Automatic |
   | Planned reboot | `fdesetup authrestart` returns unattended | Automatic |

   **If the machine lives somewhere physically secure and you value uptime above all**, FileVault OFF plus auto-login is still defensible - but be honest about what the disk holds: the conversation store, saved credentials, authenticated sessions, and every record the agent has pulled down. Whoever takes the box gets all of it, plus a working identity that can act as your agent.

   **If it holds anything you would not hand to whoever takes the box**, turn FileVault on. On a supported configuration with remote unlock tested, the cost is now small. On an older machine, or one you can only reach over a VPN, the cost is a genuine outage of indefinite length - pair it with a UPS, which removes most unplanned reboots in the first place.

   **To turn it on:** *System Settings → Privacy & Security → FileVault → Turn On.* You will be offered a choice between **letting your iCloud account unlock the disk** and **a local recovery key**. Treat that as a real decision rather than a dialog to dismiss: iCloud recovery means whoever controls that Apple ID can decrypt this machine; a local key means if you lose the key and the password, the data is gone permanently. For a box holding your correspondence and credentials, most people want the local key, stored in a password manager on a *different* device.

   One more thing worth settling here: **encrypting your backups while the source volume is plaintext protects very little.** If you are buying an encrypted backup drive, make this decision first, or you are locking the copy and leaving the original open.

   This decision recurs in [Google Workspace](05-google-workspace.md) and on the advanced path in [messaging](03-messaging-and-service.md), both of which push toward ON. Make it here, once, knowingly.

---

## Part B — Remote access (so you can run it headless)

**👤 YOU** for the installs and toggles (1–3); **🤖 DELEGATE** the shell config (4–5). You want to reach the box from your laptop without a monitor attached.

1. **👤** Install [**Tailscale**](https://tailscale.com) on both the dedicated Mac and your laptop, signed into the *same* account. This gives the Mac a stable private IP reachable from anywhere, no port-forwarding.

   **Find the Mac's Tailscale IP** — a `100.x.y.z` address you will substitute into commands in three later documents. Either click the Tailscale icon in the Mac's menu bar, or run `tailscale ip -4` in a terminal on it, or read it from the machine list at [login.tailscale.com](https://login.tailscale.com). Write it down.
2. **👤** Enable **Remote Login (SSH)** on the Mac: *System Settings → General → Sharing → Remote Login → on.*

   **Turn on Screen Sharing at the same time** — *same panel → Screen Sharing → on.* Two later chapters need the Mac's GUI (macOS permission grants for the messaging bridge, and setting up an encrypted backup drive) on a machine you are about to make headless. With this on you can reach it from your laptop's Finder via `vnc://<tailscale-ip>`. It is far easier to enable now than after you have given back the borrowed monitor.
3. **👤** From your laptop, confirm you can reach a shell:

   ```bash
   ssh <agent-user>@<tailscale-ip>
   ```

   **Two things happen on a first connection that surprise people.** It prints a host fingerprint and asks whether to continue — you must type the whole word `yes`; a bare `y` is rejected. Then it asks for the agent account's password, and **nothing appears as you type it** — no dots, no asterisks. The keyboard is working; just type it and press Enter.

   ✅ **Done when** your prompt changes to show the Mac's hostname. Type `whoami` and confirm it prints the agent account's name. `exit` returns you to your laptop.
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
3. **Make Homebrew usable by the Standard account.** On Apple silicon it installs to `/opt/homebrew`, readable by everyone — but the agent account's shell will not have it on `PATH`, so the agent will report perfectly reasonable "command not found" errors for things you know are installed.

   The fix is one line in the agent account's shell profile. **Do it while logged in as the agent account**, not by editing another user's home directory as admin — that route leaves a root-owned file in their home and produces a second, more confusing failure:

   ```bash
   # logged in AS THE AGENT ACCOUNT (fast-user-switch, or ssh in)
   echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile
   source ~/.zprofile
   which brew        # must print /opt/homebrew/bin/brew
   ```

   macOS uses zsh by default, so `~/.zprofile` is the right file. If `which brew` prints nothing, the line did not take — check you are in the agent account with `whoami` before doing anything else.

4. Install anything needing admin now: `tmux`, `mosh` if you want it, and your harness's system-level dependencies.

   **You cannot know what those are from this guide** — they are whatever the Hermes install documentation lists for macOS, and they change. Open [the Hermes Agent repository](https://github.com/NousResearch/hermes-agent) and read its install requirements *now*, as admin, rather than discovering them by failing later as the Standard account. That failure is precisely the collision this section exists to prevent, and it is much harder to diagnose than to avoid.

Then switch to the Standard agent account for everything below. The rule of thumb: **admin installs the tools, the Standard account installs and runs the agent.** When something fails with a permissions error during the build, that is the question to ask first — which account is this running as?

---

## What "Hermes" means in this guide

**Hermes here means [Hermes Agent, by Nous Research](https://github.com/NousResearch/hermes-agent).** That is the harness this guide was written against and the one every command in it was run on. It is not a placeholder and not a stand-in — earlier drafts of this guide said it was, which was an unhelpful dodge.

What Hermes gives you: the agent harness itself, the messaging gateway, the skills system, the job scheduler, memory primitives, and a shell/file tool surface. What this guide adds is everything above that line — the operating architecture, the controls, the automations, the monitoring, and the lessons from running it.

**Most of the operating principles generalise; the commands do not.** If you are on a different harness, the [lessons](../LESSONS.md) and the reasoning in each document transfer directly, and `hermes …` invocations will need translating. Before you commit to any harness, check it has this capability set, because everything after this point assumes it:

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

---

## Part D — Open window (C), and write the command down

Everything from the next document onward gets pasted into **Hermes' own interactive session** — window **(C)** in the [conventions](01-foundation.md#conventions-read-these-once). You need to be able to open it before you go on, and it is not `hermes doctor`.

Ask **(A)**, and do this now rather than discovering the gap at the end of the next chapter:

```text
What is the exact command that starts an interactive chat session with Hermes
on this machine? Show me `hermes --help` output, tell me which subcommand it
is, and then run it once so I can see what the prompt looks like. Do not
guess — if it is not obvious from the help text, say so.
```

✅ **Done when** you can open that session from a terminal on the Mac, type a trivial question, and get an answer back. **Write the command on the same page as your Tailscale IP.** It is the one you will type most often for as long as you run this.

If you cannot get an interactive session, stop here. Every prompt in this guide from document 02 onward goes into it, and there is no way around that.

---

## Next
**Run now:** the two prompts above — the SSH/alias config, then the install. Confirm `hermes doctor` output before moving on.

**Go to:** [02 — Provider and security](02-provider-and-security.md) — the model provider, a hard spend cap, the approval gate, and where secrets live.
