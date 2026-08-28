# Foundation — machine, remote access, and install

By the end of this document you have a dedicated always-on Mac with a least-privilege agent account, reachable headlessly from your laptop, with the agent software installed and its health check passing.

**👤 YOU** for Parts A and most of B (physical, GUI, and first-boot work) · **🤖 DELEGATE** the shell config and the install itself.

---

## How to use this guide

**What you end up with:** a dedicated always-on machine running an agent you talk to over iMessage — it reads your calendar and mail, drafts replies, sends a morning briefing, runs scheduled automations, remembers your decisions, and stays cost-controlled, behind an approval gate for anything consequential.

**The worked example** uses a **Mac mini + iMessage (via BlueBubbles) + OpenRouter**. The *roles* generalise: a dedicated always-on box, a messaging bridge, a model provider. If your stack differs, keep the roles and swap the implementation.

**You drive; an assistant tells you what to type.** This is not a type-every-command manual and it is not an automated installer. You are the pilot. Where the guide gives you a prompt, you paste it into your assistant, read what comes back, and act on it.

*The habit that matters most:* **verify, don't assume** — of the assistant as much as of the machine. When something reports "done," make it *show* you ([lessons](../LESSONS.md)). A capable assistant will occasionally be confidently wrong; most of the gotchas in this guide are how you catch that.

---

## Conventions — read these once

Six things, ten minutes. They apply to every document, and the second one will save you an evening.

### 1. What you need beside you, and how to use it

**An AI assistant, in a chat window.** That is the whole prerequisite. It does not need to be a developer tool and it does not need to run commands on your behalf.

I built this with **Claude** (in Cowork). ChatGPT, Claude Code, Cursor, Copilot Chat — any capable assistant does the same job. If yours *can* execute commands directly, that is faster and this guide says so where it matters. If it cannot, you lose nothing except some typing.

This guide calls that window **💬 ASSISTANT**.

#### When you get stuck, this is what to do

Not a fallback — **this is the method.** Standing this thing up took me several hundred exchanges with an assistant, and only a minority of them were "what do I type." Most were one of these:

- **Translating.** The harness reports something in dense technical language and I have no idea whether it is a problem. Paste it in and ask what it means.
- **Choosing.** It offers three options and I cannot tell which is right for my setup. Ask which one it would pick, *and why*, then decide.
- **Diagnosing.** A command failed and the error names something I have never heard of.
- **Sanity-checking.** It says it is done. Ask what evidence would prove that, then go and look at the evidence.

**Paste this, filled in, whenever you are stuck:**

```text
I am following this guide:
https://github.com/JTGD1/hermes-chief-of-staff

I am at: <document 03, step 5 — registering the webhook>
I am typing in: <a terminal on the Mac mini, as the agent account, over SSH>
I ran: <the exact command>
I got: <paste ALL of the output, including the parts that look irrelevant>
I expected: <what the guide said would happen>

Explain what this means in plain language, tell me the most likely cause,
and give me the exact thing to type next. If you need to see something
else on my machine to be sure, tell me the command to run to get it —
don't guess.
```

Four things make the difference between that working and not:

- **Give it the guide's URL.** It can read the page you are on, which means it can see the step you are describing rather than reconstructing it from your summary.
- **Say which window you are in.** Half of all confusion in this build is a right command in the wrong place, and your assistant cannot see your screen.
- **Paste all the output.** Not the line you think matters — the whole thing. The useful detail is regularly in the part that looks like noise. Screenshots are fine too.
- **Push back when it is confident and wrong.** It will happen. Give it the evidence that contradicts it and ask it to check again. Several of the sharpest findings in this repository came from exactly that exchange, and a few of them corrected *me*.

The one structural limit: **your assistant cannot see your machine unless you show it.** Everything above is a way of showing it.

### 2. Six places you will be typing, and how to tell them apart

This is the single biggest source of wasted hours, and three labels were not enough. On a normal setup you will have a laptop, a second machine that runs the agent, two accounts on that second machine, and an agent session inside one of them. Commands that are correct in one are wrong in another, usually silently.

