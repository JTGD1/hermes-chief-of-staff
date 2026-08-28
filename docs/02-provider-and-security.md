# Model provider & security hardening

By the end of this document the agent talks to a model provider through a spending-capped key, runs behind an approval gate you have personally tested, and has a secrets story that will not blow up the first time you turn on backups.

**👤 YOU own both parts** — the account, the key, the privacy toggles and every secret are yours to handle by hand. **🤖 DELEGATE** only the non-secret config, and verify the gate yourself.

**Prompts for this document:** [01 — identity & approval gate](../prompts/01-identity-and-approval.md) and [06 — standing quality rules](../prompts/06-quality-rules.md). Read the document first; the [Next](#next) block at the end tells you when to run them.

---

## Part D — Model provider (OpenRouter)

**👤 YOU** — account, key, and privacy are all in the provider's web console, and the key goes into config **by hand** (Part E, below). Your agent wires the *non-secret* model settings afterward (🤖). One account and one key give you access to many models — this is what makes the cost-tiering in [cost governance](07-cost.md) possible.

1. **👤** Create the OpenRouter account and **fund it**.
2. **👤** **Create an API key with a monthly spending cap** — the cap goes on the *key*, not the account. Your hard ceiling against a runaway loop.
3. Choose a **default model** (a strong interactive one) and note the cheaper models for routine work ([cost governance](07-cost.md)). Model names version frequently — confirm current identifiers with the provider; don't copy a string from any guide (this one included).
4. **👤** **Privacy settings**, before any sensitive use: turn OFF training/publishing on your data. For sensitive material consider **Zero Data Retention** — but verify first it doesn't break prompt caching or routing (it may route you through different infrastructure).
5. **👤** Put the API key into the agent's config/secret store **by hand** — never paste it into your agent's chat (Part E, below).

🤖 **Delegate the non-secret config** — once the key's in place, paste to your agent:

```text
Configure Hermes' model settings. I've already put the API key into the config by hand —
do NOT ask me for it or read it back. Set the provider to OpenRouter, the default model
to <model-id>, and create the profiles I'll use (everyday / strategy / research) mapped
to the model ids I give you. Then run a one-line test chat and show me which model
answered.
```

**Gotcha to know now:** many providers apply a **rolling weekly/monthly spend cap that's separate from your prepaid balance**. When it hits, every automated job starts failing with a 403 even though the account "has money." Monitor the key/limits endpoint, not just the credit balance. (Put a live token/limit check in the health monitor — see [resilience](09-resilience.md).)

---

## Part E — Security hardening (BEFORE connecting messaging)

**👤 YOU own this part** — it's your security posture and your secrets. Your agent can *apply* the mechanical config (🤖), but you verify the gate yourself and handle every secret by hand. Do this before the agent can talk to the outside world.

1. **Approval mode ON.** Set the agent to require explicit approval for consequential actions (its manual-approval fence). Your agent can apply this — 🤖 *"turn on approval mode so you need my explicit yes before any consequential action, and show me the config"* — but **👤 verify it yourself**: ask it to do something destructive and confirm it's blocked/prompted. Don't take its word that the setting took (see [lessons](../LESSONS.md): verify, don't assert).
2. **Least privilege:** the agent runs as the non-admin user; it cannot escalate. Keep it that way.
3. **Secrets never touch the agent.** API keys, passwords, card numbers go into a secret store or config **by hand, in the shell — never by telling the agent the value.** Anything you paste into a chat with the agent lands in its context, the model provider, and the logs. If a secret is ever exposed that way, rotate it.
4. **Secrets and backup are in direct tension — resolve it *now*, before you build the [resilience layer](09-resilience.md).** The moment you start backing up the agent's state repo, anything secret sitting in a committed `.env` or hardcoded into a config file gets pushed to your backup remote too — this is exactly how a "private" key ends up on a git host, live, and has to be treated as compromised. Two acceptable resolutions:
   - **(Preferred) A real secret store the agent reads at runtime** — a password-manager *service account* scoped to a single dedicated "agent" vault, or the OS keychain. The agent fetches a secret at runtime; the only thing on the box is one bootstrap token, held in the keychain, never in the repo. Blast radius if the box is compromised is exactly that one scoped vault.
   - **(Minimum) `.env`, but enforced** — `chmod 600` it, gitignore it, *and* run a secret-scanner on every backup push that **refuses to push on a hit** (see [resilience](09-resilience.md)). "I'll remember to keep it out of the repo" is not a control; the scanner is. Do not skip this because it feels premature. The backup you add later is what turns a sloppy secret into a public one.

---

## Next
**Run now, in this order:**
1. [Prompt 01 — identity & approval gate](../prompts/01-identity-and-approval.md)
2. [Prompt 06 — standing quality rules](../prompts/06-quality-rules.md)

Both write into the same always-loaded identity file, so run them together and **read the resulting file yourself** before continuing. Everything downstream assumes what these two put there.

**Go to:** [03 — Messaging and always-on](03-messaging-and-service.md) — the messaging bridge, the launchd service, and your first briefing.
