#!/usr/bin/env python3
"""handsoff-gate.py — PreToolUse hook: the hands-off hard band, enforced at the tool layer.

Registered for every tool, behind a shell check in .claude/settings.json: with AIMYTH_HANDSOFF not 1,
AIMYTH_STATE_DIR unset and no `armed-*` marker in ~/.aimyth/handoffs, the command exits before Python
starts. Past that check an unarmed session is silent and costs one interpreter start (another
session's marker lets it through); armed it is what stands between a runaway item and the compaction the hands-off design exists to avoid
(hands-off-mode-design.md, D1 and §Context bands).

ARMED when AIMYTH_HANDSOFF=1 is in the environment (the successor starter and the pre-flight start
command set it) OR the state directory holds the marker file `armed-<session_id>`, so a
session already running can be armed, and disarmed, by one file. Unarmed: exit 0, no stdout, no
stderr.

ARMED, the context is measured with context-watermark.py's measure() (imported: one implementation
of the figure) and read against the same bands():
  - at or above the THIRD band (90 % by default, the hard band): every tool call is denied except a
    Bash command whose text contains one of `handsoff.py handoff`, `handsoff.py successor`,
    `handsoff.py boundary`, `handsoff.py ledger` — the four that write the hand-off, hand over to a
    successor, close the boundary and append to the findings ledger. The reason names the figure,
    the band, those four commands and the lead's two choices below. A configuration with only two
    edges has no hard band: the hook says so on stderr and enforces the read bound alone.
  - at the hard band, ANY ARMED LEAD may also, by judgement, stop its own background tasks
    (TaskStop) or close the run (a Bash command containing `handsoff.py close`): the owner's
    decision of 4 November 2026 — a lead hands over by default and may instead stop its own
    background tasks or close the run by judgement, recording why. The gate cannot see the
    judgement or the reason; it lets the two calls through and the reason is the lead's to record
    as a decision line on the run record, so a Bash command running `handsoff.py decision` (that
    subcommand exactly: `decisions-read`, which prints the decisions file, and `decisions-ack`
    stay denied) also passes at this height, in silence like the four close-out commands, since it
    writes its own record line. No run record is read and nothing is imported for this, so a
    missing, torn or unreadable record cannot change the answer; the call costs what any
    hard-band call does. An allowance of TaskStop or the close is silence, one stderr note and one
    events.log line (`allow-hard-band`). (This
    replaced the allowance of 30 October 2026 for the run's last lead alone, and its read of the
    run record through the delegate skill's handsoff.py.)
  - at or above the SECOND band (80 %): a Read with no `limit`, or a limit above READ_CAP, is
    denied — at that height one unbounded read can cross the remaining headroom in a single call
    (C1 F3 on the design page; the 369k single-call jump on record). A bounded Read passes
    untouched, and below the second band a Read is never touched.
  - below both edges: silent.
An allow is SILENCE, never a permissionDecision of "allow": an explicit allow would also skip the
permission prompt the owner still wants for everything this hook has no opinion about.

The deny is advisory in one respect worth stating: it matches the four commands, the close and
the decision line as substrings of the Bash text (the decision line as a whole subcommand name),
so a command that carries one alongside other work is allowed (for the close, with its stderr
note and events.log line). The gate is a brake
on a runaway loop, not a sandbox; the head composes the close-out commands itself.

Premise failures — an unreadable payload, no transcript (a fresh session), no usage record, the
watermark module missing, an unusable session id for the marker — ALLOW, with one line on stderr.
Fail-open is the safe direction here: a broken premise must never block an attended session, and
the watermark line, `handsoff.py gate` and the head's own rule each still carry the band.
The hard band's two choices are granted only on a figure read at or above the third edge: a call
whose band cannot be read takes the premise failure's path above (silence and its stderr line),
never the allowance, and writes no `allow-hard-band` line.

Every deny appends one tab-separated line — timestamp, session, handsoff-gate, deny, tool, context
— to the state directory's `events.log`, the file and shape precompact-checkpoint.py already
writes, so one series carries compactions, session starts and denials; a hard-band allowance of
TaskStop or the close appends the same line with the action `allow-hard-band`. A failed append is
a stderr line, never a downgraded deny and never a withdrawn allowance.

Knobs (env):
  AIMYTH_HANDSOFF     "1" arms this session
  AIMYTH_STATE_DIR    marker and events.log root (default ~/.aimyth/handoffs, the hand-off
                      documents' own directory: the real path, of which ~/.llm-wiki is a symlink)
  AIMYTH_READ_CAP     lines a Read may ask for above the second band (default 400)
  (context-watermark.py's own knobs — AIMYTH_CONTEXT_WINDOW, AIMYTH_BANDS, AIMYTH_PROJECTS_DIR —
  decide the figure and the edges.)

Never blocks by exit code: every path exits 0 and the decision travels in the JSON on stdout, which
is what the registration line (`... || true`) preserves.
"""
import sys
sys.dont_write_bytecode = True   # the watermark import below must never leave bytecode beside the hooks
import importlib.util
import json
import os
import re
import time

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_READ_CAP = 400   # lines; set by judgement, unmeasured (critic C1's amendment, 2026-09-05)
HARD_EDGES = 3           # the hard band is the third edge; two edges are the attended shape
ALLOWED = ("handsoff.py handoff", "handsoff.py successor",
           "handsoff.py boundary", "handsoff.py ledger")