| | Where | How you get there |
|---|---|---|
| **💬 ASSISTANT** | A chat window with your AI assistant | Any device, any browser |
| **💻 LAPTOP** | A terminal on your own laptop | Terminal.app on the Mac you use daily |
| **🖥️ MINI-agent** | A terminal on the agent machine, as the `agent` account | `ssh <agent-user>@<tailscale-ip>` from 💻 LAPTOP |
| **🔑 MINI-admin** | A terminal on the agent machine, as the **admin** account | `ssh <admin-user>@<tailscale-ip>`, or `sudo` from 🖥️ MINI-agent if that account has it |
| **🖱️ MINI-screen** | The agent machine's actual desktop | Screen Sharing: `vnc://<tailscale-ip>` from Finder, or a monitor plugged in |
| **🤖 HERMES** | Hermes' own interactive session | Started from 🖥️ MINI-agent — see [Part D](#part-d-open-the-hermes-window-and-write-the-command-down) |

**When you are not sure where you are — and you will not be — run this:**

```bash
whoami && hostname
```

Two words tell you both things that matter: which account, which machine. Get in the habit now. Almost every "why did that not work" in this build is answered by those two lines, and a command run in the wrong window frequently *succeeds* — it just does nothing useful, somewhere you were not looking.

**One practical trick worth five minutes.** Give each SSH connection its own colour in Terminal's settings (*Terminal → Settings → Profiles*): laptop one colour, `agent` another, admin a third. You will stop confusing them by sight rather than by discipline, which is the only reliable way.

**A note on 🖱️ MINI-screen.** Two chapters need the agent machine's *graphical* desktop — granting the messaging bridge its macOS permissions, and setting up an encrypted backup drive — on a machine you are about to run headless. Turn Screen Sharing on while a monitor is still attached ([Part B](#part-b-remote-access-so-you-can-run-it-headless)) and you can reach it from your laptop later. It is much harder to arrange afterwards.

---

### 3. Anything in brackets is yours to replace

`<angle brackets>` and `[SQUARE BRACKETS]` both mean *substitute your own value, brackets included*. **If you are about to run a command that still contains a `<` or a `[`, you have missed one.** Some of these fail loudly; `git remote add` will accept a placeholder silently and confuse you two commands later.

### 4. Pasting into a terminal is fine. Pasting into a chat is not

This trips people because the guide says both "paste this" and "type it by hand," and the reason is not obvious.

**Pasting into a terminal is always safe** — 💻 LAPTOP, 🖥️ MINI-agent, 🔑 MINI-admin — and usually safer than typing, because you cannot fat-finger it. **Pasting a secret into a conversation with a model — 💬 ASSISTANT or 🤖 HERMES — is the thing to never do.** That text goes to the provider, into their logs, and into your session history, and cannot be recalled.

One exception, for a different reason: when copying a **password out of a styled document or web page**, type it instead. Rich text substitutes smart quotes and look-alike characters, and the failure looks like a wrong password rather than a mangled one.

If you do slip and paste a secret into a chat, **rotate the key**. Deleting the message does not unsend it.

### 5. Using nano, if you have no editor preference

Several steps ask you to edit a file. `nano` is on every Mac and needs no setup:

```
nano <the-file>        open it
                       type your change; arrow keys to move, no mouse
Ctrl+O  then  Enter    write it out (save)
Ctrl+X                 exit
```

Ctrl+C does *not* exit, which is the usual moment of panic.

Separately: **a block beginning `cat > somefile <<'EOF'` must be pasted whole**, including the final `EOF` line. Type it a line at a time and you will get a bare `>` prompt with no explanation.

### 6. Budget for the resilience layer

It is document 09 because it depends on the rest, not because it is optional. The failure that costs you is always the silent one.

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

## Prerequisites

Split by when you actually need them, because a list that front-loads everything reads as a barrier before it is one. Only the first group blocks you today.

### Before you start

