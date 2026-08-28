# Resilience — monitoring, backup & resource hygiene

By the end of this document silent failures become loud, your agent's accumulated memory exists somewhere other than the box it lives on, and a resource leak gets caught before it takes everything down at once.

**🤖 DELEGATE the builds** — the [reference skeletons](../skeletons/README.md) and the resilience prompts ([7](../prompts/07-resilience.md), [8](../prompts/08-resource-hygiene.md)) do the work. **👤 YOU** first create the two external things they depend on: a dead-man's-switch / uptime endpoint (M1) and the private backup remote (M2). Hand your agent those URLs as config — but if the heartbeat URL is itself a write-secret, put it in the secret store by hand, not into the chat.

---

## Part M — Resilience

*This is the layer that separates a demo from something you can actually depend on. Every item here is a failure mode that stays invisible until it causes real damage. Build it early — retrofitting it after a bad outage is the hard way to learn it.*

> *Part L in the original numbering is now [LESSONS.md](../LESSONS.md) — the operating principles were pulled out of the sequence because they apply throughout rather than at one step. That is why the lettering jumps from K to M.*

### M1 — One health monitor that makes silent failures *loud*

The defining failure of an always-on agent is the **silent** one: an inbound channel that quietly went one-way, a token that expired, a backup that's been failing for a week, a cron that stopped firing. Nothing errors *at you*; it just quietly stops working, and you find out at the worst moment.

Build **one deterministic health monitor** — a script, **no LLM in the health decision** (you don't want a model *narrating* "looks healthy"; you want code comparing a real signal to a threshold). Run it on a schedule and have it report **RED only**:

- **Gateway actually responsive** — a real ping that gets a reply, not just "the process exists" (a hung process is alive and useless).
- **Inbound message round-trip** — the one-way-outage detector from [the messaging bridge](03-messaging-and-service.md). Send yourself a synthetic check and confirm it comes back.
- **Auth tokens valid** — a **live test call** per token (a cheap authenticated request), not "the token file is present." Tokens expire and get revoked; a file existing proves nothing.
- **Backup freshness** — last successful off-machine backup < ~24h ago (M2, below).
- **Disk headroom** and **open-file-descriptor headroom** — both fill silently and then break *everything* at once (see M3, below).

**Three properties make this trustworthy, and each one is a lesson:**

1. **Healthy = silent.** A green digest every hour trains you to ignore it, and the one red line drowns. Send nothing on a healthy run; report only what's wrong.
2. **The dead-man's-switch — the monitor's own silence must be an alarm.** The monitor runs *on the box it's monitoring*, so if the box dies (power, network, kernel panic), the monitor dies with it and you hear *nothing* — the most dangerous outage produces the least noise. Fix: every run, ping an **external uptime service** (a free dead-man's-switch endpoint). If that service stops hearing from you, *it* alerts you. Now the box going dark is the loudest signal you get, not the quietest.
3. **Deliver by a path independent of what you're monitoring.** Don't route the "messaging is down" alert *through* the messaging bridge. Send the digest by a second channel (email is the natural fallback) so a failure in the monitored component can't also swallow its own alert.

**Who watches the watcher:** if you add *auto-healers* (e.g. a watchdog that restarts a hung gateway), monitor that the healers themselves ran recently — a dead auto-healer is another silent failure. And keep **detection separate from recovery**: the monitor's job is to *report* ("X was down, auto-healed at 06:12" vs "X is down, needs you"); healing is a separate mechanism.

Reference implementation: [`health_digest.py`](../skeletons/health_digest.py).

### M2 — Back it up, and verify it landed *off the machine*

Your agent's entire value is its accumulated **memory, vault, decision journal, and config** — all irreplaceable, and all sitting on one box that can die, get stolen, or corrupt a disk. Back the state up to a remote (a private git repo works well) on a **daily schedule**. Three non-obvious disciplines, each learned the hard way:

