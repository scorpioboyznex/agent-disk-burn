<div align="center">

<img src="docs/banner.png" alt="agent-disk-burn — 287 GB written for a 25 MB log, is your AI agent burning your SSD, neon blue cyberpunk banner" width="100%">

# 🔥 agent-disk-burn

### 287 GB Written. For a 25 MB Log. Is Your AI Agent Burning Your SSD?

**One command audits every AI coding agent's logs on your disk — and caps the ones eating your SSD.**

Antigravity · Claude Code · Codex · Cursor · Gemini CLI · OpenCode

[![Free](https://img.shields.io/badge/Free-No_Account_No_Upload-00d4ff?style=for-the-badge)](#install)
[![CI](https://github.com/scorpioboyznex/agent-disk-burn/actions/workflows/ci.yml/badge.svg)](https://github.com/scorpioboyznex/agent-disk-burn/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-ff2ea6?style=for-the-badge)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-0891b2?style=for-the-badge)](https://www.python.org/)
[![Zero Dependencies](https://img.shields.io/badge/Zero-Dependencies-0e7490?style=for-the-badge)](#install)
[![Read Only](https://img.shields.io/badge/Read--Only-By_Default-155e75?style=for-the-badge)](#honest-limits)

**Read-only by default. A verdict in seconds — COOL, WARM or BURNING.**

<img src="docs/demo.gif" alt="agent-disk-burn demo: 287 GB written for a 25 MB log, verdict BURNING, cap it with one command" width="300">

</div>

---

## 🚨 Why agent-disk-burn?

In November 2026 a developer measured Google's **Antigravity CLI** writing
**287 GB in about 3.5 hours — for a task log that never grew past 25 MB**
([issue #1641](https://github.com/google-antigravity/antigravity-cli/issues/1641),
still open and unfixed in 1.5.30 as of 14 Dec 2026). The background-task
logger truncates and rewrites the *entire* accumulated log about once a
second instead of appending the new bytes. A 25 MB log costs 25 MB a
second — over 90 GB an hour, silently wearing out your SSD.

Antigravity is not alone. Codex CLI was reported writing ~37 TB in 21 days
of TRACE-level SQLite logs; Claude Code debug logs have ballooned to tens
of GB. Every agent leaves logs somewhere — nobody watches all of them.

**agent-disk-burn watches all of them, in one command:**

- 🔴 **BURNING** — a hot oversized log is being written *right now*. Stop the task, cap the log.
- 🟡 **WARM** — oversized or actively-written agent logs. Worth a cap.
- 🟢 **COOL** — no oversized or hot agent logs found.

## ⚡ Install

One command, zero dependencies (Python 3.9+ standard library only):

```bash
curl -fsSL https://raw.githubusercontent.com/scorpioboyznex/agent-disk-burn/main/install.sh | bash
```

Or just grab the single file:

```bash
curl -O https://raw.githubusercontent.com/scorpioboyznex/agent-disk-burn/main/agent_disk_burn.py
python3 agent_disk_burn.py
```

No account. No upload. No telemetry. Read-only unless you pass `--apply`.

## 🧪 Usage

```bash
agent-disk-burn                    # audit all known agent log folders
agent-disk-burn --demo             # synthetic burning fixture (25 MB hot log)
agent-disk-burn --watch 60         # sample live growth for 60 seconds
agent-disk-burn --cap-mb 5         # dry-run: stale logs over 5 MB
agent-disk-burn --cap-mb 5 --apply # move them to dated trash + manifest
agent-disk-burn ~/some/folder      # audit an extra folder too
agent-disk-burn --json             # machine-readable (CI / cron gate)
```

Exit codes: `0` COOL · `2` WARM/BURNING · `1` error — cron it nightly and
get alerted before your SSD pays for a forgotten background task.

## 👀 What it looks like

```
🔥 agent-disk-burn — 2 agent log file(s), 105.0 MB on disk, 1 hot

🔴 VERDICT: BURNING
   A hot oversized log is being written right now. Stop the background task or cap the log.

⚠️  Rewrite risk: a hot Antigravity task log this size, rewritten ~1x/sec,
   costs up to 94.37 GB/hour (2.3 TB/day) of SSD writes.

Per agent:
  claude-code       80.0 MB  1 file(s), 0 hot
  antigravity       25.0 MB  1 file(s), 1 hot
```

## 🔍 What it checks

| Agent | Where it looks | The known burn |
|---|---|---|
| Antigravity | `~/.gemini/antigravity*/**/task-*.log` | full-log rewrite ~1×/sec (issue #1641) |
| Claude Code | `~/.claude/**/*.log`, `*.jsonl` | debug-log ballooning, transcript growth |
| Codex | `~/.codex/logs*.sqlite`, `*.log` | TRACE SQLite write storms |
| Cursor | `~/.config/Cursor/logs` | extension/host log growth |
| Gemini CLI | `~/.gemini/tmp` | session/tmp log growth |
| OpenCode | `~/.local/share/opencode` | session log growth |

Plus `--watch` live growth sampling (MB/hour per file) and `--cap-mb`
safe capping: stale oversized logs move to `~/.agent-disk-burn-trash/<date>/`
with a `manifest.json` — never deleted, never touching a hot log unless
you explicitly pass `--force-hot`.

## ⚖️ Honest limits

- The GB/hour figure is a **worst-case estimate** for the Antigravity
  full-rewrite pattern (hot log size × ~1 rewrite/sec), not a device-level
  measurement. Compressed filesystems and OS caching change what reaches
  the flash. Use `--watch` for observed growth.
- agent-disk-burn audits **log/state files**, not every byte an agent
  writes. COOL means "no oversized or hot agent logs found", not a
  guarantee about total SSD wear.
- Capping frees space and stops stale-log growth; for a *running* burning
  task the real fix is stopping the task and redirecting its output to a
  file you own (`cmd > /tmp/out.log 2>&1`), until the agent ships a fix.

## 🙏 Inspiration & credits

Clean-room original code, inspired by the community's December 2026
SSD-write investigations: the Antigravity issue #1641 thread, and
single-agent mitigations like
[eric-rolph/antigravity-ssd-guard](https://github.com/eric-rolph/antigravity-ssd-guard)
(MIT) and [u-ichi/agent-ssd-guard](https://github.com/u-ichi/agent-ssd-guard)
(MIT) — agent-disk-burn generalises the idea across agents with a
read-only auditor, live growth watch, and safe capping. No code copied.

## ⭐ Sister tools by Scorpio Boyz Nex

[clone-guard](https://github.com/scorpioboyznex/clone-guard) ·
[model-reclaim](https://github.com/scorpioboyznex/model-reclaim) ·
[MetaClean](https://github.com/scorpioboyznex/metaclean) ·
[freellmwatch](https://github.com/scorpioboyznex/freellmwatch)

If agent-disk-burn saved your SSD, a ⭐ helps other developers find it
before their background task does.

MIT © 2026 Scorpio Boyz Nex
