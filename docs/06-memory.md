# The agent brain — the knowledge architecture

By the end of this document the agent has distinct memory stores with different retrieval behaviour, a decision journal that records *why*, and trigger phrases that make it search before it answers.

**🤖 DELEGATE** - use the [memory prompt](../prompts/02-memory-and-decision-journal.md) to set it up, then review what it wrote.

---

## Part I — The knowledge architecture

A single flat memory file gets you 80% of the value. At scale, use **distinct stores with different retrieval behaviour** - this is the highest-leverage structural decision in the whole setup.

| Store | Contents | Loaded | Discipline |
| --- | --- | --- | --- |
| **SOUL / identity** | Who the agent is; standing rules; durable facts about you (role, non-negotiable safety rules) | Every turn | Small, ~fixed |
| **MEMORY** (agent notes) | Operational shortcuts, tool quirks, environment facts, corrections | Every turn | Hard character budget - a cheat sheet, not a database |
| **USER profile** | Your preferences, household/team context, comms style | Every turn | Same budget discipline |
| **Vault** (flat markdown) | **Decision journal:** config changes, cron jobs, model evaluations, debugging root causes, rejected alternatives | Searched on demand, never ambient | Effectively unlimited - one file per decision |
| **Skills** | Reusable procedures with exact commands + known pitfalls | Loaded when relevant | One per domain; **patch, don't rewrite** |
| **Session history** | Full transcripts | Full-text-searched, not ambient | Unbounded, queried not read |

**Put a number on the budget, and write it down.** The right ceiling depends on your model and context window, but the discipline only works if there is something to check against - around **4,000 characters for SOUL and 2,000 for USER** is a sane starting point, and [seeding](07-seeding.md) has you measure against it. A budget you never wrote down is a budget you do not have.

**The rule:** MEMORY/USER are re-sent to the model **every single turn, forever** - so they carry only "what the agent needs to know *now*," never "what happened." If a fact is *why* you decided something, it belongs in the **Vault**, retrieved only when the topic recurs.

- "You prefer concise replies" → **MEMORY**
- "We evaluated Vendor X in July and rejected it because Y" → **Vault**
- "How to set up a three-stage cron pipeline" → **Skill**
- "What did we decide about that vendor contract last month" → **session search**

**Durable identity belongs in SOUL, not memory.** A self-learning agent's memory drifts toward recent salience - a full profile can erode into a one-line note over time. Put the things that must never change (who you are, safety rules) in the static SOUL file, where the learning loop can't touch them.

**Proactive retrieval.** Build a trigger-phrase list into the identity file: "do you remember," "didn't we decide," "we discussed this" = an instruction to **search the vault/history before answering**, not a rhetorical question. It's the difference between continuity and re-deriving everything each time.

**Vault convention that works:** flat markdown notes, each with a Decision / Why / Alternatives-rejected / Verify-or-undo structure, tagged with **agent-chosen tags reconciled against a running tag registry** (so tagging stays flexible without fragmenting). The *"why"* is what makes it useful - an entry that records only *what* changed can't answer *why*, which is the question that actually recurs.

---

## Retrieval needs a map, not a search box

Storage is the easy half. The half that determines whether any of this is useful is whether the agent can *find* the right note when you have not told it where to look.

Keyword search cannot do this. Grep requires you to already know the keyword - which means the agent can only surface what you can already name. Ask *"what should I know about my investments"* and a keyword search returns notes containing the word "investments", not the notes about your holdings, your accounts and the decision you deferred last quarter. None of those necessarily contain the word.

Three cheap layers fix it.

**1. A tag map, resident at session start.** One small file - every tag, a one-line definition, a count, a last-used date - read *in full* at the start of every session. Budget it to a couple of thousand tokens; if it grows past that, tighten the definitions rather than dropping tags.

This is the load-bearing piece and everything else is bookkeeping. The agent holds a map of the **shape of what it knows** before you ask anything, so it can route by concept rather than by string match.

**2. A thin index per tag.** One file per tag, containing one-line pointers - date, title, one-line descriptor, path - never content. Reading a whole tag's index stays cheap, which is what lets the agent see *everything* on a topic and then choose, rather than seeing what matched a word.

The retrieval order becomes: match the request against the tag map → read the matched index in full → pull two to five actual notes → follow **one** hop if a note references a directly relevant sibling. One hop, never transitive. Never read every note under a tag; the thin index exists to make that unnecessary.

Cost is flat whether the store holds 150 notes or 1,500.

**3. Pointer notes, so the vault routes over everything.** This is the part that makes the whole thing work for real questions, and it is the part usually missed.

Your actual information does not live in the vault. It is in project folders, spreadsheets, your identity file, your mail. A map over vault notes alone routes you to *notes about* a topic, not to where the data is.

