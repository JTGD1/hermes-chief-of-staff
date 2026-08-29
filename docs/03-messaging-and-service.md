# Messaging bridge & always-on service

By the end of this document you can text the agent from your phone and get a reply, the gateway comes back on its own after a reboot or a crash, and a morning briefing lands on a schedule you set.

**👤 YOU - almost entirely hands-on for Part F** (Apple ID sign-in, GUI permission grants, typing a password by hand) · **🤖 DELEGATE Part G** and review the result.

---

## Part F — iMessage via BlueBubbles

**👤 YOU.** Apple ID sign-in, GUI permission grants, and typing the BlueBubbles password by hand - an agent can't do these, and must never handle the password. This is the fiddliest part; the gotchas below are where people get stuck.

1. **Create the agent's Apple ID** using the dedicated Google account from [the prerequisites](01-foundation.md#prerequisites) - the same `yourname.agent@gmail.com` that will also send its mail. Sign into **Messages** on the Mac with it, **not** your personal Apple ID. That address is how you will text the agent, and it is the one contact you and it share.
2. **Install** [**BlueBubbles**](https://bluebubbles.app) **Server** on the Mac, then grant it two macOS permissions. Neither is optional and neither is granted by the installer:

   - *System Settings → Privacy & Security → **Full Disk Access*** → **+** → select BlueBubbles Server
   - *System Settings → Privacy & Security → **Accessibility*** → **+** → select BlueBubbles Server

   Two things that catch people. **The padlock needs admin credentials**, and you are working as the Standard agent account - you will be prompted for your admin username and password, which is expected. And **Full Disk Access only takes effect after the app is quit and relaunched**: grant it, quit BlueBubbles completely, start it again. Skipping the relaunch produces a server that runs and sees no messages, which looks exactly like a configuration error.

   **Its first-run wizard asks you to set a server password. Set one, write it down** - you will need it in step 4, and it is not recoverable from the UI later without resetting it.
3. **Default path: do not enable the Private API.** Run the bridge on its standard send path and accept the reduced feature set. BlueBubbles exposes extra capability through a "Private API" that works by injecting code into Messages, and enabling it requires turning off two machine-wide macOS protections - see the advanced section below before you even consider it. **Stand the bridge up without it first.** For a text-in / text-out chief-of-staff this is usually enough, and you keep your security posture intact. If send reliability turns out to be genuinely unacceptable for your use after you've tested the round-trip (step 7), that is the point at which you make an informed decision - not before.
4. **Connect Hermes to BlueBubbles** - `hermes gateway setup` → BlueBubbles → server URL + password.

   **The server URL** is the address of BlueBubbles Server *on this same machine*, so it is a loopback address: `http://127.0.0.1:<port>`. BlueBubbles shows you the port it is listening on in its own UI - read it there rather than assuming, because it is configurable and the default has changed between versions. **Use `127.0.0.1`, never `localhost`** (step 5 explains why).

   **The password** is the one you set in the BlueBubbles first-run wizard in step 2. **Type it by hand.** Copying from a styled source - a document, a web page, a rich-text field - can substitute smart quotes or look-alike characters, and the resulting failure looks like a wrong password rather than a mangled one.
5. **THE WEBHOOK GOTCHA - the most common way this stalls.** Inbound messages are *detected* but the round-trip is silent. Two fixes, and you will probably need both.

   **(a) Register the webhook manually.** In BlueBubbles Server, find the webhooks section (under its API / settings area - the exact label moves between versions) and add one. You need the URL the **Hermes gateway** listens on for inbound events, which is a different port from BlueBubbles' own. Ask your agent rather than guessing: 🤖 *"What URL and port does the Hermes gateway listen on for inbound BlueBubbles webhook events? Give me the exact URL I should register, and tell me how you determined it."*

   **(b) Use `127.0.0.1`, not `localhost`.** On modern macOS `localhost` resolves to IPv6 `::1` first. If the gateway is listening on IPv4 only, the connection is silently refused - no error you will see, just nothing arriving. This single character-for-character difference is the fix more often than anything else in this document. **This exact failure can also come back later** if the gateway restarts without re-registering the webhook: inbound goes silently dead while outbound still works, so you *think* it's fine. Put an inbound round-trip check in the health monitor ([resilience](10-resilience.md)) so a one-way outage can't rot for days.
6. **Allowlist your own number** so only you can talk to the agent. This is a **gateway-side** check, not a BlueBubbles setting: the gateway compares the inbound sender against a list you configure and drops anything else.

   Where that list lives is install-specific, so ask: 🤖 *"Where is the gateway's inbound sender allowlist configured - exact file path and exact key name? What format does it expect each entry in: E.164 with a leading +, bare digits, or an Apple ID email? Show me the current contents. Do not change anything yet."*

   Add both your **phone number** and the **Apple ID email** associated with your iMessage account - messages can arrive addressed to either, and an allowlist covering only one produces intermittent silence that is maddening to diagnose. Then test it: text the agent from a second phone and confirm **nothing at all happens** - no reply, no error, no log line suggesting it considered answering.
7. **Test the round-trip:** text the agent Apple ID from your phone; confirm a reply. Set that thread as the agent's "home channel" for briefings.

### Advanced, opt-in only — enabling the Private API by disabling SIP

> ### ⚠️ STOP. Read this before you type anything in Recovery.
>
> Enabling BlueBubbles' Private API on modern macOS requires you to disable **System Integrity Protection (SIP)** *and* **Library Validation**. Understand exactly what that costs:
>
> - **SIP is what stops system files, directories and processes being modified — even by root.** Disable it and root is genuinely root again, the way it was before Apple locked it down.
> - **Library Validation is what stops unsigned third-party code being injected into signed applications.** Disabling it is the whole mechanism the Private API relies on — and it does not distinguish between BlueBubbles' injection and anyone else's.
> - **Both settings are machine-wide. There is no way to scope them to one app.** Every application on that Mac loses the protection, not just the messaging bridge. Anything that gets a foothold on the box — a compromised dependency, a malicious download, an unrelated app — is operating on a machine with its two strongest structural defences turned off.
> - **It persists until you turn it back on** in Recovery. A reboot does not restore it.
> - This is the same box that holds your authenticated Google sessions, your agent's memory, and possibly your financial documents. Weigh it accordingly.
>
> **Do not do this on a machine that is shared, that does other work, or that holds anything you wouldn't hand to whoever compromises it next.** If you proceed, treat the Mac as single-purpose and disposable: FileVault ON, agent stays least-privilege, and **reverse BOTH protections the day you repurpose the box** — re-enable SIP from Recovery with `csrutil enable`, *and* re-enable Library Validation from an admin shell with `sudo defaults delete /Library/Preferences/com.apple.security.libraryvalidation.plist DisableLibraryValidation` (this one needs no Recovery, and re-enabling SIP alone leaves code-injection protection off permanently).

> **Also understand the blast radius honestly:** `csrutil disable` turns off considerably more than the two things named above — kernel-extension restrictions, filesystem protections on system paths, and on Apple Silicon it moves the machine off Apple's supported security posture entirely. This is not a supported configuration, and most people building an agent should never do it.

If you have read the above and accept it, both are required - SIP alone is *not* enough on recent macOS, which is what trips up almost everyone:

- **SIP disabled**, via Recovery:

  ```bash
  csrutil disable
  ```

- **AND Library Validation disabled:**

  ```bash
  sudo defaults write /Library/Preferences/com.apple.security.libraryvalidation.plist DisableLibraryValidation -bool true
  ```

After enabling, tick "Messages Private API," **quit Messages** so BlueBubbles can relaunch it with the injection, and refresh until Private API status reads **Connected: Yes**.

### The Apple ID snags nobody warns you about

The fiddliest part of the whole build, and none of it is documented well.

- **The trusted phone number is fine to share, but the *receiving addresses* are not.** A fresh Apple ID demands a trusted phone number for two-factor, and **your own number works** - Apple publishes no restriction on using one number across accounts, and it is what I did. You do not need a second SIM. The cost is that your phone gets the agent's verification codes, which is mildly annoying and no more.

  **The setting that actually matters is one screen further on.** On the agent machine, in *Messages → Settings → iMessage*, check the list of addresses the agent's account will **receive** at. If your personal phone number is enabled there, messages sent to *you* start arriving on the mini. Turn everything off except the agent's own email address. This is a two-second toggle and a genuinely confusing failure if you miss it.
- **iMessage activation can take hours, and fails silently.** A brand-new Apple ID often sits in "waiting for activation" with no error. It usually resolves by itself; if it does not, signing out of iMessage and back in, or toggling it off and on in *Settings → Messages*, is the standard fix. Do not start debugging the bridge until iMessage is confirmed active on that account.
- **Apple sometimes locks a new Apple ID** created on a fresh machine with no purchase history, especially if you create it and immediately drive it programmatically. If that happens, unlock it through Apple's account recovery on a normal device and let it sit for a day before wiring it up.
- **Do not use your personal Apple ID.** Beyond the obvious, the bridge needs Full Disk Access to the Messages database - which for your own account means every conversation you have ever had.

---

## Part G — Always-on service & the morning briefing

💬 **ASSISTANT** - mechanical config. Paste this first, then the bullets below refine it:

```text
Install the Hermes gateway as a launchd service that starts at login and
restarts automatically if it crashes. Show me the plist BEFORE you load it.

Requirements:
- Lives in ~/Library/LaunchAgents as this (Standard) user - NOT a system-wide
  daemon, and not as admin.
- KeepAlive so a crash is restarted; RunAtLoad so a reboot brings it back.
- stdout and stderr to log files in a path you name, so a silent failure
  leaves evidence.
- Tell me the exact launchctl commands to load it, unload it, and check its
  status, and write them somewhere I will find them again.

Then: load it, kill the process by hand, and show me it came back on its own.
A service that has never been killed has not been shown to restart.
```

Review the result. The briefing job uses the ready-made [briefing prompt](../prompts/04-daily-briefing.md) (it builds the pipeline deterministically and reports BUILT-vs-LIVE honestly). Ask your agent to show you the installed launchd job and confirm the gateway restarts after you kill it once.

1. **Install the gateway as a launchd service** so it auto-starts on login and auto-restarts on crash - this is what makes it survive reboots. Note that launchd restarts a process that *crashes*, but not one that *hangs* - a hung-but-alive gateway needs a separate watchdog ([resilience](10-resilience.md)).
2. **Build a morning briefing** as a scheduled job (cron) that reads your calendar + email and texts you a summary at a fixed time. Run it on a **cheap model** (it's summarisation - see [cost governance](08-cost.md)). Confirm it **actually fires on its own schedule** at least once - a manual test-fire doesn't count (see "BUILT vs LIVE" in [lessons](../LESSONS.md)).
3. **Have your first conversation, in both directions.** This is the moment the thing becomes real, and it is easy to skip past.

   - **By text:** message the agent's number from your phone. You should get a reply. This is the path you will use ninety percent of the time.
   - **In a terminal:** SSH in as the agent user and start an interactive session (your harness will have a command for this - the one you ran `doctor` with). This is where you paste the [prompts](../prompts/README.md), because they are long and multi-paragraph, and where you do configuration work.

   **Where the prompts go:** all eight go into a terminal session, not iMessage - one at a time, reviewing the result before the next. Prompt 01 sets the agent's identity and the approval gate. If you already applied the approval-gate settings in [provider and security](02-provider-and-security.md), prompt 01 will overlap with them: that is intended and harmless. The settings are the enforcement; prompt 01 is the agent understanding *why* the enforcement exists, which is what makes it behave well at the edges the settings do not cover.

4. **Make long interactive sessions survivable:** if you run the agent in a terminal over SSH, wrap it in **tmux** so closing your laptop just *detaches* instead of killing the task. (Alternatively: give long tasks over iMessage - the gateway isn't tied to your laptop at all.) A long-lived tmux session is convenient but it also accumulates resources - see [resource hygiene](10-resilience.md) on recycling it.

---

## Next
**Run now:** [Prompt 04 — daily briefing](../prompts/04-daily-briefing.md), in two passes.

**Build the weather-and-schedule half now.** The pipeline shape, the launchd job and the delivery path are what this document is for, and you can prove all three without any Google access.

**Its calendar and inbox sections will be empty until [document 05](05-google-workspace.md).** That is the correct behaviour, not a failure - OAuth comes two chapters later, and building the pipeline first is deliberate so that you meet the BUILT-vs-LIVE distinction on something cheap. Come back and re-run the prompt after 05 to wire the mail and calendar fetches in.

Do not call it working until it has fired on its own schedule once and you have read what it produced.

**Go to:** [04 — Interaction conventions](04-interaction.md) - a small fixed vocabulary for talking to it, including reactions as a zero-cost approval channel.
