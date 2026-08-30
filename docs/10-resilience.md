# Resilience — monitoring, backup & resource hygiene

By the end of this document silent failures become loud, your agent's accumulated memory exists somewhere other than the box it lives on, and a resource leak gets caught before it takes everything down at once.

**🤖 DELEGATE the builds** - the [reference skeletons](../skeletons/README.md) and the resilience prompts ([7](../prompts/07-resilience.md), [8](../prompts/08-resource-hygiene.md)) do the work. **👤 YOU** first create the two external things they depend on: a dead-man's-switch endpoint (M1, set up below) and the private backup remote (M2, set up below). Hand your agent those URLs as config - but if the heartbeat URL is itself a write-secret, put it in the secret store by hand, not into the chat.

---

## Part M — Resilience

> *Part L is now [LESSONS.md](../LESSONS.md); the lettering jumps K → M.*

### M1 — One health monitor that makes silent failures *loud*

The defining failure of an always-on agent is the **silent** one: an inbound channel that quietly went one-way, a token that expired, a backup that's been failing for a week, a cron that stopped firing. Nothing errors *at you*; it just quietly stops working, and you find out at the worst moment.

Build **one deterministic health monitor** - a script, **no LLM in the health decision** (you don't want a model *narrating* "looks healthy"; you want code comparing a real signal to a threshold). Run it on a schedule and have it report **RED only**:

- **Gateway actually responsive** - a real ping that gets a reply, not just "the process exists" (a hung process is alive and useless).
- **Inbound message round-trip** - the one-way-outage detector from [the messaging bridge](03-messaging-and-service.md). Send yourself a synthetic check and confirm it comes back.
- **Auth tokens valid** - a **live test call** per token (a cheap authenticated request), not "the token file is present." Tokens expire and get revoked; a file existing proves nothing.
- **Backup freshness** - last successful off-machine backup < ~24h ago (M2, below).
- **Disk headroom** and **open-file-descriptor headroom** - both fill silently and then break *everything* at once (see M3, below).

**Three properties make this trustworthy:**

1. **Healthy = silent.** A green digest every hour trains you to ignore it, and the one red line drowns. Send nothing on a healthy run; report only what's wrong.
2. **The dead-man's-switch - the monitor's own silence must be an alarm.** The monitor runs *on the box it's monitoring*, so if the box dies (power, network, kernel panic), the monitor dies with it and you hear *nothing* - the most dangerous outage produces the least noise. Fix: every run, ping an **external uptime service** (a free dead-man's-switch endpoint). If that service stops hearing from you, *it* alerts you. Now the box going dark is the loudest signal you get, not the quietest.
3. **Deliver by a path independent of what you're monitoring.** Don't route the "messaging is down" alert *through* the messaging bridge. Send the digest by a second channel (email is the natural fallback) so a failure in the monitored component can't also swallow its own alert.

**Who watches the watcher:** if you add *auto-healers* (e.g. a watchdog that restarts a hung gateway), monitor that the healers themselves ran recently - a dead auto-healer is another silent failure. And keep **detection separate from recovery**: the monitor's job is to *report* ("X was down, auto-healed at 06:12" vs "X is down, needs you"); healing is a separate mechanism.

#### Setting up the dead-man's switch, once, before you build the monitor

This is a 👤 prerequisite the monitor cannot create for itself, and it takes about five minutes.

A dead-man's switch is **not** an ordinary uptime monitor. An uptime monitor calls your machine and alerts when it cannot reach it - useless here, because a home Mac is not reachable from the internet. A dead-man's switch inverts it: **your machine calls out on a schedule, and the absence of that call is the alarm.** 

