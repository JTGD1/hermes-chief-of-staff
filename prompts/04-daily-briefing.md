# Prompt 4 — First automation: a daily briefing

Builds your first scheduled job as a three-stage pipeline — silent gate, deterministic no-LLM fetch, model that writes from structured data only — and forces an honest BUILT-vs-LIVE report.

**🤖 DELEGATE** — the point of this one is that it must not claim to be live until it has fired on its own schedule at least once.

---

```text
Build me a morning briefing cron. Use a three-stage pattern: a gate that decides if
there's anything to send, a DETERMINISTIC (no-LLM) fetch that pulls my calendar + inbox
and emits structured data verbatim, and a stronger model that writes the summary from
that structured data only. (Do not use an LLM for the fetch — a model asked to transcribe
will occasionally fabricate; keep it a script.) Run it at [TIME], deliver to my message
home channel, and use exception-only logic where appropriate. Do NOT report it as "live"
until it has fired on its own schedule at least once — tell me its real run status. Log
the job to the vault.
```

Related: [pipeline patterns](../docs/09-automation.md) · [always-on service](../docs/03-messaging-and-service.md)
