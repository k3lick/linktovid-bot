# Changelog

All notable changes to this project. Entries are grouped by the real
commit dates in git history; this repo has never cut a tagged release,
so there are no version numbers here — only dates.

## Unreleased

- Added `ruff` lint config (`pyproject.toml`: rules E, F; 127 columns) and
  fixed the 5 findings it reported (unused import, unused exception
  variable, 3 over-long lines). No behaviour change.
- Added `.env.example` covering every environment variable the code reads.
- Replaced the stale CI workflow with `.github/workflows/ci.yml`, which
  runs `ruff check .` and the real test suite on every push and pull
  request. The old workflow tolerated "no tests collected" even though
  tests exist.
- Added a "Run locally" section to the README with labelled Linux, macOS,
  and Windows instructions.

## 2026-12-04

- Backend hardening: environment loading from real env first with `.env`
  as a non-overriding fallback; log redaction of bot tokens, `Bearer`,
  `sk-`, `ghp_`, and `github_pat_` values; `GET /healthz` health server
  (loopback by default); explicit socket timeouts and retries on download
  and music requests; `python hardening.py .` report-only risk scan;
  5-test stdlib suite (`tests/test_hardening.py`).

## 2026-11-23

- TikTok: fall back to a CDN resolver when yt-dlp hits status 10231;
  two resolvers (tikwm, tikmate) with retries, mp4 validation, and a log
  line for every failed route; longer tikwm timeout plus an ssstik route;
  mp4 validated before sending.

## 2026-11-21

- Music: accept a cookie jar (file or `YT_COOKIES_B64`); add a SoundCloud
  fallback; report bot-wall blocks honestly instead of failing silently.

## 2026-11-09

- CI: switch the workflow from conda to pip.

## 2026-11-08

- Removed the public Telegram Desktop API pair default; the owner's own
  `my.telegram.org` pair is now required via env vars.

## 2026-10-29

- Added the GitHub Actions workflow for the Python package (originally
  conda-based).

## 2026-10-05

- Bumped the yt-dlp pin to force an extractor refresh (TikTok 10240 fix).

## 2026-10-04

- Initial commit: LinkToVid bot — video/music downloader with MTProto
  2 GB uploads.
- Keep-alive/health server fixes: import threading, lazy-import
  `ws_bridge` so hosts without it still run, wait for env injection
  instead of exiting at once, remove a stray `SystemExit` that killed
  startup when `SELF_PING_URL` was set; restore the bot startup command.