# Any armed lead may also run these at the hard band, by judgement in place of the hand-over (the
# owner's decision of 2026-11-04): TaskStop, the delegate skill's name for the tool that stops a
# background task, and the run's close, which no other subcommand's name starts with.
STOP_TOOLS = ("TaskStop",)
CLOSE_COMMAND = "handsoff.py close"
JUDGEMENT = ("By judgement a lead may instead stop its own background tasks with TaskStop or close "
             "the run with handsoff.py close, recording why in a decision line on the run record: "
             "handsoff.py decision --run <run> --phase <item> --what <why> --grant <grant>.")
# Where the lead records why, so it passes at the hard band too: the `decision` subcommand as a
# whole name, never `decisions-read` (which prints the decisions file) or `decisions-ack`.
DECISION_RE = re.compile(r"handsoff\.py decision(?![\w-])")
SID_RE = re.compile(r"[A-Za-z0-9._-]{1,128}")   # a marker file name is built from this, or not at all


def note(msg):
    sys.stderr.write("[handsoff-gate] %s\n" % msg)


def state_dir():
    return os.path.expanduser(os.environ.get("AIMYTH_STATE_DIR")
                              or os.path.join("~", ".aimyth", "handoffs"))


def read_cap():
    raw = os.environ.get("AIMYTH_READ_CAP")
    if not raw:
        return DEFAULT_READ_CAP
    try:
        v = int(raw)
    except ValueError:
        v = 0
    if v <= 0:
        note("AIMYTH_READ_CAP=%r invalid; using %d" % (raw, DEFAULT_READ_CAP))
        return DEFAULT_READ_CAP
    return v


def armed(sid):
    """Environment first (it needs no disk), then the marker file. A session id that is not a plain
    token cannot name a marker file: say so, and treat the session as unarmed by marker."""
    if os.environ.get("AIMYTH_HANDSOFF") == "1":
        return True
    if not sid:
        return False
    if not SID_RE.fullmatch(sid):
        note("session id %r is not a plain token: marker arming skipped" % sid)
        return False
    return os.path.isfile(os.path.join(state_dir(), "armed-" + sid))


def watermark():
    spec = importlib.util.spec_from_file_location(
        "context_watermark", os.path.join(HERE, "context-watermark.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def field(v):
    return str(v).replace("\t", " ").replace("\n", " ") or "unknown"


def log_event(sid, action, tool, ctx):
    """One events.log line: the deny's, or a hard-band allowance's (`allow-hard-band`)."""
    d = state_dir()
    p = os.path.join(d, "events.log")
    try:
        os.makedirs(d, exist_ok=True)
        with open(p, "a", encoding="utf-8") as f:
            f.write("%s\t%s\thandsoff-gate\t%s\t%s\t%d\n"
                    % (time.strftime("%Y-%m-%dT%H:%M:%S%z"), field(sid), action, field(tool), ctx))
    except OSError as e:
        note("events.log append failed at %s: %s" % (p, e))


def log_deny(sid, tool, ctx):
    log_event(sid, "deny", tool, ctx)


def deny(reason):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse", "permissionDecision": "deny",
        "permissionDecisionReason": reason}}))


