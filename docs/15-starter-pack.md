# 15 — Starter pack

Sixteen things worth building once the core works. Each names the [pipeline pattern](08-automation.md) it uses, the non-obvious part, and the trap.

These are not features to install — they are shapes. The value is seeing which pattern each maps to, because after four or five you stop needing the cookbook.

🤖 **DELEGATE** each as a separate job. 👤 **YOU** approve anything that sends, spends or books.

> **Build them one at a time and let each run for a week before adding the next.** Ten automations built in a weekend is ten unverified jobs, and the one that silently stopped is indistinguishable from the nine that are working.

**A framing that applies throughout, and especially to the advisory ones:** the agent's job is to prepare you for a better conversation with an expert, not to be one. Where a recipe below touches health, parenting, money or law, that boundary is the design, not a disclaimer.

---

## Acting in the world

Start here. These are the ones that make the whole thing feel worth building.

### 1. Restaurant and appointment booking
Checks availability on sites that have no API, holds a table, books the haircut, joins the waitlist.

**Pattern:** persistent browser daemon + approval gate.
**Non-obvious:** the daemon is the design. A long-lived headless browser holds your logged-in sessions and stays up; the agent attaches to it rather than launching a browser per task. Cold-starting means re-authenticating every time, which is slow enough that you stop using it.
**Trap:** the final click is yours, never the agent's; it must never hold a raw card number; and never let tab cleanup touch the profile directory. All three are spelled out with the reasoning in [advanced](13-advanced.md) — read that before building this one.

### 2. Travel and route planning
Journey times, feasibility of an itinerary, what is near what, whether the connection is survivable with children.

**Pattern:** deterministic fetch from a routing API → model reasons over real numbers.
**Non-obvious:** the model is good at *"is this itinerary sane"* and bad at distances. Give it real numbers and let it judge; never let it estimate a journey time.
**Trap:** a dull one that will cost you an hour — HTTPS calls from one skill failing while everything else works usually means that skill invokes a system interpreter too old for a modern TLS handshake. Check which interpreter it actually calls.

---

## Daily rhythm

### 3. Morning briefing
Calendar, weather, overnight mail worth knowing about, what is due today. Delivered before you wake.

**Pattern:** three-stage — deterministic fetch → cheap classify → good model writes.
**Non-obvious:** the fetch must be a script, not a model. A model asked to "fetch and summarise your inbox" will occasionally summarise an inbox it invented. Keep the model out of retrieval entirely and hand it JSON.
**Trap:** briefings decay into unread wallpaper. Give it permission to say "nothing needs you today" and mean it.

### 4. Feed digest
Watch the accounts you actually follow, read the day's posts, tell you only what is *urgent or genuinely new* — not a summary of everything.

**Pattern:** deterministic fetch → cheap triage → writer, with a silent path.
**Non-obvious:** the useful output is a judgement, not a summary. Ask for a signal word — *urgent / worth knowing / nothing* — before the prose, so you can triage on a phone in two seconds. "Nothing today", three days running, is the digest working.
**Trap:** this is the most adversarial input you will ingest, because the surface includes anything the accounts you follow choose to repost. The triage stage must hold **no shell, no network, no send**. Payloads arrive as data written to a file by the fetch stage. See [untrusted input](12-untrusted-input.md).

### 5. Bedtime facts
A few genuinely interesting, age-appropriate facts each evening, to a family thread.

**Pattern:** model writes, deterministic sends.
**Non-obvious:** keep a record of what it has already sent, or it will rediscover the same three facts about octopuses forever. Store **dates of birth, not ages**, in the identity file — ages go stale silently and you will not notice until the content is two years too young.
**Trap:** it delivers to your family. A test run that fires the real job sends a real message to real people at a strange hour. Gate anything family-facing so a manual or verification trigger cannot deliver.

---

## Advisory — where the expert boundary matters

### 6. Parenting: in-the-moment guidance grounded in actual evidence
You describe what just happened — the refusal, the meltdown, the sibling thing, the answer you gave and immediately doubted — and get a short, specific, age-appropriate response drawing on developmental research rather than on the internet's opinions.

**Pattern:** conversational, with retrieval; not a scheduled job.
**Non-obvious:** three things make this work rather than being a worse search engine.

