#!/usr/bin/env python3
"""agent-disk-burn — is your AI coding agent burning your SSD?

Audits the log/state files AI coding agents leave on disk (Antigravity,
Claude Code, Codex, Cursor, Gemini CLI, OpenCode), flags hot oversized
logs, estimates worst-case write amplification, watches live growth,
and safely caps stale logs. Read-only by default; nothing is moved or
truncated without --apply. Zero dependencies, Python 3.9+ stdlib only.
"""
import argparse, json, os, shutil, sys, tempfile, time
from pathlib import Path

VERSION = "1.0.0"
HOT_SECONDS = 120          # modified within 2 min = something is writing now
WARM_MB = 50               # per-file warm threshold
BURN_MB = 5                # hot file at/above this = burning risk

# (agent, [candidate roots relative to home], [name globs considered logs])
AGENTS = [
    ("antigravity", [".gemini/antigravity-cli", ".gemini/antigravity"],
     ["task-*.log", "*.log"]),
    ("claude-code", [".claude"], ["*.log", "*.jsonl"]),
    ("codex", [".codex"], ["*.log", "logs*.sqlite", "*.jsonl"]),
    ("cursor", [".config/Cursor/logs", "Library/Application Support/Cursor/logs"],
     ["*.log"]),
    ("gemini-cli", [".gemini/tmp"], ["*.log", "*.json"]),
    ("opencode", [".local/share/opencode"], ["*.log"]),
]
SKIP_DIRS = {"node_modules", ".git", "Cache", "cache", "CachedData"}


def human(n):
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or unit == "TB":
            return f"{n:.1f} {unit}" if unit != "B" else f"{int(n)} B"
        n /= 1024.0


def collect(home, extra_paths=()):
    """Return list of log-file records under known agent roots + extras."""
    now = time.time()
    records = []
    roots = []
    for agent, rels, globs in AGENTS:
        for rel in rels:
            roots.append((agent, Path(home) / rel, globs))
    for p in extra_paths:
        roots.append(("custom", Path(p).expanduser(), ["*.log", "*.jsonl", "*.sqlite"]))
    seen = set()
    for agent, root, globs in roots:
        if not root.exists():
            continue
        candidates = [root] if root.is_file() else None
        if candidates is None:
            candidates = []
            for dirpath, dirnames, filenames in os.walk(root):
                dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
                for fn in filenames:
                    if any(Path(fn).match(g) for g in globs):
                        candidates.append(Path(dirpath) / fn)
        for path in candidates:
            try:
                rp = str(path.resolve())
                if rp in seen:
                    continue
                seen.add(rp)
                st = path.stat()
            except OSError:
                continue
            age = now - st.st_mtime
            records.append({
                "agent": agent, "path": str(path), "bytes": st.st_size,
                "age_seconds": round(age), "hot": age <= HOT_SECONDS,
                # Antigravity-pattern worst case: full-file rewrite ~1x/sec.
                "rewrite_gb_per_hour": round(st.st_size * 3600 / 1e9, 2)
                if (agent == "antigravity" and age <= HOT_SECONDS) else 0.0,
            })
    records.sort(key=lambda r: -r["bytes"])
    return records


def verdict(records):
    hot_big = [r for r in records if r["hot"] and r["bytes"] >= BURN_MB * 1024**2]
    warm = [r for r in records if r["bytes"] >= WARM_MB * 1024**2]
    if hot_big:
        return "BURNING"
    if warm or any(r["hot"] for r in records):
        return "WARM"
    return "COOL"


def summarize(records):
    by_agent = {}
    for r in records:
        a = by_agent.setdefault(r["agent"], {"files": 0, "bytes": 0, "hot": 0})
        a["files"] += 1; a["bytes"] += r["bytes"]; a["hot"] += int(r["hot"])
    return {
        "verdict": verdict(records),
        "total_files": len(records),
        "total_bytes": sum(r["bytes"] for r in records),
        "hot_files": sum(1 for r in records if r["hot"]),
        "worst_rewrite_gb_per_hour": max(
            (r["rewrite_gb_per_hour"] for r in records), default=0.0),
        "by_agent": by_agent,
        "largest": records[:15],
    }


def watch(home, extra, seconds):
    before = {r["path"]: r["bytes"] for r in collect(home, extra)}
    time.sleep(max(1, seconds))
    after = collect(home, extra)
    grown = []
    for r in after:
        delta = r["bytes"] - before.get(r["path"], 0)
        if delta > 0:
            grown.append({"path": r["path"], "agent": r["agent"],
                          "grew_bytes": delta,
                          "mb_per_hour": round(delta / seconds * 3600 / 1e6, 2)})
    grown.sort(key=lambda g: -g["grew_bytes"])
    return {"watched_seconds": seconds, "growing": grown,
            "total_mb_per_hour": round(sum(g["mb_per_hour"] for g in grown), 2)}