So some notes are pure pointers. The body is: *"Detailed positions live at `<path>`, last updated `<date>`, owner `<who>`, covers `<what>`."* Tagged and indexed like any other note. Seed one for each domain that matters - finances, property, health, each live project - and verify each path exists when you write it.

**Governance, or the map degrades.** Three tests before creating a tag: would it apply to five or more future notes; is it meaningfully distinct from what exists; is it a reusable noun phrase rather than a one-off. The failure to avoid is hyper-specific tags - a tag for one holding when the right altitude is the asset class. Forty tags holding one note each destroys the map property entirely, because the map stops fitting in the budget and stops meaning anything.

Have the agent create tags autonomously against those tests and **tell you when it does** - permission-asking is friction, silence is drift.

**Log retrievals, and log misses.** One line per read: query, notes pulled, tags hit. And when you tell it *"you should have known that"*, log it as a miss with what should have been retrieved. Hits measure usage; only misses measure accuracy, and misses are what should drive which tags need splitting or merging.

---

## Know what compaction does to your record

Long sessions compact: the conversation so far is summarised and the summary replaces it in the working context. Before you rely on session history as your fallback record, find out precisely what your framework does with the originals.

There are two behaviours and they are very different.

- **Archive.** The original messages stay on disk, flagged inactive, still searchable - but the normal reload path only ever loads active rows. So the record survives, and any future turn in that session sees **only the summary**, unless something explicitly reaches into the archive.
- **Replace.** The originals are gone.

If yours archives, the honest description is: *the record persists, the working context is a lossy summary of it, and the original is reachable only through a side channel most flows never use.* That is a materially weaker guarantee than "everything is stored," and it matters the day you go looking for exactly what you said.

Two follow-ons worth checking rather than assuming. Whether tool-call payloads survive archiving byte-for-byte or get truncated on the way in - text usually does, structured payloads often do not. And whether the conversation store is in your backup at all: it frequently is not, because it holds every raw message unfiltered, which is a genuinely different risk class from backing up curated notes. Excluding it can be the right call. Not knowing you excluded it is not. See [resilience](10-resilience.md).

---

🤖 **HERMES** - paste into Hermes' own interactive session. [Prompt 02](../prompts/02-memory-and-decision-journal.md) sets up the *stores*; this builds the thing that finds anything in them, and prompt 02 does not cover it.

```text
Build the three-layer retrieval system for the vault. Show me the plan before
you write anything.

1. TAG MAP - one file, resident and read IN FULL at the start of every
   session. Every tag, a one-line definition, a note count, a last-used date.
   Budget it to roughly two thousand tokens; if it outgrows that, tighten the
   definitions rather than dropping tags, and tell me when that happens.

2. THIN INDEX PER TAG - one file per tag holding one-line pointers only:
   date, title, one-line descriptor, path. Never note content. Reading a whole
   tag's index must stay cheap.

3. POINTER NOTES - for each domain that matters to me, a note whose entire
   body is where the real information lives: the path, when it was last
   updated, who owns it, what it covers. VERIFY EVERY PATH EXISTS when you
   write it, and tell me about any that do not. Ask me which domains before
   you invent them.

RETRIEVAL ORDER, written into the identity file so it survives a new session:
match the request against the tag map, read the matched index in full, pull
two to five actual notes, then follow AT MOST ONE hop to a directly relevant
sibling. One hop, never transitive. Never read every note under a tag.

TAG GOVERNANCE. Before creating any tag, test it: would it apply to five or
more future notes; is it meaningfully distinct from an existing tag; is it a
reusable noun phrase rather than a one-off. Create tags autonomously against
those tests and TELL ME each time you do - asking permission is friction,
creating them silently is drift.

LOGGING. One line per retrieval: query, notes pulled, tags hit. And give me a
way to record a MISS - when I tell you "you should have known that", log what
should have been retrieved and was not. Hits measure usage; only misses
measure accuracy.

Then prove it works with a query whose answer shares NO keyword with the note
that should surface. If it fails that, the map is wrong, not the query.
```

**Build this before the fancy version.** A semantic or vector index catches relationships that share no keyword at all, and it is real infrastructure - an index to keep in sync, embedding cost per note, another thing that rots unmaintained. At a few hundred notes the map and the thin indexes solve the actual problem for a fraction of the cost. Write down the threshold at which you would revisit, so deferring is a decision rather than something forgotten.

---

## Next
**Run now, in this order:**
1. [Prompt 02 — memory & decision journal](../prompts/02-memory-and-decision-journal.md) - the stores, the vault, and the proactive-retrieval triggers.
2. The **retrieval-layer prompt inline above** - the tag map, thin indexes and pointer notes. Prompt 02 does not cover these, and they are the part that determines whether any of it is findable.

Review what both write. This is the file you will live with longest.

**Go to:** [07 — Seeding](07-seeding.md) - the box you just built is empty; this is how you fill it.