*Source discipline is the entire feature.* Parenting is a field where confident advice outruns the evidence badly, and the volume of blog content means an unconstrained model will synthesise exactly that. Instruct it explicitly: draw on developmental psychology and peer-reviewed work, name what it is drawing on, and **say plainly when the evidence is thin, contested, or extrapolated from a different age group.** "The research here is weak and here is what it does suggest" is a real answer. Confident advice with no provenance is the failure.

*Ages must be live.* With more than one child, an answer that is right for the eldest is wrong for the youngest. Dates of birth in the identity file; let it compute. Advice pitched at the wrong developmental stage is worse than none — it makes you feel unreasonable for the wrong reasons.

*It must be short.* You are asking mid-frustration, one-handed. Six hundred words is useless. Ask for the concrete thing to say or do first, and the reasoning underneath only if you want it.

**Trap:** it will slide toward reassurance, because that is what the training data does. Ask for the honest read, including when the answer is that the behaviour is developmentally normal and the problem is your expectation.

**And give it an escalation boundary, the same way the health recipe has one.** A parent asking about repeated meltdowns may be circling something — attention, anxiety, sensory, developmental — that wants a professional rather than a better bedtime routine. The agent's job at that threshold is to help you *notice it*, not to manage past it with strategies. Instruct it explicitly: when a pattern is persistent, worsening, or outside the usual developmental range, say so and say who to ask. It is not a clinician and must not behave like one.

Keep what it stores about your children minimal. This is the most sensitive data in the system after medical records, and it belongs to people who did not consent to any of it.

### 7. Health: preparation, protocols, and better questions
Pull your records from patient portals, suggest which markers are worth asking for, prepare you for an annual physical with questions actually worth the appointment's fifteen minutes, and build training and recovery protocols from the evidence rather than from podcasts.

**Pattern:** persistent browser for the portals → deterministic extract → model reasons and drafts.
**Non-obvious:** the highest-value output is not a recommendation, it is **a better set of questions.** Most people leave a physical having discussed nothing they meant to. Walking in with a prioritised list — informed by your own trend data over several years — changes the appointment more than any protocol will.

For protocols, insist on evidence grading. The longevity and recovery space is built on confident extrapolation from small studies with young male cohorts. Require it to state, for any protocol it suggests: study size, population, whether it replicates, and what the effect size actually was. A protocol with a specific number attached — this many minutes, this many times a week, at this temperature — should be traceable to where the number came from, or flagged as convention rather than evidence.

**Scope the protocol work to a healthy adult, explicitly.** There is a real tension in this recipe: it says "not a doctor" and then has the agent designing training and recovery protocols. For an unmedicated adult with no conditions those coexist fine. Add a medication, a cardiac history, a pregnancy or a chronic condition and protocol design *is* the clinical territory the recipe just forbade. Put the qualifier in the identity file: protocols assume a healthy adult, and any condition or medication moves protocol design into the expert conversation too.

One practical note: automated retrieval from a patient portal may sit outside its terms of service, and health-data rules vary by jurisdiction. Check yours, or pull the records by hand and let the agent work from what you give it.

**Trap, and this one is serious on two fronts.**

*Clinically:* it is not a doctor and must never behave like one. It prepares, contextualises and drafts questions. It does not diagnose, does not tell you to change a medication, and does not tell you a symptom is nothing. Put that in the identity file, not in your memory of having decided it.

*On data:* medical records are the most sensitive thing you will ever put on this machine. Decide before you start where they live, whether they are in the backup, whether they are in the [whole-disk backup](09-resilience.md) and therefore on a drive, and whether the model provider's retention policy is one you accept for this specific category. If you are unsure, keep the records local, extract only what a given question needs, and never let them into always-loaded memory.

---

## Watchers — the things you would otherwise miss

### 8. Ticket and presale window tracker
Ballots, phased sales, and the two-week windows where missing it costs you a year. Plus **the routes most people miss**: club and members' presales, cardholder early access, sponsor windows, alumni and supporter schemes that open days before the public.

**Pattern:** standalone state-aware monitor. It remembers what stage each event is at and speaks only when a stage changes.
**Non-obvious:** the value is not "tickets went on sale" — by then you have lost. It is *"the presale you qualify for opens in nine days, here is the eligibility route."* So the state it tracks is **your access paths**, not the event. Record which cards, memberships and schemes you hold, and let it reason about which apply.
**Trap:** these dates move and are frequently announced somewhere that is not the official page. Have it record where it last confirmed each date and re-check on a schedule. A date fetched once eighteen months ago is a guess wearing a timestamp.

