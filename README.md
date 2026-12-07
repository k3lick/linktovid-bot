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

## Run locally

Requires Python 3.10+ and FFmpeg (for video merging and mp3 conversion).
Copy `.env.example` to `.env` and fill in at least `BOT_TOKEN`
(`TELEGRAM_API_ID` / `TELEGRAM_API_HASH` too for >50 MB files).

### Linux (bash)

```bash
sudo apt install ffmpeg
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python bot.py
```

### macOS

```bash
brew install ffmpeg python@3.11
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python bot.py
```

### Windows (PowerShell)

```powershell
winget install Gyan.FFmpeg Python.Python.3.11
py -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
py bot.py
```

Or run the container instead: `docker build -t linktovid-bot . && docker run --env-file .env linktovid-bot`.
