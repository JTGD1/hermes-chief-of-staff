# Foundation — machine, remote access, and install

By the end of this document you have a dedicated always-on Mac with a least-privilege agent account, reachable headlessly from your laptop, with the agent software installed and its health check passing.

**👤 YOU** for Parts A and most of B (physical, GUI, and first-boot work) · **🤖 DELEGATE** the shell config and the install itself.

---

## How to use this guide

**What you end up with:** a dedicated always-on machine running an AI agent you talk to over iMessage, that reads your calendar and email, drafts replies, sends you a morning briefing, runs scheduled automations, remembers your decisions, and stays cost-controlled — all behind a hard approval gate for anything consequential.

**The worked example** uses a **Mac mini + iMessage (via BlueBubbles) + OpenRouter**. The *roles* generalise: a dedicated always-on box, a messaging bridge, and a model provider. If your stack differs, keep the roles and swap the implementation.

**You drive, your agent builds.** This is *not* a type-every-command manual. It is written to be executed **with** an AI agent: you are the pilot, your agent does the mechanical work, and you review at each gate. Directing an agent and checking its work beats hand-typing setup commands.

*Which agent, when:*

- **Before Hermes exists**, use whatever coding agent you already have — this guide calls it **(A)**. A terminal-based one is ideal because it can run commands directly.

  **Decide now where it runs, because it changes what every later prompt does.** Two workable arrangements: install it **on the Mac mini under the `agent` account** and drive it over SSH (simplest — everything it does happens where you want it), or run it **on your laptop** and have it SSH out per command (fine, but you must check each prompt is acting on the right machine). The guide assumes the first. Where a step must happen on the laptop instead, it says so explicitly.
- **Once Hermes is running**, it can help extend and maintain itself (the [prompts](../prompts/README.md), and changes down the line).

*Every step is tagged:*

- **👤 YOU** — physical or GUI steps an agent cannot do for you: first boot, System Settings toggles, browser consent screens, pairing. Menu paths are given, because nobody clicks them for you.
- **🤖 DELEGATE** — mechanical build steps. Paste the section, and the ready-made prompt where one is given, to your agent — then **review before approving anything consequential.**
- **🔍 ASK, THEN TYPE** — the agent finds it, *you* enter it. Everything involving a secret is this. Your agent can tell you the exact file, key name and format **without ever seeing the value**; you type the value yourself in a shell it is not watching. The guide gives you the question to ask.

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

## Next
**Run now:** the two prompts above — the SSH/alias config, then the install. Confirm `hermes doctor` output before moving on.

**Go to:** [02 — Provider and security](02-provider-and-security.md) — the model provider, a hard spend cap, the approval gate, and where secrets live.