### 9. Date-dependent financial events
Vesting cliffs, option windows, lockup expiries, renewal dates, tax deadlines.

**Pattern:** standalone state-aware monitor, long horizon.
**Non-obvious:** it should fire on the *decision* date, not the event date — the day you need to have chosen, usually weeks earlier. Specify that when you set each one up.
**Trap:** date arithmetic belongs in code, never in the model. Split it: the model interprets the rule, a script computes the dates.

### 10. Quiet-thread monitor
Things you replied to and dropped. Conversations awaiting *you*, not them.

**Pattern:** deterministic fetch → cheap classify.
**Non-obvious:** the signal is a thread whose last message is inbound and older than N days. Cheap to compute, needs no model.
**Trap:** the classic silent failure. A monitor that finds nothing looks identical to one whose fetch broke seven weeks ago. Have it report a heartbeat — *"checked 340 threads, 0 flagged"* — rather than silence.

---

## Records and money

### 11. Keeping a structured record current
Take a domain where the truth is scattered across mail, statements and documents — insurance policies, subscriptions, warranties, service history, holdings — and maintain one structured record of it, updated on a schedule.

**Pattern:** state-mutating gate — model composes, deterministic code writes.
**Non-obvious:** the technique generalises further than it first appears, and the subscriptions version is more immediately useful to most people than the financial one. The discipline is identical either way: any write into a record you make decisions from needs the same [provenance gate](11-self-modification.md) as memory does. Model judgement writing directly into a record of record is the fabrication risk with a bigger blast radius.
**Trap:** a dropped entry is far worse than an invented one and much harder to spot — an incomplete record looks exactly like a quiet month. Test for omission explicitly: assert every expected entry is present **by name**, never by count.

### 12. Live market data
Prices, options chains, position arithmetic you would otherwise do in a spreadsheet — from your phone.

**Pattern:** deterministic fetch from a market data library → model reasons over the returned numbers.
**Non-obvious:** the split matters more here than anywhere. **Every number comes from the data call; the model never states a price from memory.** Have it cite the quote timestamp in the answer. A stale or invented price that looks plausible is worse than no answer.
**Trap:** it is not a financial adviser and will sound like one if you let it. Scope it to *retrieve, compute, and lay out the considerations* — not to recommend.

---

## Household

### 13. A second agent for a partner
Their own agent, memory, briefing and voice, reachable from their own phone. One machine, one bridge, routed by sender.

**Pattern:** separate profile under a multiplexed gateway.
**Non-obvious:** it is genuinely two assistants, not a shared one. Most of the value is that neither has to be a compromise between two people's preferences.
**Trap:** **isolation is memory-layer, not OS-layer** — verify it with a live test rather than inferring it from the routing. Full treatment in [advanced](13-advanced.md), and register both profiles in every control you build ([control integrity](16-control-integrity.md)) or the second silently escapes coverage.

### 14. Multi-step nudge campaigns
A sequence carrying something slow and important over weeks — an estate plan, a renovation decision, a health protocol — with steps arriving on a schedule that adapts to whether the previous one landed.

**Pattern:** state-aware monitor over a defined sequence.
**Non-obvious:** the interesting part is what happens when a step stalls because **you** did not do your part. It should notice and say so, rather than advancing the schedule past an unmet dependency.
**Trap:** a paused sequence with absolute dates baked in cannot simply be resumed months later — every step fires instantly into a no-op. Store relative offsets, or record explicitly that resuming requires a date rewrite.

---

## Self-maintenance

### 15. Weekly upstream digest
New fix-class commits in the software your agent runs on, triaged and mailed to you. See [upstream drift](14-upstream-drift.md).

### 16. Daily health digest
Is everything actually running. See [resilience](09-resilience.md) — this is the one that stops the other fifteen failing silently.

---

**A closing bias.** The ones that earn their keep longest are the *watchers* — things that speak rarely and only when something changed. The daily digests are more fun to build and the first to become wallpaper.

---

## Next

**Go to:** [16 — Control integrity](16-control-integrity.md) — knowing your restrictions are still restrictions.
