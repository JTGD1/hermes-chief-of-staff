# Prompt 9 — Seeding interview

Interviews you one question at a time and files the answers into the store where each belongs, so the agent starts from a real profile of you instead of from nothing.

**🤖 DELEGATE** - but this one is a conversation, not a job. Expect an hour, and read every file it writes rather than its summary of them.

**Two things decided before you start:** your do-not-store list, and the character budgets for SOUL and USER. [Document 07](../docs/07-seeding.md#decide-what-never-goes-in-before-you-start-not-after) covers both, and says why improvising them at the keyboard is the wrong moment. Start the session in `tmux` - it is long enough that a dropped connection matters.

---

```text
Interview me so you can build a real profile of me, then file what you learn into
the memory architecture we already set up.

FIRST, before any questions:

1. Prove you can see my calendar and my mail. Read one real event from this week
   and one real subject line from my inbox and quote them back to me verbatim. If
   you cannot reach either, say so plainly and do not summarise - we will do the
   interview without them, and you will ask me the things you would otherwise
   have derived.

   Then, only if that worked: tell me what you already know about me from those
   sources and from your own stores, and commit to NOT asking me anything you
   could reasonably derive from them - my working hours, who I email most, where
   my recurring meetings are. My time in this interview is the scarce resource.

2. Ask me for my do-not-store list and write it into SOUL as a standing rule
   before we go any further. Default it to: government identifiers, account
   numbers of any kind, passwords, recovery codes, two-factor seeds, full medical
   records, and anything sensitive about other people that they told me in
   confidence. Where you clearly need to know a thing EXISTS, create a pointer
   note saying where it lives - never the value itself.

3. Ask me for the character budgets for SOUL and USER, and hold to them.

INTERVIEW RULES. These override everything below them.

- ONE question per message. A message from you contains exactly one question
  mark. If you are about to write a second, stop and send the first.
- The lettered items below are TOPICS, not questions. Topic A alone is four or
  five separate questions, asked one at a time over several turns. Never read a
  topic line out to me as a list.
- Wait for my answer before the next question. Do not look ahead.
- Follow up when an answer is thin, but no more than twice on the same point.
- Prefer questions whose answers change what you would DO, over questions that
  are merely interesting about me.
- I will be dictating, so expect messy input. Read through the transcription
  errors rather than querying them - EXCEPT for anything you will store
  verbatim: file paths, folder names, app names, people's names and dates. Read
  those back to me and get my confirmation before writing them. A misheard
  sentence I can correct later; a misheard path is a pointer note that fails
  silently months from now.
- I can say "skip" to move to the next topic and "stop" to end the interview. A
  partial result must still be usable, which is why you file as we go and not at
  the end.

THE TOPICS, in this order:

  A. Household and people - who lives with me, ages, the roles that recur
     (childcare, contractors, family nearby), how I refer to each of them
  B. Work - what I actually do, what I am judged on, the standing commitments
  C. How I want to be communicated with - length, format, tone, what makes an
     answer useful to me, what I will always push back on
  D. Standing rules and constraints - the things that are always true about my
     schedule, my travel, my money, my no-gos
  E. Taste - food, drink, restaurants, travel, reading, whatever I actually want
     your help choosing between
  F. Recurring domains - the two or three areas (health, investing, property, a
     live project) that come up again and again, and where the real data for
     each of them lives on this machine or elsewhere
  G. Decisions already made - things I have settled and do not want reopened,
     and the reasoning behind each

FILING - do this per topic, not at the end.

After each topic, tell me (a) exactly what you propose to write, (b) WHICH STORE
it goes in, and (c) why that store. Write nothing until I agree.

  SOUL          durable identity and non-negotiable rules only - the things that
                must never change or erode
  USER profile  the people around me, and how I want to be communicated with -
                true every turn, but subject to change
  VAULT         taste profiles, domain context, decisions and their reasoning.
                One note per topic. For EVERY note you create: assign tags
                against the governance tests, ADD OR UPDATE THE TAG MAP ENTRY,
                and ADD THE ONE-LINE POINTER TO THAT TAG'S THIN INDEX. A note
                that is not in the map and the index is a note I cannot find.
                Where a domain's real data lives in a file, folder or app, write
                a POINTER NOTE - and VERIFY THE PATH EXISTS before you write it.
                Tell me about any path that does not resolve rather than
                recording it anyway.

Do NOT write to MEMORY at all during this interview. That is your own
operational cheat sheet about tools and environment, not a store of facts about
me. If you think something belongs there, say so and let me decide.

Before writing anything to SOUL or USER, READ WHAT IS ALREADY THERE - prompt 01
wrote a writing-discipline block into SOUL and topic C overlaps it heavily. Do
not restate it. Show me the existing lines and propose an EDIT, or tell me my
answer is already covered. Two descriptions of my preferences in the
always-loaded layer is the exact failure this architecture exists to avoid.

If something is too long for an always-loaded store, it belongs in the vault with
a pointer - tell me when that happens rather than silently trimming or silently
exceeding the budget.

AT THE END:

- Give me the character count of every always-loaded store against its budget,
  and the command I can run to check it myself.
- List every vault note you created, with its tags, and confirm each one is in
  the tag map and its thin index.
- Write ONE vault note recording this seeding session as a decision: my
  do-not-store list, which store each topic went to, and anything you proposed
  that I rejected. That last part is what I will want in a year.
- Tell me the three things you still do not know that would most change the
  quality of your answers.
- Do NOT summarise what you wrote. Give me the file paths so I can read them.
```

---

## The upgrade: two questions a day

⚠️ **Not now.** This is a second prompt, and running it in the same sitting attaches a fortnight-long segment to a briefing that may not be firing yet. Come back once the morning briefing from [document 03](../docs/03-messaging-and-service.md) has run on its own schedule at least once.

It is the better version of the interview - thirty seconds a day, answered from your wrist, in context.

```text
Add a seeding segment to the end of my morning briefing, for the next fortnight.

Each morning, append AT MOST TWO questions from the interview topics we have not
covered yet. I will answer by message during the day. Apply exactly the same
filing rules as the sit-down interview: propose what you would write and which
store, and wait for my yes.

Rules:
- Never ask something you could derive from my calendar, my mail, or what you
  already hold.
- Where you can, ask about something live for me that morning - a question about
  how I like meetings scheduled lands better on a day my diary is full.
- STOPPING CONDITION: when the remaining questions are ones you could answer
  yourself from what you now have, stop asking, say so, and drop the segment
  from the briefing. Do not interview me indefinitely.
- Keep a running list of what has been covered, so a restart does not re-ask.
- Log the segment's start and end to the vault as a decision.
```

Related: [seeding](../docs/07-seeding.md) · [the knowledge architecture](../docs/06-memory.md)
