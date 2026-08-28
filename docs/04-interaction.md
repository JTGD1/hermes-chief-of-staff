# 04 — Interaction conventions

By the end of this you will have a small, fixed vocabulary for talking to your agent by message — including a zero-cost status channel that uses message reactions instead of words.

👤 **YOU** decide the conventions. 🤖 **DELEGATE** writing them into the agent's identity file, where the learning loop cannot erode them.

---

## Why bother

Most of your interaction happens on a phone, one-handed, while doing something else. Two problems follow.

**You cannot tell whether it heard you.** You send a request, nothing happens for ninety seconds, and you do not know whether it is working, stuck, or never received the message. So you send "?" and now you have two threads of work.

**Approval becomes ambiguous.** The [approval gate](../LESSONS.md#3-controls-and-gates) is the most important control you have, and it degrades badly over text. "Sure", "go ahead", "yeah do that" — sent quickly, referring to which of the two things it asked about?

Both are solved by the same thing, and it costs no tokens and no round trips.

---

## Reactions as a status protocol

Most messaging platforms support reacting to a **specific message**. That specificity is the whole point: a reaction is bound to the thing it refers to in a way a reply never is.

### Agent → you: acknowledgement and outcome

The agent reacts to *your request message* as it moves through it.

| Reaction | Meaning |
|---|---|
| ‼️ | Received. Working on it now. |
| 👍 | Done. |
| 👎 | Attempted, could not complete — a message follows explaining why. |

Three properties make this worth the setup:

- **It costs nothing.** No tokens, no message, no notification noise.
- **It is out of band.** Status does not clutter the thread you will scroll back through later.
- **It is bound to the request.** Fire off four things while walking and you can see at a glance which two are done, which is running, and which failed — without reading a word.

A 👎 is always followed by prose. A silent failure is the thing this entire guide exists to prevent, and a thumbs-down with no explanation is exactly that in miniature.

### You → agent: approval

The agent reacts to its own question; you react to it to answer.

| Reaction | Meaning |
|---|---|
| 👍 | Approved. Proceed. |
| 👎 | Rejected. Do not. |

This is a better approval channel than a typed reply, and not only for convenience. **The reaction is attached to a specific message**, which removes the ambiguity that makes approval-by-text unsafe: it is impossible to approve "the other thing it asked about" by accident.

That matters more than it sounds. A recurring failure in agent systems is authorisation drift — an approval given for one thing being applied to another, usually in good faith. Binding consent to a specific message closes that by construction rather than by care.

**Three rules that keep it safe:**

1. **Approval only counts on the channel the gate is waiting on.** A 👍 on a message in another thread is not approval for this one. The agent must never go looking for consent elsewhere.
2. **Never approve something you have not been shown.** A 👍 on *"shall I send this?"* is safe because the draft is directly above it. A 👍 on *"shall I proceed with the changes?"* is not — make it show you first.
3. **No reaction is not approval.** Silence means hold, forever, until you answer or withdraw. See [timeout is not consent](../LESSONS.md#3-controls-and-gates).

---

## Writing it down

🤖 **HERMES** — paste into Hermes' own interactive session:

```text
Add these interaction conventions to your identity file — the static one the
learning loop cannot rewrite, not working memory.

WHEN I MESSAGE YOU
- React to my message with ‼️ as soon as you pick it up and start work.
- React 👍 when the task is done.
- React 👎 if you attempted it and could not complete it, and ALWAYS follow a
  👎 with a message saying what failed and what you need. A 👎 alone is a
  silent failure.
- Do not react at all to conversational messages that are not requests.

WHEN YOU ASK ME SOMETHING THAT NEEDS APPROVAL
- Ask ONE clear question, and show me the actual thing first — the draft, the
  diff, the amount, the recipient. Never ask me to approve a description of a
  change.
- Treat 👍 on that specific message as approval, and 👎 as refusal.
- Approval counts ONLY on the message you asked on. Never treat an approval
  from another thread, another channel, or an earlier conversation as covering
  this. Never infer it.
- If I do not answer, HOLD. Do not proceed on your best judgement. Report
  "asked, no answer, holding", move to other work, and carry it forward until
  I answer or withdraw it.
- If an action does not need my approval, do not ask. Act, then tell me.
```

---

## Two other conventions worth having

**A silence marker for scheduled jobs.** Give every automation an explicit way to say "nothing to report" that produces no message at all. Without it, the choice is between noise and ambiguity — and you will train yourself to ignore the channel within a fortnight.

**Ask it to disagree with you.** An agent that agrees with everything is not reviewing your work, and the drift toward agreement is gradual enough that you will not notice it happening. Build the expectation in explicitly: when you propose something, ask for the strongest case against it before the case for. When it corrects you with evidence, say so plainly rather than moving on — the review only works if it is falsifiable in both directions, and an agent that has never once been right against you has not been tested.

**A trigger phrase for retrieval.** Words like *"do you remember"*, *"didn't we decide"*, *"what did we say about"* should be an instruction to search the decision journal before answering, not a rhetorical question. Put the list in the identity file. See [memory](06-memory.md).

---

## Next
**Run now:** nothing new — the conventions above go into the identity file, which prompt 01 already created. Add them to it and confirm the file reads correctly.

**Go to:** [05 — Google Workspace](05-google-workspace.md) — OAuth, the scope trap, and the never-delete-email rule.