def cap(records, cap_mb, apply, force_hot, trash_root):
    """Plan (and optionally do) moving stale oversized logs to dated trash."""
    limit = cap_mb * 1024**2
    plan, skipped_hot = [], []
    for r in records:
        if r["bytes"] <= limit:
            continue
        if r["hot"] and not force_hot:
            skipped_hot.append(r["path"]); continue
        plan.append(r)
    moved = []
    if apply and plan:
        dest_dir = Path(trash_root) / time.strftime("%Y-%m-%d")
        dest_dir.mkdir(parents=True, exist_ok=True)
        manifest = []
        for r in plan:
            src = Path(r["path"])
            dest = dest_dir / (r["agent"] + "-" + src.name)
            i = 1
            while dest.exists():
                dest = dest_dir / f"{r['agent']}-{i}-{src.name}"; i += 1
            try:
                shutil.move(str(src), str(dest))
                moved.append({"from": str(src), "to": str(dest), "bytes": r["bytes"]})
                manifest.append(moved[-1])
            except OSError as e:
                moved.append({"from": str(src), "error": str(e)})
        (dest_dir / "manifest.json").write_text(json.dumps(manifest, indent=2))
    return {"cap_mb": cap_mb, "apply": apply,
            "candidates": [{"path": r["path"], "bytes": r["bytes"]} for r in plan],
            "skipped_hot": skipped_hot, "moved": moved,
            "reclaimable_bytes": sum(r["bytes"] for r in plan)}


def demo_home():
    """Synthetic home with an Antigravity-shaped hot 25 MB task log."""
    home = Path(tempfile.mkdtemp(prefix="agent-disk-burn-demo-"))
    task = (home / ".gemini/antigravity-cli/brain/demo/.system_generated"
            / "tasks/task-1.log")
    task.parent.mkdir(parents=True)
    task.write_bytes(b"dev server output line\n" * (25 * 1024 * 1024 // 23))
    old = home / ".claude/debug/old.log"
    old.parent.mkdir(parents=True)
    old.write_bytes(b"x" * (80 * 1024 * 1024))
    stale = time.time() - 86400
    os.utime(old, (stale, stale))
    return home


def render(s, watch_result=None, cap_result=None):
    icon = {"COOL": "🟢", "WARM": "🟡", "BURNING": "🔴"}[s["verdict"]]
    lines = [f"🔥 agent-disk-burn — {s['total_files']} agent log file(s), "
             f"{human(s['total_bytes'])} on disk, {s['hot_files']} hot",
             "", f"{icon} VERDICT: {s['verdict']}"]
    if s["verdict"] == "BURNING":
        lines.append("   A hot oversized log is being written right now. "
                     "Stop the background task or cap the log.")
    elif s["verdict"] == "WARM":
        lines.append("   Oversized or actively-written agent logs found. Worth a cap.")
    else:
        lines.append("   No oversized or hot agent logs found.")
    if s["worst_rewrite_gb_per_hour"]:
        gb = s["worst_rewrite_gb_per_hour"]
        lines += ["", f"⚠️  Rewrite risk: a hot Antigravity task log this size, "
                      f"rewritten ~1x/sec, costs up to {gb} GB/hour "
                      f"({gb * 24 / 1000:.1f} TB/day) of SSD writes."]
    if s["by_agent"]:
        lines += ["", "Per agent:"]
        for agent, a in sorted(s["by_agent"].items(), key=lambda kv: -kv[1]["bytes"]):
            lines.append(f"  {agent:<14} {human(a['bytes']):>10}  "
                         f"{a['files']} file(s), {a['hot']} hot")
    if s["largest"]:
        lines += ["", "Largest logs:"]
        for r in s["largest"][:10]:
            lines.append(f"  {'🔥' if r['hot'] else '  '} {human(r['bytes']):>10}  "
                         f"[{r['agent']}] {r['path']}")
    if watch_result:
        lines += ["", f"Watch ({watch_result['watched_seconds']}s): "
                      f"{watch_result['total_mb_per_hour']} MB/hour growth"]
        for g in watch_result["growing"][:5]:
            lines.append(f"  +{human(g['grew_bytes'])}  [{g['agent']}] {g['path']}")
    if cap_result:
        verb = "Moved" if cap_result["apply"] else "Would move (dry-run, add --apply)"
        lines += ["", f"Cap {cap_result['cap_mb']} MB: {verb} "
                      f"{len(cap_result['candidates'])} file(s), "
                      f"{human(cap_result['reclaimable_bytes'])} reclaimable"]
        for c in cap_result["candidates"]:
            lines.append(f"  {human(c['bytes']):>10}  {c['path']}")
        for p in cap_result["skipped_hot"]:
            lines.append(f"  🔥 skipped (hot, stop the task first): {p}")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="agent-disk-burn", description=__doc__)
    ap.add_argument("paths", nargs="*", help="extra folders/files to audit")
    ap.add_argument("--home", default=str(Path.home()), help="home dir to audit")
    ap.add_argument("--demo", action="store_true", help="synthetic burning fixture")
    ap.add_argument("--watch", type=int, metavar="SECONDS",
                    help="sample growth for N seconds")
    ap.add_argument("--cap-mb", type=float, metavar="MB",
                    help="plan moving stale logs bigger than MB to dated trash")
    ap.add_argument("--apply", action="store_true", help="actually move capped logs")
    ap.add_argument("--force-hot", action="store_true",
                    help="also cap hot logs (stop the task first!)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--version", action="version", version=VERSION)
    args = ap.parse_args(argv)
    home = demo_home() if args.demo else Path(args.home)
    records = collect(home, args.paths)
    summary = summarize(records)
    watch_result = watch(home, args.paths, args.watch) if args.watch else None
    cap_result = None
    if args.cap_mb:
        trash = Path.home() / ".agent-disk-burn-trash"
        cap_result = cap(records, args.cap_mb, args.apply, args.force_hot, trash)
    if args.json:
        print(json.dumps({"summary": summary, "watch": watch_result,
                          "cap": cap_result}, indent=2))
    else:
        print(render(summary, watch_result, cap_result))
    return 0 if summary["verdict"] == "COOL" else 2


if __name__ == "__main__":
    sys.exit(main())