def read_limit(ti):
    """(bounded, shown) for a Read's `limit`. A missing, non-integer or non-positive limit is not
    bounded: above the second band a caller says how much it is reading, or it does not read."""
    v = ti.get("limit")
    cap = read_cap()
    if isinstance(v, bool) or not isinstance(v, (int, str)):
        return False, "no limit" if v is None else "limit %r" % (v,)
    if isinstance(v, str):
        if not v.strip().isdigit():
            return False, "limit %r" % (v,)
        v = int(v.strip())
    if v <= 0 or v > cap:
        return False, "limit %d" % v
    return True, "limit %d" % v


def main():
    raw = sys.stdin.read()
    try:
        ev = json.loads(raw) if raw.strip() else None
    except ValueError:
        ev = None
    if not isinstance(ev, dict):
        note("premise failure: unreadable payload (%d bytes); allowing the call" % len(raw))
        return
    name = ev.get("hook_event_name")
    if name is not None and name != "PreToolUse":
        note("ignoring event %s (registered for PreToolUse only)" % name)
        return
    sid = ev.get("session_id") or ""
    if not armed(sid):
        return
    tool = field(ev.get("tool_name"))
    ti = ev.get("tool_input")
    if not isinstance(ti, dict):
        ti = {}
    try:
        mod = watermark()
    except Exception as e:
        note("premise failure: watermark module unavailable (%s: %s); allowing %s"
             % (type(e).__name__, e, tool))
        return
    m = mod.measure(ev.get("transcript_path"))
    ctx = m.get("context")
    if ctx is None:
        note("premise failure: %s; allowing %s" % (m.get("reason", "unknown"), tool))
        return
    w, b = mod.window(), mod.bands()
    idx = mod.band(ctx, w, b)
    figure = "context %s tokens (%d %% of %s)" % (
        format(ctx, ","), mod.percent(ctx, w), mod.fmt_window(w))
    if len(b) < HARD_EDGES:
        note("bands %s carry no third edge: the hard band is not enforced (read bound only)"
             % ",".join(str(e) for e in b))
    elif idx >= HARD_EDGES:
        cmd = ti.get("command") if tool == "Bash" else None
        if isinstance(cmd, str) and (any(a in cmd for a in ALLOWED) or DECISION_RE.search(cmd)):
            return
        asked = ("TaskStop" if tool in STOP_TOOLS else CLOSE_COMMAND
                 if isinstance(cmd, str) and CLOSE_COMMAND in cmd else None)
        if asked is not None:
            note("hard band: %s allowed as the lead's choice by judgement in place of the hand-over "
                 "(%s; the owner's decision of 2026-11-04); record why with handsoff.py decision"
                 % (asked, figure))
            log_event(sid, "allow-hard-band", tool, ctx)
            return
        deny("hands-off hard band: %s, at or above the %d %% edge. Every tool call is denied except "
             "the close-out: %s. Hand over by default: write the hand-off now and end the session. "
             "%s" % (figure, b[HARD_EDGES - 1], ", ".join(ALLOWED), JUDGEMENT))
        log_deny(sid, tool, ctx)
        return
    if len(b) >= 2 and idx >= 2 and tool == "Read":
        bounded, shown = read_limit(ti)
        if not bounded:
            deny("bounded reads only above %d %% under hands-off: pass limit ≤ %d (this Read: %s; "
                 "%s). One unbounded read can cross the remaining headroom in a single call."
                 % (b[1], read_cap(), shown, figure))
            log_deny(sid, tool, ctx)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:   # fail-open: a broken guard must never block a session
        sys.stderr.write("[handsoff-gate] %s: %s\n" % (type(e).__name__, e))
    sys.exit(0)