- **A dedicated Mac that can run 24/7.** A Mac mini is ideal; an always-on MacBook works. It will run headless once set up.
- **A screen and keyboard you can plug into it** for first boot and the initial account setup. If your agent machine *is* a laptop, you already have both.
- **One dedicated Google account for the agent.** This single account does two jobs: it is the agent's **Apple ID** (for iMessage) *and* the address it **sends mail from**. There is no reason to create two.

  Make it at [accounts.google.com](https://accounts.google.com/signup) and name it so its purpose is obvious to you later — `yourname.agent@gmail.com` is the convention I use. Set **your own everyday email as its recovery address**, so you are the one who can get back into it. Do not reuse a personal account for this: the whole point is that the agent has an identity of its own, and that anything it sends is visibly from the agent rather than from you.
- **An [OpenRouter](https://openrouter.ai) account**, funded, with a spending-capped key ([document 02](02-provider-and-security.md) covers the cap).
- Your phone, on the same network as the Mac during setup.
- Optional: an Ethernet cable if the box will live near your router.

### Before document 03 (messaging)

- **A phone number for the agent's Apple ID.** Apple wants a trusted number for two-factor, and **your own number is fine** — Apple does not document any restriction on using one number across accounts, and it is what I did. You do not need a second SIM.

  What *does* matter is the setting one screen further on. See the note in [document 03](03-messaging-and-service.md) about which addresses the agent's Messages receives at — get that wrong and your personal texts start arriving on the mini.
- **A second phone**, borrowed for five minutes, so you can prove the sender allowlist actually refuses a stranger. Any phone that is not yours will do.

### Before document 09 (resilience)

Nothing here blocks the build. Get them when you reach that chapter.

- **A GitHub account** (or GitLab, Bitbucket, or any host you prefer) for the off-machine state backup. Free tier is fine; the repository must be **private**. Sign up at [github.com](https://github.com/signup) if you do not have one.
- **A free uptime / dead-man's-switch account** such as [Healthchecks.io](https://healthchecks.io). Strongly recommended rather than required — without it, the machine going dark is the one failure that produces no signal at all.
- **Optional: an external drive** for whole-machine backup, plus a password manager to hold its encryption password. This is the *second* backup layer; the git backup above covers the agent's knowledge, and this covers everything else. Genuinely optional, and [document 09](09-resilience.md) is explicit about what you are choosing not to protect if you skip it.

---

## Part A — Machine & macOS foundation

**👤 YOU — all hands-on at the machine.** Physical/GUI first-boot work; no agent does this for you. The security model starts here: the agent runs as a **least-privilege user**, not as you.

1. **First boot / macOS setup** on the dedicated Mac, with a screen and keyboard attached. (If the machine is a laptop, you already have both.)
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

💬 **ASSISTANT** — paste this. Note that the file it writes, `~/.ssh/config`, is on **💻 LAPTOP**, not on the agent machine — this is the one step in the whole guide that configures your own computer rather than the Mac mini:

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

**You also need 💬 ASSISTANT open** — see [conventions §1](#1-what-you-need-beside-you-and-how-to-use-it). It does not have to execute anything; it mostly answers *what do I type, and where*.

---

## Part C — Install Hermes (as the agent user)

**🤖 DELEGATE — but log in as the agent user first (👤).** The install must run *as* the Standard agent account. Switch to that account (fast-user-switch, or `ssh <agent-user>@<tailscale-ip>`) before you hand this off. Install Hermes under the **Standard agent account**, not admin. Follow the official Hermes install for your platform. After install:

- Run `hermes doctor` — your health check. Green across Python env, config, API connectivity, and tool availability is the goal; note anything flagged.
- **Skip the browser/Playwright engine at first** if you only want messaging + briefings to start — it's an advanced add-on ([advanced add-ons](13-advanced.md)), and a lean agent is cheaper.

**If you run a fork or a customised build, read the drift note in [lessons](../LESSONS.md) before you install** — the version you stand up today starts drifting from upstream immediately, and upstream keeps shipping security and resource fixes you won't automatically get.

💬 **ASSISTANT** — paste this, and run the commands it gives you in 🖥️ **MINI-agent**. The `whoami` guard in the prompt exists because running this in the wrong account is the classic way to install the agent somewhere useless:

```text
Install Hermes on this Mac as the CURRENT user. First confirm with `whoami` that we are
the Standard agent account, NOT admin — stop if we are admin. Then follow the official
macOS installer. After install, run `hermes doctor` and show me the full output,
flagging anything not green. Do NOT enable the browser/Playwright engine. Stop after
doctor and show me the results before continuing.
```

---

## Part D — Open the 🤖 HERMES window, and write the command down

Everything from the next document onward gets pasted into **🤖 HERMES** — Hermes' own interactive session, started from 🖥️ MINI-agent. You need to be able to open it before you go on, and the command is not `hermes doctor`.

Ask 💬 **ASSISTANT**, and do this now rather than discovering the gap at the end of the next chapter:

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
