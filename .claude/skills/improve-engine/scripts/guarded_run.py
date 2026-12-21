"""Run one command under the user's usage guard (2026-10-15):

- at 80% of the 5-hour window the run is stopped safely (Ctrl-C to its whole
  process group, so the `claude -p` call in flight ends too), the guard waits
  for the window's reset and starts the same command again -- the engine's step
  cache replays every call that had finished, so nothing is paid twice;
- at 98% of the weekly window, or 10 minutes before the weekly reset, the run is
  stopped for good (the margin left is for the session that reports it);
- usage that cannot be read three times in a row stops the run: an unwatched run
  is what the rule forbids.

It runs one command and never moves on to another: the next case starts on the
user's word. Its own lines start with "[guard]"; the command's output is passed
through, so redirect both to one log and watch it.

usage: guarded_run.py [--session-stop 0.80] [--weekly-stop 0.98]
                      [--weekly-margin-min 10] [--interval 180] -- COMMAND ...
exit: the command's own exit code when it finished; 3 when the guard stopped it.
"""
import argparse
import os
import signal
import subprocess
import sys
import time
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from usage import read_usage  # noqa: E402

GUARD_STOPPED = 3


def say(msg: str) -> None:
    print(f"[guard] {datetime.now().strftime('%m-%d %H:%M:%S')} {msg}", flush=True)


def usage_or_none():
    """The usage, retried; None after three unreadable checks in a row."""
    for attempt in range(1, 4):
        try:
            u = read_usage()
        except Exception as exc:  # a CLI hiccup is one failed read, not a crash
            say(f"usage check failed: {exc!r}")
            u = None
        if u is not None:
            return u
        say(f"usage unreadable ({attempt} in a row)")
        time.sleep(20)
    return None


def reason_to_end(u, a) -> str:
    if u is None:
        return "usage could not be read three times in a row"
    weekly, weekly_reset = u["seven_day"]
    if weekly >= a.weekly_stop:
        return f"weekly usage reached {weekly:.0%} (stop at {a.weekly_stop:.0%})"
    if weekly_reset and time.time() >= weekly_reset - a.weekly_margin_min * 60:
        return "the weekly reset is less than %d minutes away" % a.weekly_margin_min
    return ""


def wait_for_session_reset(u, a) -> bool:
    """Sleep until the 5-hour window resets (+2 min); False if the end comes first."""
    session, resets = u["five_hour"]
    until = (resets or time.time() + 1800) + 120
    say(f"paused: 5-hour window at {session:.0%}; resuming after its reset at "
        f"{datetime.fromtimestamp(until - 120).strftime('%H:%M')}")
    weekly_reset = u["seven_day"][1]
    while time.time() < until:
        if weekly_reset and time.time() >= weekly_reset - a.weekly_margin_min * 60:
            return False
        time.sleep(30)
    return True


def start(cmd):
    def child_setup():
        # A background parent leaves SIGINT ignored, and a child inherits that;
        # restore it so Ctrl-C reaches Python as KeyboardInterrupt, which also
        # ends the `claude -p` subprocess it is waiting on.
        signal.signal(signal.SIGINT, signal.SIG_DFL)
    return subprocess.Popen(cmd, start_new_session=True, preexec_fn=child_setup)


def stop(proc) -> None:
    for sig, wait in ((signal.SIGINT, 90), (signal.SIGTERM, 30), (signal.SIGKILL, 10)):
        try:
            os.killpg(proc.pid, sig)
        except ProcessLookupError:
            return
        try:
            proc.wait(timeout=wait)
            say(f"run stopped ({signal.Signals(sig).name})")
            return
        except subprocess.TimeoutExpired:
            continue


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--session-stop", type=float, default=0.80)
    ap.add_argument("--weekly-stop", type=float, default=0.98)
    ap.add_argument("--weekly-margin-min", type=int, default=10)
    ap.add_argument("--interval", type=int, default=180, help="seconds between usage checks")
    ap.add_argument("cmd", nargs=argparse.REMAINDER)
    a = ap.parse_args()
    cmd = a.cmd[1:] if a.cmd[:1] == ["--"] else a.cmd
    if not cmd:
        ap.error("give the command after --")

    starts = 0
    while True:
        u = usage_or_none()
        why = reason_to_end(u, a)
        if why:
            say(f"STOP before start: {why}")
            return GUARD_STOPPED
        assert u is not None
        if u["five_hour"][0] >= a.session_stop:
            if not wait_for_session_reset(u, a):
                say("STOP: the weekly reset came while waiting for the 5-hour reset")
                return GUARD_STOPPED
            continue

        starts += 1
        say(f"start #{starts}: {' '.join(cmd)} "
            f"(5-hour {u['five_hour'][0]:.0%}, weekly {u['seven_day'][0]:.0%})")
        proc = start(cmd)
        paused = False
        while proc.poll() is None:
            for _ in range(a.interval):
                if proc.poll() is not None:
                    break
                time.sleep(1)
            if proc.poll() is not None:
                break
            u = usage_or_none()
            why = reason_to_end(u, a)
            if why:
                say(f"STOP during the run: {why}")
                stop(proc)
                return GUARD_STOPPED
            assert u is not None
            say(f"running: 5-hour {u['five_hour'][0]:.0%}, weekly {u['seven_day'][0]:.0%}")
            if u["five_hour"][0] >= a.session_stop:
                stop(proc)
                paused = True
                break
        if paused:
            if not wait_for_session_reset(u, a):
                say("STOP: the weekly reset came while waiting for the 5-hour reset")
                return GUARD_STOPPED
            continue
        say(f"exited {proc.returncode}")
        return proc.returncode


if __name__ == "__main__":
    sys.exit(main())