[Healthchecks.io](https://healthchecks.io) has a free tier that does exactly this; Cronitor and Better Stack are equivalents. Using Healthchecks as the worked example:

1. Sign up, create a check, and name it something you will recognise at 3am.
2. Set the **period** to how often your monitor runs, and the **grace time** to how long you will tolerate silence before being told. If the monitor runs every 15 minutes, a period of 15 minutes and a grace of 20–30 minutes is sane: long enough to survive one missed run and a slow network, short enough to matter.
3. Set where its alerts go - **and make it an address that is not on the machine being monitored.** Your personal email is right. The agent's own mailbox is not.
4. Copy the **ping URL** it gives you. That URL is a write credential: anyone holding it can silence your alarm. Treat it as a secret and put it in the store, not in the chat ([security hardening](02-provider-and-security.md)).

**Then test it by not doing anything.** Ping the URL once by hand from 🖥️ **MINI-agent**:

```bash
curl -fsS <ping-url>
```

✅ **Done when** the check turns green in the Healthchecks web UI. In the terminal you will see *nothing at all* - `-s` suppresses output and success is silent. An empty response is the pass, not a failure.

Now the real test: leave it alone past the grace window. Then leave it alone past the grace window and confirm you actually get the alert. An untested alarm is an assumption - and this specific one is the single thing standing between "the box died" and "I found out on Thursday."

Reference implementation: [`health_digest.py`](../skeletons/health_digest.py).

### M2 — Back it up, and verify it landed *off the machine*

Your agent's entire value is its accumulated **memory, vault, decision journal, and config** - all irreplaceable, and all sitting on one box that can die, get stolen, or corrupt a disk. Back the state up to a remote (a private git repo works well) on a **daily schedule**. Three non-obvious disciplines:

- **Verify off-machine, not by exit code.** A backup script can exit 0 having pushed *nothing* (auth expired, remote unreachable, a pre-commit hook silently blocked it). "Exit 0" is not "it's safe." Confirm the **remote's head actually matches your local head** - a fresh `ls-remote`, or better, a throwaway clone you diff. Trust the remote, not the script's self-report.
- **Scan for secrets *before* every push, and fail on a hit.** Your backup is the exact mechanism by which a stray key or password in a committed file reaches a git host (see [security hardening](02-provider-and-security.md)). Run a byte-level secret-scan as a pre-push gate that **refuses to push** if it fires. (Byte-level - a display layer can hide the very thing you're scanning for; see [lessons](../LESSONS.md).)
- **Fail safe.** On a scan hit *or* a verification mismatch, **refuse and alert** - never "push anyway," never push a partial. A backup that silently degrades to doing nothing is worse than no backup, because you'll trust it.

Then close the loop: put **backup freshness in the health monitor** (M1), so a backup that's been quietly failing is caught within a day - not discovered the moment you actually need to restore.

#### Setting it up, once, by hand

Everything above assumes a git repository and a working remote. **Neither exists yet** - nothing earlier in this guide created them, and the backup script will not create them for you. Do this as the **agent account**, on the machine.

**1. Ask your agent what belongs in the repo.** You do not want the whole home directory, and you definitely do not want caches or a virtual environment:

```text
List the exact directories and files that hold this agent's durable state -
memory, vault, decision journal, skills, job definitions, config. Separately
list anything in or near them that must NOT be backed up: caches, virtual
environments, logs, and anything holding a credential. Give me both lists as
paths. Do not create or modify anything.
```

**2. Create the repository and the ignore file.**

```bash
cd <the state directory it named>
git init -b main
printf '%s\n' '.env' '*.log' '__pycache__/' '.venv/' > .gitignore   # plus anything from its second list
git add -A && git status --short      # READ THIS - see below before continuing
```

**Reading that output.** Each line is a two-letter status then a path. `A ` means *added* - this file is going into the commit. `??` means *untracked* - it is not. You are scanning the `A ` lines for anything you did not expect: a `.env`, a token file, a database, a virtual environment, a cache directory.

Anything wrong, stop and fix `.gitignore` before continuing - `nano .gitignore`, add the path, save with `Ctrl+O`, `Enter`, `Ctrl+X`, then `git reset` and re-run the `git add -A && git status --short`. Note the earlier `printf … > .gitignore` uses `>`, which **overwrites**; if you are adding to an existing file use `>>` or just edit it.

That `git status` is not a formality - it is the last cheap moment to notice a credential before it becomes a commit.

**3. Set a git identity.** A fresh macOS account has none, so the first *automated* commit fails with an identity error that a scheduled job will simply swallow:

```bash
git config user.name  "agent"
git config user.email "agent@localhost"   # local-only; never published
```

**4. Create the remote - private - and give the machine its own key.** Use a **deploy key**: an SSH key granting access to this one repository, rather than a token that carries your whole account.

```bash
ssh-keygen -t ed25519 -f ~/.ssh/agent_backup -N ""   # -N "" = no passphrase, deliberately
cat ~/.ssh/agent_backup.pub                          # copy this
```

The empty passphrase is the point: **a scheduled job cannot answer a passphrase prompt.** It will hang, or fail in a way that looks like a network error. The key is protected by file permissions and by being useless anywhere except this one repo.

Now, in your git host's web UI: create a **private** repository, open its settings, find **Deploy keys**, add the public key you just copied, and **tick write access** - a read-only deploy key produces a push failure that reads like an auth bug. Confirm the repo shows as private before you continue.

**5. Tell SSH to use that key for that host, then wire up the remote.**

```bash
cat >> ~/.ssh/config <<'EOF'
Host github.com-agentbackup
  HostName github.com
  User git
  IdentityFile ~/.ssh/agent_backup
  IdentitiesOnly yes
EOF
chmod 600 ~/.ssh/config

git remote add origin git@github.com-agentbackup:<your-account>/<your-repo>.git
git commit -m "initial state backup"
git push -u origin main
```

**6. Prove it is non-interactive.** The push above may have used an agent or a cached credential. The scheduled job will have neither, so test the way cron will run it:

```bash
env -i HOME="$HOME" PATH=/usr/bin:/bin:/usr/local/bin git -C <state dir> ls-remote origin
```

If that prints refs without prompting, the schedule will work. If it prompts or hangs, fix it **now** - this exact failure is invisible once it is inside a cron job.

#### The secret scanner that actually blocks a push

The bullet above says "scan for secrets before every push, and fail on a hit." Here is the mechanism.

**Do not write your own patterns as your only layer.** A hand-rolled regex set catches the shapes you thought of, and provider key formats change without telling you. Use a maintained scanner as the gate:

```bash
# 🖥️ MINI-agent, inside the state repo
brew install gitleaks
gitleaks detect --source . --no-banner     # scan what is already committed - run this ONCE, now
```

✅ **Done when** it exits without listing findings (`echo $?` prints `0`). Any output naming a file and a rule is a real hit.

If that finds something already in your history, stop and deal with it before pushing anywhere: the credential must be **rotated**, not just deleted, because a commit that reached any remote must be treated as public.

Then make it block automatically, as a pre-push hook:

```bash
# 🖥️ MINI-agent, in the repository root
cat > .git/hooks/pre-push <<'EOF'
#!/bin/sh
# Scan the COMMITS being pushed, not the index. `gitleaks protect --staged`
# is the pre-COMMIT form: by pre-push time the index matches HEAD, the diff is
# empty, and it exits 0 on a repo full of secrets.
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"   # cron and hooks do not inherit your shell PATH
command -v gitleaks >/dev/null || {
  echo "ALERT: gitleaks not found - refusing to push unscanned." >&2
  exit 1
}
gitleaks detect --source . --no-banner --redact || {
  echo "ALERT: secret-shaped content detected - push REFUSED." >&2
  exit 1
}
EOF
chmod +x .git/hooks/pre-push
```

Two things in there are load-bearing and neither is obvious. **`detect`, not `protect`** - `protect --staged` is the *pre-commit* form and is silently inert at pre-push. And **the explicit `PATH`** - hooks and scheduled jobs do not inherit your interactive shell's environment, so on Apple silicon `gitleaks` is simply not found, and without the `command -v` guard the hook would then exit 0 and wave everything through.

Note that `cat > .git/hooks/pre-push` requires you to be in the **repository root** - the directory containing `.git` - and that the whole block including the closing `EOF` must be pasted at once.

Two things to know. `.git/hooks/` is **not** version-controlled, so this does not travel with a clone and must be recreated if you ever move the repo - worth a line in your own notes.

And **verify the hook actually fires** - with your own provider's key format, not a borrowed one. "Key-shaped" is doing real work: gitleaks matches specific provider prefixes and entropy thresholds, so `MY_KEY=abc123` sails straight through and teaches you the gate works when it does not.

```bash
# 🖥️ MINI-agent, in the repo root. Use a string shaped like YOUR provider's keys -
# same prefix, same length - with the body typed as random characters.
echo 'test = "<a realistic fake key for your own provider>"' > scratch-secret-test.txt
git add scratch-secret-test.txt && git commit -m "hook test"
git push          # this MUST be refused
```

✅ **Done when** the push is rejected and you see your own `ALERT: secret-shaped content detected` line.

**If it pushes anyway**, in likelihood order: gitleaks has no rule for your provider's format (run `gitleaks detect --source . --no-banner` by hand - if that is also clean, the string is the problem, not the hook); the hook is not executable (`ls -l .git/hooks/pre-push` should show an `x`); or you wrote it outside the repository root. Do not move on until you have seen a refusal. An unfired gate is the failure this section exists to prevent.

Then clean up:

```bash
git reset --hard HEAD~1 && rm -f scratch-secret-test.txt
```

⚠️ **If gitleaks has no rule for your provider**, the hook is protecting you against everything except the credential you actually hold. Add a custom rule - `gitleaks` takes a `.gitleaks.toml` with a regex for your prefix - and re-run the test until it refuses.

Reference implementation: [`backup.py`](../skeletons/backup.py).

### M3 — Resource hygiene: a long-running agent will exhaust *something*

A 24/7 process leaks - file descriptors, sockets, memory - and a long-lived interactive session accumulates until it hits an OS limit, at which point *every* operation starts failing at once (the classic symptom: sudden "too many open files" everywhere). Three defences:

- **Raise the OS limits deliberately - and for the interactive session, not just the service.** The default file-descriptor ceiling is low. Raising it for the *background service* is easy to remember and easy to get wrong: a **tmux/terminal interactive session inherits the shell's limit, not the service's**, so it can hit the low ceiling and crash even though the daemon is fine. Raise it in *both* launch paths, and **verify it took inside a fresh interactive session**, not just in the daemon.

  ```bash
  ulimit -n            # what THIS shell has
  ```

  ✅ macOS commonly defaults to **256**, which is far too low for a long-lived agent session - you want something in the low thousands. If it prints 256, the interactive path is unfixed regardless of what the service has.

  For the **launchd service**, the ceiling comes from the plist - `SoftResourceLimits` and `HardResourceLimits`, both with a `NumberOfFiles` key. If your harness generates its plist, the change belongs in the generator, or a "refresh if stale" step will silently strip it. For the **interactive path**, the process must raise its own soft limit at startup. Both, with the exact shapes, are in [`resource_limits.py`](../skeletons/resource_limits.py).

  One ceiling you cannot exceed either way: `sysctl kern.maxfilesperproc` is the system-wide cap on any single process. Read it before choosing a number.

  > ⚠️ **The raise applies at process launch, and nothing outside the process can change it afterwards.** A resource limit is inherited when a process starts. The process can raise its own *soft* limit toward the hard ceiling it was given (that is exactly what Path B below does) — but nothing external can lift that ceiling, and a process that does not raise its own soft limit keeps the one it inherited, for its whole life. So a correct fix, verified in a fresh session, is *completely inert* on the long-running session it was written for — and stays inert until that session is restarted. Verify against a **freshly started process**, then make sure the incumbent actually gets restarted. See [lessons](../LESSONS.md#2-built-live-wired).
  > ⚠️ **Verifying the ceiling needs a self-report, and the self-report needs a lifecycle.** On macOS a process's live `RLIMIT_NOFILE` cannot be read from outside, so the only way to verify the ceiling actually took is to have the process write its own stamp at startup: pid, process start time, and the limit it ended up with. That much is straightforward. The lifecycle around the stamp is where it goes wrong.
  >
  > Mine failed in a way worth copying the fix for. Two separate age thresholds had grown up around the stamp: a cleanup sweep deleting any stamp older than 24 hours, and the reader treating any stamp older than an hour as too stale to trust. Each is defensible alone. Together they meant **long-lived processes, the only ones the control exists for, were exactly the ones that lost verification** - and the file-descriptor watchdog ran for weeks on an assumed ceiling rather than a measured one, reporting healthy the whole time.
  >
  > The fix is to gate on **identity rather than age**. Bind the stamp to `(pid, process start time)` - pids get reused, so a pid alone would let a dead process's stamp look authoritative - and accept it whenever that owner is provably still alive, at any age. Once identity is bound, **age carries no information about correctness**: nothing can change a running process's limit except the process itself, so a stamp from three days ago is as true as one from three minutes ago. Report the age in the digest output as information, and never let it decide the verdict. If liveness cannot be determined, keep the stamp: a stale stamp surfaces as a mismatch someone can catch, and a wrongly deleted one is the bug.
- **A resource watchdog on a short interval.** The daily health digest is too slow to catch a leak that exhausts within a day. Add a lightweight check every few minutes - open-FD count (and memory) vs the ceiling - that **alerts and auto-recycles *before* the wall**, not after.
- **A max-session-age recycle.** Nothing interactive should run for weeks; recycle long-lived sessions on a schedule so leaks can't accumulate. Two guardrails are mandatory: **guarded** (skip the recycle if you're actively attached mid-task - don't kill work in progress) and **verified-after** (a recycle that kills the process and then *fails to restart it* has taken your agent offline - strictly worse than the leak it was preventing; confirm the fresh process is actually up and healthy, and alert loudly if the relaunch failed). A kill-without-confirmed-restart is the one way this "safety" mechanism becomes the outage.

> ⚠️ **The attached-guard trap.** "Skip if attached" is the right instinct and, taken literally, it can mean the recycler never fires once. If you work the way most people do — a persistent session you stay attached to — then *attached* is the steady state, not the exception, and the guard declines on every tick, indefinitely, while looking verified.
>
> Worse, it will look verified. Every observed run shows the guard correctly holding, which is easily recorded as the control working. It is not: **a control whose every observed run has been it declining to act has not been verified.** You have tested the guard.
>
> Two fixes. **Key the trigger on actual resource usage rather than elapsed age** — age is a proxy for accumulation and the proxy breaks under uneven use, where one session leaks in eight hours and another sits clean for a fortnight. And **replace "is a terminal attached" with "has there been real activity in the last few minutes"**, which is the thing you actually care about.
>
> For the usage-triggered path, prefer a handoff to a kill: spawn a replacement, verify it is healthy, notify, and let the human reattach when convenient. But a handoff only completes if someone acts on it — so decide in advance what happens at the higher threshold when the notification is ignored and usage is still climbing. 

Reference implementations: [`resource_limits.py`](../skeletons/resource_limits.py) and [`session_recycler.py`](../skeletons/session_recycler.py).

### M4 — The state backup is not a machine backup

M2 protects the agent's *knowledge* - memory, vault, journal, config - in a remote repository. That is the irreplaceable part, and it is not the whole picture.

**Know what is excluded, and make it an explicit decision.** A default-deny allowlist produces exclusions that nobody decided. The conversation store is the usual one: every raw message ever exchanged, unfiltered, in contrast to memory and vault which pass through curation before anything reaches them. Pushing it wholesale to a code host is a genuinely different risk class, and excluding it is defensible - but *write down that you excluded it and why*, or someone will helpfully "fix" it later by adding it to the allowlist.

Then ask the follow-on question, which is the one that bites: **if that store is excluded from the backup, what covers it?** On a machine with no whole-disk backup configured, the answer is nothing - one disk, one copy, of the complete record of everything you have ever told your agent.

If you built the provenance gate in [self-modification](12-self-modification.md), its pointers resolve *against that store*. Lose it and every provenance claim in memory becomes unverifiable - the audit trail dies with the thing it audits.

**Add the disk layer.** Whole-machine backup to an external drive covers disk failure, corruption and deletion, needs no key-custody design, and captures everything rather than one curated subset.

On macOS the built-in answer is **Time Machine**, and there is one ordering trap that will cost you an afternoon if you get it wrong.

**Encrypt the destination - and decide this before the first backup.** The drive sweeps up your config file, your credentials and your authenticated sessions along with everything else; an unencrypted backup drive turns your backup into your exfiltration path. Encryption is chosen when the disk is **formatted**, and retrofitting it means erasing and starting over. So: plug the drive in, open *Disk Utility*, erase it as **APFS (Encrypted)**, set a strong password and store that password in your password manager - not on this machine. Only then add it in *System Settings → General → Time Machine → Add Backup Disk*.

**Verify it is running, not merely configured** - and do it from a shell, because a headless box has no menu bar to glance at:

```bash
tmutil destinationinfo     # is a destination actually registered?
tmutil latestbackup        # is there a real backup, and when?
```

✅ **Done when** the first prints your drive's name and ID, and the second prints a path ending in a date-stamped folder. Before the first backup completes, `latestbackup` prints `No machine directory found for host` - which reads like a failure and is the correct state for the first hour or so. Re-run it later rather than concluding it is broken.

Run `tmutil latestbackup` again a few days later. **A newer timestamp is the only thing that distinguishes "running on schedule" from "ran once when I set it up."**

**Feed that freshness into the health monitor.** A headless machine posts its "backup drive disconnected" notification to a screen nobody looks at. Have M1 shell out to `tmutil latestbackup`, parse the date, and go RED past a threshold you choose. Without it, a backup that stopped a month ago is invisible right up until you need it.

**Rehearse a restore.** A backup you have never restored from is a hypothesis. A file that was copied is not the same as a file that opens - a live database captured mid-write may be present and unusable. At minimum, run an integrity check against the copy *inside the backup*, not the live original. Test the mechanism, not a proxy for it.

**Off-site is a further layer.** Fire and theft take the machine and the drive sitting next to it together. Deferring that is a legitimate choice; leaving it undecided is not.

---

## Next
**Run now, in this order:**
1. [Prompt 07 — health monitor + backup](../prompts/07-resilience.md)
2. [Prompt 08 — resource hygiene](../prompts/08-resource-hygiene.md)

👤 First create the two external things they depend on: an uptime/dead-man's-switch endpoint and a private backup remote. Hand the agent those as config.

**That completes the core build.** You now have an agent you could reasonably leave running. Everything after this is about keeping it honest.

**Go to:** [11 — Testing and verification](11-testing.md) - the regression net, and how to prove a fix actually works.
