---
title: linktovid
emoji: 📥
colorFrom: indigo
colorTo: blue
sdk: docker
app_port: 7860
pinned: false
---
LinkToVid downloader bot. Configure these Space secrets:
`BOT_TOKEN`, `API_ID`, `API_HASH`.

## Backend notes

- Settings come from real environment variables first; an optional `.env`
  in the working directory is a fallback and never overrides them.
- Logs are timestamped and redact Telegram bot tokens, `Bearer`, `sk-`,
  `ghp_`, and `github_pat_` values. Set `LOG_LEVEL` to change verbosity.
- `GET /healthz` returns `{"status": "ok", "timestamp": ..., "uptime_seconds": ...}`.
  The health server binds `127.0.0.1` by default; container hosts set
  `HEALTH_BIND=0.0.0.0` explicitly (the Dockerfile does).
- Download and music requests use explicit socket timeouts and retries;
  failures are reported to users without leaking raw tracebacks.
- `python hardening.py .` runs a report-only risk scan (eval/exec/
  `shell=True`/`os.system`/pickle/unsafe YAML/TLS-off/hardcoded secrets).
  It never edits files.
