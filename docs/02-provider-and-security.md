# Model provider & security hardening

By the end of this document the agent talks to a model provider through a spending-capped key, runs behind an approval gate you have personally tested, and has a secrets story that will not blow up the first time you turn on backups.

**👤 YOU own both parts** - the account, the key, the privacy toggles and every secret are yours to handle by hand. **🤖 DELEGATE** only the non-secret config, and verify the gate yourself.

**Prompts for this document:** [01 — identity & approval gate](../prompts/01-identity-and-approval.md) and [06 — standing quality rules](../prompts/06-quality-rules.md). Read the document first; the [Next](#next) block at the end tells you when to run them.

---

## Part D — Model provider (OpenRouter)

**👤 YOU** - account, key, and privacy are all in the provider's web console, and the key goes into config **by hand** (Part E, below). Your agent wires the *non-secret* model settings afterward (🤖). One account and one key give you access to many models - this is what makes the cost-tiering in [cost governance](08-cost.md) possible.

1. **👤** Create the OpenRouter account and **fund it**.
2. **👤** **Create an API key with a monthly spending cap** - the cap goes on the *key*, not the account. Your hard ceiling against a runaway loop.

   **The key value is shown once, at creation.** Copy it now and park it somewhere safe for the next five minutes - a password manager, not a text file, and not a chat window. If you dismiss that dialog without copying, you cannot retrieve it; you delete the key and make another.
3. Choose a **default model** (a strong interactive one) and note the cheaper models for routine work ([cost governance](08-cost.md)). Model names version frequently - confirm current identifiers with the provider; don't copy a string from any guide (this one included).
4. **👤** **Privacy settings, before any sensitive use.** In the OpenRouter web console these live under *Settings → Privacy*. Two things to turn **off**: permission to train on your prompts, and prompt logging/publishing. The exact toggle labels move between releases, so go by what they do rather than by name - if a switch would let anyone but you see your prompts, it should be off.

   For genuinely sensitive material there is also **Zero Data Retention**, which restricts routing to providers that do not store requests at all. It is a real control and it has real costs: fewer models available, and it can disable prompt caching, which makes everything more expensive. Turn it on, send one test message, and check both that your default model still answers and what it cost - before you rely on it.
5. **🔍 ASK, THEN TYPE - put the API key in by hand.** Three windows are involved and which one you are in matters (see [conventions](01-foundation.md#conventions-read-these-once)).

   💬 **ASSISTANT - ask for the shape, not the secret.** It knows where its own config lives; you do not, and it varies by install. Paste this into your assistant:

   ```text
   Do NOT ask me for my API key and do NOT read any file containing one.
   Tell me only: the exact path of the config file where the model provider's
   API key belongs, the exact key or field name, and the exact format of the
   line - show me a sample line with a fake value. If the key is instead
   expected in an environment variable or a secret store, tell me which, and
   the exact name. Then stop.
   ```

   You should get back something like *"`~/.hermes/config.toml`, under `[providers.openrouter]`, as `api_key = "sk-or-..."`"*. Write the path down.

   🖥️ **MINI-agent - open a plain terminal on the agent machine.** Not the window your assistant is working in. If you are already SSHed in, open a second connection:

   ```bash
   # 💻 LAPTOP → opens a 🖥️ MINI-agent shell
   ssh <agent-user>@<tailscale-ip>
   whoami                          # confirm you are the agent account, not admin
   nano <the config path it gave you>
   ```

   Inside nano: move to the right line with the arrow keys, and set the value. If the file already has a placeholder line, replace the placeholder - do not add a second one. So a file that looked like this:

   ```toml
   [providers.openrouter]
   api_key = ""
   ```

   ends up like this, with your real key pasted between the quotes:

   ```toml
   [providers.openrouter]
   api_key = "sk-or-v1-abc123...your actual key..."
   ```

   Keep whatever quoting and spacing the file already uses - that is why you asked for a sample line. Then **`Ctrl+O`, `Enter`, `Ctrl+X`** to save and exit.

   Pasting the key here is fine and safer than typing it. This is a terminal, not a conversation with a model.

   **Then lock the file down.** A config holding a live credential should not be readable by other accounts on the machine:

   ```bash
   # 🖥️ MINI-agent, same terminal
   chmod 600 <the config path>
   ls -l <the config path>
   ```

   ✅ **Done when** that last command prints a line starting `-rw-------`. Read it as: one `rw` for you, then **six dashes**. If you see any letters in those six positions - `-rw-r--r--`, for instance - the `chmod` did not take, and you should check you typed the same path both times.

   **Finally, prove it works without ever seeing the key again.** Back in 💬 **ASSISTANT**: 🤖 *"Make one cheap test call to the provider and tell me which model answered. Do not print the key, any part of it, or the file containing it."*

   ✅ **Done when** it reports a model name and a successful reply. If it reports a 401, the key is wrong or mistyped; if a 403, see the spend-cap gotcha below.

💬 **ASSISTANT** - once the key is in place, paste this:

```text
Configure Hermes' model settings. I've already put the API key into the config by hand -
do NOT ask me for it or read it back. Set the provider to OpenRouter, the default model
to <model-id>, and create the profiles I'll use (everyday / strategy / research) mapped
to the model ids I give you. Then run a one-line test chat and show me which model
answered.
```

**Gotcha to know now:** many providers apply a **rolling weekly/monthly spend cap that is separate from your prepaid balance**. When it hits, every automated job starts failing with a 403 even though the account "has money." The credit balance will look fine, which is what makes it confusing.

The key's own limits are a different endpoint from the balance, and it is the one to watch:

```bash
# 🖥️ MINI-agent. Read the key from a prompt rather than typing it into the
# command line - an argument would land in your shell history, which is the same
# reason the keychain command below reads from a prompt too.
read -rs KEY && curl -s https://openrouter.ai/api/v1/key -H "Authorization: Bearer $KEY"; unset KEY
```

✅ **Done when** you get a JSON object describing the key - its usage, and any limit set on it. If you get `{"error":...}` with a 401, the header is wrong or you left the placeholder in. That returns the key's usage and any rate/spend limit applied to it. Put this check - a real call, not a stored number - into the health monitor in [resilience](10-resilience.md), so a cap you forgot about surfaces as an alert rather than as a morning with no briefing.

---

## Part E — Security hardening (BEFORE connecting messaging)

**👤 YOU own this part** - it's your security posture and your secrets. Your agent can *apply* the mechanical config (🤖), but you verify the gate yourself and handle every secret by hand. Do this before the agent can talk to the outside world.

1. **Approval mode ON.** Set the agent to require explicit approval for consequential actions. Your agent can apply this - 🤖 *"Turn on approval mode so you need my explicit yes before any consequential action. Then tell me the exact config file path and the exact setting name you changed, and show me the current value."*

   Two verifications, and do both. **Read it yourself:** open the file it named and confirm the value with your own eyes - `cat` it if nothing else. **Then test it behaviourally:** ask the agent to delete a scratch file you do not care about, and confirm it stops and asks rather than doing it. A setting that reads correctly and does not fire is the failure to catch here (see [lessons](../LESSONS.md): verify the mechanism, not a proxy).
2. **Least privilege:** the agent runs as the non-admin user; it cannot escalate. Keep it that way. A useful heuristic once it is running: **an agent asking you for a permission grant usually means the task belongs on a different account**, rather than that the permission should be granted. Mine once stopped and asked before a `sudo` install; granting it would have given the agent account write access to binaries the admin account also executes, which is a clean path from the agent to you.
3. **Secrets never touch the agent.** API keys, passwords, card numbers go into a secret store or config **by hand, in the shell - never by telling the agent the value.** Anything you paste into a chat with the agent lands in its context, the model provider, and the logs. If a secret is ever exposed that way, rotate it.
4. **Secrets and backup are in direct tension - resolve it *now*, before you build the [resilience layer](10-resilience.md).** The moment you start backing up the agent's state repo, anything secret sitting in a committed `.env` or hardcoded into a config file gets pushed to your backup remote too - this is exactly how a "private" key ends up on a git host, live, and has to be treated as compromised. Two acceptable resolutions:
   **(Preferred) A real secret store the agent reads at runtime.** On macOS you already have one and it needs nothing installed: the **Keychain**, reachable from any shell with the `security` command. Store the key once, by hand:

   ```bash
   # 🖥️ MINI-agent - THE ACCOUNT MATTERS HERE. The Keychain is per-machine
   # AND per-account.
   # Run this on your laptop, or on the Mac as admin, and it will report success
   # while the agent can never read it - and every symptom afterwards looks like
   # a provider auth error.
   whoami          # confirm before continuing
   security add-generic-password -a "$USER" -s "openrouter-api-key" -w
   ```

   It prompts for the value, then prompts again to confirm it, and echoes neither. That is deliberate - passing a secret as a command-line argument would put it in your shell history.

   ✅ **Done when** it returns to the prompt with no output. Silence is success here.

   To confirm it stored, ask the Keychain whether the item exists - this deliberately does **not** print the value:

   ```bash
   # 🖥️ MINI-agent, same terminal
   security find-generic-password -a "$USER" -s "openrouter-api-key" >/dev/null && echo "stored OK"
   ```

   ⚠️ Adding `-w` to that command prints your key in cleartext to the screen, into terminal scrollback - and into the model's context if you happen to be in a window your agent is driving. There is no reason to ever need it.

   **Then go back and blank the config line you filled in during Part D step 5**, or you have the key in two places and only one of them is protected - `nano` the file, clear the value between the quotes, save. Only once that line is empty is it true that nothing on disk holds the secret. What goes in the config is a *reference*, and how your harness expresses that is the one thing you need to ask about - 🤖 *"Does this harness support resolving a config value from the macOS keychain or from a shell command at startup? If yes, show me the exact config syntax. If no, tell me plainly and show me how it expects an environment variable instead."* If the answer is no, the launch wrapper reads the keychain and exports the variable, and the secret still never touches a file.

   A password-manager service account (1Password, Bitwarden Secrets Manager) is the same pattern with better auditing and a paid tier. Worth it if you will have many secrets; the keychain is enough to start.

   **(Minimum) `.env`, but enforced.** `chmod 600` it, add it to `.gitignore`, *and* run a secret scanner as a pre-push gate that **refuses the push on a hit**. The full setup is in [resilience](10-resilience.md#the-secret-scanner-that-actually-blocks-a-push) - go and read it before you write your first secret to a file, not after. "I'll remember to keep it out of the repo" is not a control; the scanner is. The backup you add later is what turns a sloppy secret into a public one.

---

## Next
**Run now, in this order:**
1. [Prompt 01 — identity & approval gate](../prompts/01-identity-and-approval.md)
2. [Prompt 06 — standing quality rules](../prompts/06-quality-rules.md)

Both write into the same always-loaded identity file, so run them together and **read the resulting file yourself** before continuing. Everything downstream assumes what these two put there.

**Go to:** [03 — Messaging and always-on](03-messaging-and-service.md) - the messaging bridge, the launchd service, and your first briefing.
