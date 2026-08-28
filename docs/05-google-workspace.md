# Google Workspace — calendar & email

By the end of this document the agent can read your calendar and mail and draft on your behalf, sending only from a dedicated agent identity, with the scopes verified at the provider rather than assumed.

**👤 YOU** for the Cloud Console setup and the browser consent (clicks only you can make) · **🤖 DELEGATE** the scope *verification*.

**Prompt for this document:** [05 — email security](../prompts/05-email-security.md). Read the document first; the [Next](#next) block at the end tells you when to run it.

---

## Part H — Google Workspace (calendar + email)

Connect the agent's Google access via OAuth. **Scope discipline here is critical — and counterintuitive.**

1. **👤 Google Cloud Console — about twenty clicks, and the console gets reorganised, so navigate by function rather than by remembering menu names.** The output you are working toward is a single downloaded JSON file.

   1. Go to [console.cloud.google.com](https://console.cloud.google.com) signed in as **the agent's Google account**, not your personal one. Create a **new project** and name it something you will recognise.
   2. **Enable each API you need, individually.** *APIs & Services → Library*, then search for and enable **Gmail API**, **Google Calendar API**, and **Google Drive API** if you want it. There is no bulk enable; miss one and it fails much later with a permission error that does not name the missing API clearly.
   3. **Configure the consent screen** — the section covering your app's name, support email and audience. Set the user type to **External** (an ordinary Gmail account has no other option), fill the required fields, and **add the agent's own Google address as a test user**. Skipping the test-user step is the most common reason consent fails with an "access blocked" message that says nothing useful.
   4. **Create the credential.** *APIs & Services → Credentials → Create Credentials → OAuth client ID → Application type: **Desktop app***.
   5. **Download the JSON.** This file — usually named `client_secret_….json` — *is* the output of this whole step, and it is a credential.

      It has landed in your **laptop's** Downloads folder, and it needs to be on the **Mac**, under the `agent` account, at a path your harness names. Ask **(A)** where: 🤖 *"Where does this harness expect the Google OAuth client JSON file to live? Give me the exact directory and filename. Do not read the file."*

      Then move it yourself — do not paste its contents into any chat:

      ```bash
      # (B) on your LAPTOP, in a plain terminal
      scp ~/Downloads/client_secret_*.json <agent-user>@<tailscale-ip>:<the path it named>
      ```

      ```bash
      # (B) then on the MAC, as the agent account
      chmod 600 <the path it named>
      ls -l <the path it named>
      ```

      ✅ **Done when** that prints a line starting `-rw-------` and the filename you expect. Delete the copy in your laptop's Downloads folder afterwards.

2. **👤 Authorise it — and read the headless warning first.**

   Run your harness's Google setup command (ask: 🤖 *"What is the exact command to run the Google/Gmail OAuth setup for this harness?"* — do not guess at a skill name). It will print a URL, you approve in a browser, and a code comes back.

   **⚠️ The headless trap.** Your Mac has no screen and you are on it over SSH. A desktop OAuth flow normally opens a browser *on that machine* and catches the redirect on a loopback port there — neither of which works over SSH. Two ways through, in order of preference:

   - **SSH port-forward the loopback callback.** Reconnect with `ssh -L 8080:127.0.0.1:8080 <agent-user>@<tailscale-ip>` (matching whatever port the flow prints), open the URL in your laptop's browser, and the redirect reaches the listener on the Mac through the tunnel. This is the clean answer and it is worth the extra reconnect.
   - **Use the out-of-band flow if your harness offers one** — it prints a code on screen for you to paste back, no listener needed. Ask whether it does before assuming.

   Whichever you use, **approve as the agent's Google account**, and expect an "unverified app" interstitial — click through *Advanced → Go to (your app)*. That warning is expected for a personal project and is not a sign you did something wrong.

   **⚠️ Check the publishing status before you move on.** A Cloud Console app left in **Testing** expires its refresh tokens after **seven days**. Everything works all week and then dies quietly the following Monday — an authentication failure that looks exactly like the agent having stopped caring about your mail. Either move the app to **In production** — *APIs & Services → OAuth consent screen → **Publish app*** → confirm; self-certification is enough for a personal project using your own account — or know that you are re-authenticating weekly forever. This is the single most common way a working Google integration silently stops.
3. **Use a dedicated agent Gmail as the *sending* identity.** The agent sends *from* `agent@…`, never as *you* from your personal address. Give **only the agent account** the `gmail.send` scope.

**⚠️ The scope trap that will bite you — read this twice.** Gmail's `gmail.modify` scope is **send-capable**. "Read + drafts" (`gmail.modify`) is really "read + write + **send**." So *not* granting `gmail.send` does **not** make an account send-safe. There is also **no Gmail scope that allows drafting but not sending** — `gmail.compose` and `gmail.modify` both include send; `gmail.readonly` includes neither. Consequences:

- If you want your **personal** Gmail to be truly send-incapable, scope it **`gmail.readonly` only** (the agent can read/search it but not label, draft, or send). All composing/sending happens through the dedicated agent account.
- **Verify at the provider, not by the label you intended:** check the granted scopes via Google's live tokeninfo endpoint (or the `myaccount.google.com/permissions` page), and confirm an actual send from a "read-only" account is **rejected**. Do not trust that a scope took — prove it.

🤖 **Delegate (C)** — paste to Hermes' own session:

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
