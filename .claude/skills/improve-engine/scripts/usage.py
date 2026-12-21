"""Print the Claude subscription's current usage: the 5-hour window and the
weekly window, each with its utilization and reset time.

It asks the `claude` CLI for one tiny haiku reply and reads the
rate_limit_event its stream-json output carries. The call runs in a temporary
directory, never in the repo: a `claude -p` started in the repo loads CLAUDE.md
as project context.

usage: usage.py [--json]
exit 0 with the windows printed; exit 2 when the CLI gave no usage event.
"""
import json
import subprocess
import sys
import tempfile
from datetime import datetime


def read_usage(timeout: int = 180):
    """{"five_hour": (utilization, resets_at_epoch), "seven_day": (...)} or None."""
    proc = subprocess.run(
        ["claude", "-p", "--model", "haiku", "--output-format", "stream-json", "--verbose",
         "--tools", "", "--strict-mcp-config", "--max-turns", "1"],
        input="Reply with ok.", capture_output=True, text=True, cwd=tempfile.gettempdir(), timeout=timeout)
    for line in proc.stdout.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get("type") != "rate_limit_event":
            continue
        windows = (event.get("rate_limit_info") or {}).get("unifiedWindows") or {}
        out = {}
        for name in ("five_hour", "seven_day"):
            w = windows.get(name) or {}
            if w.get("utilization") is None:
                return None
            out[name] = (float(w["utilization"]), w.get("resetsAt"))
        return out
    return None


def main() -> int:
    usage = read_usage()
    if usage is None:
        print("no usage event from the claude CLI", file=sys.stderr)
        return 2
    if "--json" in sys.argv[1:]:
        print(json.dumps(usage))
        return 0
    for label, name in (("5-hour window", "five_hour"), ("weekly window", "seven_day")):
        util, resets = usage[name]
        when = datetime.fromtimestamp(resets).strftime("%a %Y-%m-%d %H:%M") if resets else "unknown"
        print(f"{label}: {util:.0%} used, resets {when}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
