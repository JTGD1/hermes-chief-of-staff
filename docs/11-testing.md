# 11 — Testing and verification

By the end of this you will have a single command that runs every test guarding your agent's own code, a rule for what counts as proof that a fix works, and a coverage mechanism that fails loudly when it stops covering things.

🤖 **DELEGATE** the build. 👤 **YOU** decide what counts as evidence.

---

## Why tests

Most agent builds have no tests at all. The agent writes a script, runs it once, says it works, and moves on. That is survivable for a week and corrosive over a year: every fix is unguarded, every refactor is a coin flip, and the upstream-drift advice in [LESSONS.md](../LESSONS.md) - *cherry-pick fix-class commits, testing each* - is literally unexecutable, because there is nothing to run.

You are also going to accumulate safety controls: gates, watchdogs, scope restrictions. Those are the things most worth guarding and the least likely to be exercised in normal operation. Without a suite, a control can silently stop working and nothing will tell you until the day it was supposed to fire.

---

## 1. One canonical command

Establish it early, before there is much to test, so that everything written afterwards is written with somewhere to put its test.

🤖 **HERMES** - paste into Hermes' own interactive session:

```text
Create a single canonical test command for this project - one script that runs
every test suite, from a clean environment, deterministically.

Requirements:
- Fixed environment: pinned timezone, fixed hash seed, no reliance on my shell
  state or working directory.
- Fast enough that I will actually run it. Sub-second is achievable for a
  project this size; anything over a minute will get skipped.
- Exits non-zero on any failure, and prints a one-line summary I can read
  without scrolling.
- COVERAGE-DRIFT GUARD: exit non-zero if there exists a test file in the tests
  directory that this runner does not run. A runner that silently shrinks is
  worse than no runner.
- DECLARES ITS OWN GAPS: print, every run, the classes of thing this suite
  cannot cover - anything needing a live scheduled fire, a real external
  service, or a real fresh process. A green run must never read as
  "everything is verified."

Then wire it in as the project's verification command, so anything that checks
whether the code is sound runs this and records the result.
```

If your agent framework has a notion of a verification or "done" check, wire this in as the thing it calls. Otherwise you will have a suite that exists and a verification step that ignores it.

---

## 2. What counts as proof

**Test the mechanism, not a proxy for it.** A green test that asserts on an intermediate artifact tells you nothing about the runtime path. Two expensive bugs here both shipped past a passing suite:

- A configuration fix verified against one shell type, when the code invokes a different one. The test never ran a shell at all.
- A regex asserted to describe an exclusion rule, while the actual shell command implementing that rule was never updated to match. The test checked the regex.

In both cases the assertion was correct and the mechanism was broken. Before treating a test as proof, name the actual runtime path - *which process, which shell invocation, which real file* - and confirm the test exercises that. If the real path cannot be reached from a test, say so explicitly rather than letting a proxy stand in unremarked.

**Prove the acting path, not the refusal.** For any guard, gate or watchdog, the test that matters is the one where it *fires*. A control whose suite has only ever observed it correctly declining to act has not been verified - you have tested the guard.

Construct a genuine positive case. A real process at a real resource ceiling. A real unauthorised write that lands. Then confirm the control catches it.

**For safety-critical controls, prove the harm.** The strongest verification available is: disable the control, watch the damage actually occur, confirm it is real, restore the control, confirm the damage no longer occurs. A test asserting "the gate would have caught this" is weaker than a file on disk containing the exact thing the gate exists to prevent.

**Verify against a fresh process.** Anything that takes effect at process start - resource limits, imported modules, configuration read once at initialisation - is inert on every already-running process, however correct it is on disk. Verifying in a fresh instance proves the fix is right and proves nothing about the process you are currently in. Restart, then check.

**RED/GREEN, not just GREEN.** Before accepting a fix, see the test fail against the old code. A test written after a fix, which passes immediately, has not been shown to detect anything.

**Check that your assertion helper actually raises.** Shared test helpers accumulate in any suite an agent writes - `check(condition, message)` and its relatives. If one reports a failure without raising, every test calling it is green permanently, and nothing about the suite output says so: the total looks healthy, each test reads correctly, and the individual assertions are all true statements about a system nobody verified.

*Twenty of twenty-two tests in one file here called a helper that never raised.*

The test is one line per helper, not per test: break the thing on purpose and confirm something goes red. And when quoting a suite as evidence, **count assertions rather than tests** - a suite total counts what ran, not what was checked.

---

## 3. Positive controls

For anything that filters, gates or extracts, a passing test proves nothing was *added* incorrectly. It does not prove nothing was *lost*.

Silent omission is the harder failure mode and the more common one. A fetch that returns four of eight items looks exactly like a fetch from a quieter day.

So for every extraction or filtering step, test both directions:

- **Nothing invented.** A fabricated item is not present in the output.
- **Nothing dropped.** Every genuine item is present, asserted **by identity, not by count**. Counting catches a truncation; only naming catches a substitution.

Then inject the bug deliberately - drop every third item - and confirm the test names the exact missing identifier before you revert.

---

## 4. Where tests go

Keep them in the same repository as the thing they guard, and keep that repository backed up. A test suite that exists only on the machine it tests is not a control.

Promote anything ad hoc. Checks written to answer a question during an investigation are usually the sharpest tests you will write - they target something that actually broke. Written as a throwaway script they run once and are lost, and the coverage-drift guard cannot see them, because they are not test files. Move them in.

---

## 5. Your tests can write into production, and you will not notice

Test isolation is usually handled by a fixture that redirects paths to a temporary directory. It works, it is standard, and it has a specific hole: **it only redirects the paths it was told about.**

The failure looks like this. Most paths in the code are derived per-call, so the fixture catches them. One is a **module-level constant** - a log file, a trajectory record, a state path - frozen at import time, before any fixture runs. The fixture never redirects it because it never sees it. Every test run then appends synthetic data to the real production file: fabricated process IDs, invented counts, timestamps that never happened.

Nothing fails. The suite is green. The contaminated file is one your monitoring reads, and now every trend line drawn from it is part real and part fiction, with no marker separating them. In one case here, a third of a production trajectory log turned out to be test fixture data, and the only reason anyone looked was an unrelated audit.

Three things follow:

- **Audit for module-level path constants specifically.** Grep for paths assigned at import scope. Every one is a candidate; each needs to be either derived per-call or explicitly covered by the fixture.
- **Assert the isolation itself.** Record a hash or mtime of each real data file before the suite, check it after, and fail the run if anything outside the temp directory changed. This is a test of your tests, and it is the only thing that catches the next constant somebody adds.
- **Treat contaminated history as contaminated.** When you clean it, do not quietly delete the bad rows and carry on with the curve - say how many were removed and over what period, because any conclusion previously drawn from that series was drawn from fiction.

The same class of bug appears whenever a test double is applied at a level below where the value was captured. If something is read once, at import, mocking it later mocks nothing.

---

## 6. What this cannot cover

State it out loud, in the runner's own output, so a green run is never mistaken for total coverage:

- **Live scheduled fires.** A job is not running until it has fired on its own schedule and produced output you have looked at. No suite can assert that.
- **Real external services.** Provider auth, delivery, third-party APIs.
- **Environment-scoped behaviour** that only appears in a genuinely fresh process, a real login shell, or under real concurrency.

These need behavioural verification against the live system. The suite guards the code; it does not tell you the system is working.

---

## Next
**Run now:** the prompt inline in this document - after reading the argument above it.

**Go to:** [12 — Self-modification](12-self-modification.md) - what happens when the agent edits its own skills and memory.