- **Verify off-machine, not by exit code.** A backup script can exit 0 having pushed *nothing* (auth expired, remote unreachable, a pre-commit hook silently blocked it). "Exit 0" is not "it's safe." Confirm the **remote's head actually matches your local head** — a fresh `ls-remote`, or better, a throwaway clone you diff. Trust the remote, not the script's self-report.
- **Scan for secrets *before* every push, and fail on a hit.** Your backup is the exact mechanism by which a stray key or password in a committed file reaches a git host (see [security hardening](02-provider-and-security.md)). Run a byte-level secret-scan as a pre-push gate that **refuses to push** if it fires. (Byte-level — a display layer can hide the very thing you're scanning for; see [lessons](../LESSONS.md).)
- **Fail safe.** On a scan hit *or* a verification mismatch, **refuse and alert** — never "push anyway," never push a partial. A backup that silently degrades to doing nothing is worse than no backup, because you'll trust it.

Then close the loop: put **backup freshness in the health monitor** (M1), so a backup that's been quietly failing is caught within a day — not discovered the moment you actually need to restore.

**Two prerequisites the script assumes and does not create.** Both bite on first run, both look like bugs:

- **A git identity on the machine.** A fresh macOS account has no `user.name` or `user.email` configured, so the first automated commit fails with a message about identity that a cron job will simply swallow. Set them for the agent account before you schedule anything.
- **A provisioned private remote with working non-interactive auth.** Create the repository — **private**, and confirm it is private — then set up a deploy key or token that works without a password prompt. A cron job cannot answer a passphrase prompt; it will hang or fail silently depending on your setup. Test the push by hand, as the agent user, before the schedule exists.

Reference implementation: [`backup.py`](../skeletons/backup.py).

### M3 — Resource hygiene: a long-running agent will exhaust *something*

A 24/7 process leaks — file descriptors, sockets, memory — and a long-lived interactive session accumulates until it hits an OS limit, at which point *every* operation starts failing at once (the classic symptom: sudden "too many open files" everywhere). Three defences:

- **Raise the OS limits deliberately — and for the interactive session, not just the service.** The default file-descriptor ceiling is low. Raising it for the *background service* is easy to remember and easy to get wrong: a **tmux/terminal interactive session inherits the shell's limit, not the service's**, so it can hit the low ceiling and crash even though the daemon is fine. Raise it in *both* launch paths, and **verify it took inside a fresh interactive session** (`ulimit -n`), not just in the daemon.

  > ⚠️ **The raise applies at process launch, and nothing outside the process can change it afterwards.** A resource limit is inherited when a process starts. The process can raise its own *soft* limit toward the hard ceiling it was given (that is exactly what Path B below does) — but nothing external can lift that ceiling, and a process that does not raise its own soft limit keeps the one it inherited, for its whole life. So a correct fix, verified in a fresh session, is *completely inert* on the long-running session it was written for — and stays inert until that session is restarted. Verify against a **freshly started process**, then make sure the incumbent actually gets restarted. See [lessons](../LESSONS.md#2-built-live-wired).
- **A resource watchdog on a short interval.** The daily health digest is too slow to catch a leak that exhausts within a day. Add a lightweight check every few minutes — open-FD count (and memory) vs the ceiling — that **alerts and auto-recycles *before* the wall**, not after.
- **A max-session-age recycle.** Nothing interactive should run for weeks; recycle long-lived sessions on a schedule so leaks can't accumulate. Two guardrails are mandatory: **guarded** (skip the recycle if you're actively attached mid-task — don't kill work in progress) and **verified-after** (a recycle that kills the process and then *fails to restart it* has taken your agent offline — strictly worse than the leak it was preventing; confirm the fresh process is actually up and healthy, and alert loudly if the relaunch failed). A kill-without-confirmed-restart is the one way this "safety" mechanism becomes the outage.

> ⚠️ **The attached-guard trap — read this before you ship the recycler.** "Skip if attached" is the right instinct and, taken literally, it can mean the recycler never fires once. If you work the way most people do — a persistent session you stay attached to — then *attached* is the steady state, not the exception, and the guard declines on every single tick. Forever.
>
> Worse, it will look verified. Every observed run shows the guard correctly holding, which is easily recorded as the control working. It is not: **a control whose every observed run has been it declining to act has not been verified.** You have tested the guard.
>
> Two fixes. **Key the trigger on actual resource usage rather than elapsed age** — age is a proxy for accumulation and the proxy breaks under uneven use, where one session leaks in eight hours and another sits clean for a fortnight. And **replace "is a terminal attached" with "has there been real activity in the last few minutes"**, which is the thing you actually care about.
>
> For the usage-triggered path, prefer a handoff to a kill: spawn a replacement, verify it is healthy, notify, and let the human reattach when convenient. But a handoff only completes if someone acts on it — so decide in advance what happens at the higher threshold when the notification is ignored and usage is still climbing. A control that cannot complete its action without you is the same failure in a nicer costume.

Reference implementations: [`resource_limits.py`](../skeletons/resource_limits.py) and [`session_recycler.py`](../skeletons/session_recycler.py).

### M4 — The state backup is not a machine backup

M2 protects the agent's *knowledge* — memory, vault, journal, config — in a remote repository. That is the irreplaceable part, and it is not the whole picture.

**Know what is excluded, and make it an explicit decision.** A default-deny allowlist produces exclusions that nobody decided. The conversation store is the usual one: every raw message ever exchanged, unfiltered, in contrast to memory and vault which pass through curation before anything reaches them. Pushing it wholesale to a code host is a genuinely different risk class, and excluding it is defensible — but *write down that you excluded it and why*, or someone will helpfully "fix" it later by adding it to the allowlist.

Then ask the follow-on question, which is the one that bites: **if that store is excluded from the backup, what covers it?** On a machine with no whole-disk backup configured, the answer is nothing — one disk, one copy, of the complete record of everything you have ever told your agent.

That has a second-order consequence worth spelling out. If you built the provenance gate in [self-modification](11-self-modification.md), its pointers resolve *against that store*. Lose it and every provenance claim in memory becomes unverifiable — the audit trail dies with the thing it audits.

**Add the disk layer.** Whole-machine backup to an external drive covers disk failure, corruption and deletion, needs no key-custody design, and captures everything rather than one curated subset. Three requirements:

- **Encrypt the destination.** It will sweep up your config file, your credentials and your authenticated sessions along with everything else. An unencrypted backup drive turns your backup into your exfiltration path.
- **Verify it is running, not merely configured.** Check the destination is registered *and* that a real backup exists with a timestamp. Then check again days later and confirm the timestamp has **moved**. A newer timestamp is the only thing that distinguishes "running on schedule" from "ran once when I set it up."
- **Feed its freshness into the health monitor.** A headless machine posts its "backup drive disconnected" notification to a screen nobody looks at. Without a check in M1, a backup that stopped a month ago is invisible right up until you need it.

**Rehearse a restore.** A backup you have never restored from is a hypothesis. A file that was copied is not the same as a file that opens — a live database captured mid-write may be present and unusable. At minimum, run an integrity check against the copy *inside the backup*, not the live original. That is [testing](10-testing.md)'s rule applied to your last line of defence: test the mechanism, not a proxy for it.

**Off-site is a further layer.** Fire and theft take the machine and the drive sitting next to it together. Deferring that is a legitimate choice; leaving it undecided is not.

---

## Next
**Run now, in this order:**
1. [Prompt 07 — health monitor + backup](../prompts/07-resilience.md)
2. [Prompt 08 — resource hygiene](../prompts/08-resource-hygiene.md)

👤 First create the two external things they depend on: an uptime/dead-man's-switch endpoint and a private backup remote. Hand the agent those as config.

**That completes the core build.** You now have an agent you could reasonably leave running. Everything after this is about keeping it honest.

**Go to:** [10 — Testing and verification](10-testing.md) — the regression net, and how to prove a fix actually works.
