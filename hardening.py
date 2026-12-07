"""Backend hardening: env loading, secret redaction, logging, risk scan.

Standard library only so this module can be imported without the bot's
third-party dependencies (telegram, yt-dlp, ...).
"""
from __future__ import annotations

import json
import logging
import os
import re
from datetime import datetime, timezone
from pathlib import Path

REDACT_PATTERNS = [
    (re.compile(r"Bearer\s+[A-Za-z0-9._\-]+", re.I), "Bearer [REDACTED]"),
    (re.compile(r"\bsk-[A-Za-z0-9_\-]{8,}\b"), "[REDACTED_SK]"),
    (re.compile(r"\bghp_[A-Za-z0-9]{8,}\b"), "[REDACTED_GHP]"),
    (re.compile(r"\bgithub_pat_[A-Za-z0-9_]{8,}\b"), "[REDACTED_GITHUB_PAT]"),
    (re.compile(r"\b\d{8,10}:[A-Za-z0-9_-]{30,}\b"), "[REDACTED_TG_TOKEN]"),
]

RISK_PATTERNS = [
    (re.compile(r"\beval\s*\("), "high", "eval"),
    (re.compile(r"\bexec\s*\("), "high", "exec"),
    (re.compile(r"shell\s*=\s*True"), "high", "shell_true"),
    (re.compile(r"\bos\.system\s*\("), "high", "os_system"),
    (re.compile(r"\bpickle\.load(s)?\s*\("), "high", "pickle_load"),
    (re.compile(r"yaml\.load\s*\((?![^)]*Loader\s*=\s*yaml\.SafeLoader)"), "medium", "unsafe_yaml_load"),
    (re.compile(r"verify\s*=\s*False"), "medium", "tls_verify_disabled"),
    (re.compile(r"(AKIA[0-9A-Z]{16}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|"
                r"api[_-]?key\s*=\s*['\"][^'\"]{8,}['\"])"), "high", "hardcoded_secret"),
]


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def redact(value) -> str:
    s = str(value)
    for pat, repl in REDACT_PATTERNS:
        s = pat.sub(repl, s)
    return s


class RedactFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        try:
            record.msg = redact(record.msg)
            if record.args:
                if isinstance(record.args, tuple):
                    record.args = tuple(redact(a) for a in record.args)
                elif isinstance(record.args, dict):
                    record.args = {k: redact(v) for k, v in record.args.items()}
        except Exception:
            pass
        return True


def load_dotenv(path=".env") -> None:
    """Load KEY=VALUE pairs from .env without overriding real env vars."""
    p = Path(path)
    if not p.exists() or not p.is_file():
        return
    for raw in p.read_text(errors="ignore").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        if k.startswith("export "):
            k = k[7:].strip()
        if not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", k):
            continue
        v = v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in "'\"":
            v = v[1:-1]
        os.environ.setdefault(k, v)


def setup_logging(level: str = "INFO") -> None:
    logging.basicConfig(
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
        level=getattr(logging, level.upper(), logging.INFO),
        force=True,
    )
    for h in logging.getLogger().handlers:
        h.addFilter(RedactFilter())


def write_summary(path, payload: dict) -> Path:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return p


def risk_scan(root=".") -> list[dict]:
    root = Path(root)
    findings = []
    for p in sorted(root.rglob("*.py")):
        if any(part in {".git", "__pycache__", ".venv"} for part in p.parts):
            continue
        for i, line in enumerate(p.read_text(errors="ignore").splitlines(), 1):
            for pat, severity, label in RISK_PATTERNS:
                if pat.search(line):
                    findings.append({"file": str(p), "line": i,
                                     "severity": severity, "label": label,
                                     "quote": redact(line.strip())[:180]})
    return findings


if __name__ == "__main__":
    import sys
    root = sys.argv[1] if len(sys.argv) > 1 else "."
    found = risk_scan(root)
    for f in found:
        print(f"{f['severity']:6} {f['file']}:{f['line']} {f['label']}: {f['quote']}")
    print(f"{len(found)} finding(s); report only — no files changed")
    raise SystemExit(1 if any(f["severity"] == "high" for f in found) else 0)
