# Google Workspace — calendar & email

By the end of this document the agent can read your calendar and mail and draft on your behalf, sending only from a dedicated agent identity, with the scopes verified at the provider rather than assumed.

**👤 YOU** for the Cloud Console setup and the browser consent (clicks only you can make) · **🤖 DELEGATE** the scope *verification*.

**Prompt for this document:** [05 — email security](../prompts/05-email-security.md). Read the document first; the [Next](#next) block at the end tells you when to run it.

---

## Part H — Google Workspace (calendar + email)

Connect the agent's Google access via OAuth. **Scope discipline here is critical — and counterintuitive.**

1. **👤** In Google Cloud Console, create a project, enable the APIs you need (Gmail, Calendar, Drive, etc.), and create a **Desktop OAuth client**.
2. **👤** Run the skill's setup; approve the consent in a browser; paste the returned code back.

   **⚠️ Check the publishing status before you move on.** A Cloud Console app left in **Testing** expires its refresh tokens after **seven days**. Everything works all week and then dies quietly the following Monday — an authentication failure that looks exactly like the agent having stopped caring about your mail. Either move the app to **In production** (self-certification is enough for a personal project using your own account), or know that you are re-authenticating weekly forever. This is the single most common way a working Google integration silently stops.
3. **Use a dedicated agent Gmail as the *sending* identity.** The agent sends *from* `agent@…`, never as *you* from your personal address. Give **only the agent account** the `gmail.send` scope.

**⚠️ The scope trap that will bite you — read this twice.** Gmail's `gmail.modify` scope is **send-capable**. "Read + drafts" (`gmail.modify`) is really "read + write + **send**." So *not* granting `gmail.send` does **not** make an account send-safe. There is also **no Gmail scope that allows drafting but not sending** — `gmail.compose` and `gmail.modify` both include send; `gmail.readonly` includes neither. Consequences:

- If you want your **personal** Gmail to be truly send-incapable, scope it **`gmail.readonly` only** (the agent can read/search it but not label, draft, or send). All composing/sending happens through the dedicated agent account.
- **Verify at the provider, not by the label you intended:** check the granted scopes via Google's live tokeninfo endpoint (or the `myaccount.google.com/permissions` page), and confirm an actual send from a "read-only" account is **rejected**. Do not trust that a scope took — prove it.

🤖 **Delegate the verification** — paste to your agent:

```text
Check the granted OAuth scopes for each connected Google account via Google's live
tokeninfo endpoint and show me the exact scopes per account. Confirm my personal
account has readonly only — no modify/compose/send. Then prove send-safety: attempt a
send from the read-only account and show me it is rejected. Report what you actually
observed, not what the config says.
```

**A hard rule worth adopting: the agent never deletes email — ever.** Reading, searching, drafting, labelling for *your* review: fine. Trashing, archiving-away, or "cleaning up" an inbox on the agent's own initiative is not — a single over-eager rule or a misread instruction can bin messages you needed, and "delete" is the one action with no cheap undo. Make it draft-and-surface, never delete. (This is a specific case of "structural controls beat behavioural rules" in [lessons](../LESSONS.md): prefer *not granting* destructive mail capability over *asking it not to use it*.)

**FileVault note:** once the box holds authenticated Google (and browser) sessions, it's holding sensitive data — this is the trigger to turn FileVault ON (see [foundation](01-foundation.md)).

---

## Next
**Run now:** [Prompt 05 — email security](../prompts/05-email-security.md). Run it **after** OAuth works and **before** any automation reads live mail — it is what makes inbound mail untrusted input rather than instructions.

**Go to:** [06 — Memory](06-memory.md) — the knowledge architecture, and retrieval that actually finds things.
