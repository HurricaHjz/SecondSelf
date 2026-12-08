#!/usr/bin/env python3
"""model-ids.py: the model ids behind a research result, for its line (stdout only; writes no file).

Two readings:

  python3 -B .claude/skills/delegate/model-ids.py --run RUN [--lane LANE ...] [--record FILE]
      For each helper of a run, from the run's spawn record (the store's `spawn-records/<run>.jsonl`,
      the store being LLM_WIKI_STORE or ~/.llm-wiki as lane.py sets it), over every run of it (the
      first and each resume): the models and efforts its `lane-open` and `lane-resumed` lines
      requested, the efforts its `lane-closed` lines saw applied, the number of runs, and each close
      line's `fallback` field (lane.py `fallback_check`): the ids the result's modelUsage named, in
      order of first appearance, and whether a transparent fallback was detected. One line per
      helper, then a SUMMARY line:
        helper <lane> · model <m> · effort <e> (applied <a>) · runs <n> · ids <id, id> · fallback <verdict>
      The verdict is `yes (...)` where any run's close says detected, naming each such run; `no`
      where every run's close says not; otherwise each run's own verdict, or the one they share.
      A field the record lacks prints `not recorded`, never a guess: a close line with no `fallback`
      field reads `not recorded`, and a run with no close line (a torn line included)
      `not recorded (no lane-closed line)`.

  python3 -B .claude/skills/delegate/model-ids.py --session SID [--projects-root DIR]
      The model ids this chat's own transcript records: the first and the last assistant reply's
      model, the distinct ids in order of first use and the number of switches between replies.
      The transcript is `<projects root>/<project folder>/<SID>.jsonl`, or the one transcript whose
      name starts with SID when SID has 8 characters or more (the short id); the projects root defaults to
      `<CLAUDE_CONFIG_DIR or ~/.claude>/projects`. Sidechain records (a sub-agent's, never this
      chat's) and `<synthetic…>` records (a stop the harness wrote, no model's reply) are skipped and
      counted. One line:
        session <SID> · first <m> · last <m> · switches <n> · ids <id, id> · skipped sidechain <n>, synthetic <n> · malformed lines <n>
      Run it at the start and at the end of a research session; the result line carries both.

Transcript reading follows the vault's transcripts rule: only operational figures leave this script
(ids, counts, line numbers), never a message's text, in errors and diagnostics as in its output.

Exit 0: printed. 3 (--run): a lane named by --lane has no line in the record (its line says so).
2: a broken premise, `PROBE FAILED: <what>` on stdout and nothing else: the record or transcript
missing, unreadable or empty, no line of it parsing as JSON, no helper in the record, a session id
matching no transcript or more than one.
"""
import argparse
import glob
import json
import os
import re
import sys

NOT = "not recorded"
SAFE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")   # a run or session id: no path separator
MIN_PREFIX = 8   # the short session id: a stage folder `s-<first 8 characters>` names its session by it


def fail(what):
    print("PROBE FAILED: %s" % what)
    return 2


def store_root():
    """As lane.py's store_root: LLM_WIKI_STORE, else ~/.llm-wiki, real path."""
    given = os.environ.get("LLM_WIKI_STORE") or os.path.join(os.path.expanduser("~"), ".llm-wiki")
    return os.path.realpath(os.path.expanduser(given))


def read_jsonl(path):
    """(records, malformed line numbers) or raises OSError / ValueError naming the premise."""
    with open(path, "rb") as fh:
        raw = fh.read()
    if not raw.strip():
        raise ValueError("%s is empty" % path)
    records, bad = [], []
    for n, line in enumerate(raw.decode("utf-8", errors="replace").split("\n"), 1):
        if not line.strip():
            continue
        try:
            rec = json.loads(line)
        except ValueError:
            bad.append(n)
            continue
        if isinstance(rec, dict):
            records.append(rec)
        else:
            bad.append(n)
    if not records:
        raise ValueError("no line of %s parses as a JSON object (%d malformed)" % (path, len(bad)))
    return records, bad


def text(v):
    return str(v) if isinstance(v, (str, int, float)) and str(v) else NOT


def run_verdict(close):
    """(kind, text) for one run's close line: kind is yes, no, unknown or nr (not recorded)."""
    if close is None:
        return "nr", "%s (no lane-closed line)" % NOT
    if "fallback" not in close:
        return "nr", NOT
    fb = close["fallback"]
    if not isinstance(fb, dict):
        return "nr", "%s (field unreadable)" % NOT
    detected = fb.get("detected")
    if detected is True:
        return "yes", "expected %s, the result names %s" % (
            text(fb.get("expected")), ", ".join(str(m) for m in fb.get("non_helper") or []) or NOT)
    if detected is False:
        return "no", "no"
    if detected is None and "detected" in fb:
        return "unknown", "unknown (%s)" % text(fb.get("reason"))
    return "nr", "%s (field unreadable)" % NOT


def runs_of(events):
    """A helper's runs in record order: each start (lane-open, lane-resumed) opens one, each
    lane-closed closes the open one; a close with no open run is a run of its own (lane.py counts
    every lane-closed line as a pass), and a start whose run never closed keeps no close."""
    runs = []
    for rec in events:
        if rec.get("event") in ("lane-open", "lane-resumed"):
            runs.append({"start": rec, "close": None})
        elif runs and runs[-1]["start"] is not None and runs[-1]["close"] is None:
            runs[-1]["close"] = rec
        else:
            runs.append({"start": None, "close": rec})
    return runs


def first_seen(values):
    out = []
    for v in values:
        if isinstance(v, (str, int, float)) and str(v) and str(v) not in out:
            out.append(str(v))
    return ", ".join(out) or NOT


def helper_line(lane, runs):
    """(line, any run detected a fallback, any run's verdict not recorded)."""
    starts = [r["start"] for r in runs if r["start"]]
    closes = [r["close"] for r in runs if r["close"]]
    applied = [a for c in closes if isinstance(c.get("effort_applied"), list) for a in c["effort_applied"]]
    ids = [m for c in closes if isinstance(c.get("fallback"), dict) and isinstance(c["fallback"].get("models"), list)
           for m in c["fallback"]["models"]]
    verdicts = [run_verdict(r["close"]) for r in runs]
    kinds = [k for k, _ in verdicts]
    many = len(runs) > 1
    if "yes" in kinds:
        fb = "yes (%s)" % "; ".join(("run %d: " % (i + 1) if many else "") + v
                                    for i, (k, v) in enumerate(verdicts) if k == "yes")
    elif all(k == "no" for k in kinds):
        fb = "no"
    elif len(set(v for _, v in verdicts)) == 1:
        fb = verdicts[0][1]
    else:
        fb = "; ".join("run %d: %s" % (i + 1, v) for i, (_, v) in enumerate(verdicts))
    line = "helper %s · model %s · effort %s (applied %s) · runs %d · ids %s · fallback %s" % (
        lane, first_seen(s.get("model") for s in starts), first_seen(s.get("effort") for s in starts),
        first_seen(applied), len(runs), first_seen(ids), fb)
    return line, "yes" in kinds, "nr" in kinds


def run_reading(args):
    if not SAFE_ID.match(args.run):
        return fail("run id %r is not a plain id" % args.run)
    path = args.record or os.path.join(store_root(), "spawn-records", "%s.jsonl" % args.run)
    try:
        records, bad = read_jsonl(path)
    except (OSError, ValueError) as exc:
        return fail("run record unreadable: %s" % exc)
    lanes, events = [], {}
    for rec in records:
        if rec.get("run") not in (None, args.run):
            continue
        lane, event = rec.get("lane"), rec.get("event")
        if not isinstance(lane, str) or not lane or event not in ("lane-open", "lane-resumed", "lane-closed"):
            continue
        if lane not in lanes:
            lanes.append(lane)
        events.setdefault(lane, []).append(rec)
    if not lanes:
        return fail("no helper line (lane-open, lane-resumed or lane-closed) for run %s in %s" % (args.run, path))
    wanted = args.lane or lanes
    missing, flagged, unrecorded = 0, 0, 0
    for lane in wanted:
        if lane not in lanes:
            print("helper %s · no line in this run's record" % lane)
            missing += 1
            continue
        line, yes, nr = helper_line(lane, runs_of(events[lane]))
        flagged += yes
        unrecorded += nr
        print(line)
    print("SUMMARY run %s · helpers %d · fallback detected %d · fallback not recorded %d · malformed record lines %d%s"
          % (args.run, len(wanted) - missing, flagged, unrecorded, len(bad),
             " · lanes absent %d" % missing if missing else ""))
    return 3 if missing else 0


def session_reading(args):
    if not SAFE_ID.match(args.session):
        return fail("session id %r is not a plain id" % args.session)
    root = args.projects_root or os.path.join(
        os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude"), "projects")
    if not os.path.isdir(root):
        return fail("projects root %s is not a folder" % root)
    base = os.path.join(glob.escape(root), "*", glob.escape(args.session))
    hits = sorted(glob.glob(base + ".jsonl"))
    if not hits and len(args.session) >= MIN_PREFIX:
        hits = sorted(glob.glob(base + "*.jsonl"))
    if len(hits) != 1:
        return fail("%d transcripts named %s.jsonl%s under %s (one expected)" % (
            len(hits), args.session, " or by that prefix" if len(args.session) >= MIN_PREFIX else "", root))
    try:
        records, bad = read_jsonl(hits[0])
    except (OSError, ValueError) as exc:
        return fail("transcript unreadable: %s" % exc)
    ids, seq, side, synth = [], [], 0, 0
    for rec in records:
        msg = rec.get("message")
        if rec.get("type") != "assistant" or not isinstance(msg, dict):
            continue
        model = msg.get("model")
        if not isinstance(model, str) or not model:
            continue
        if rec.get("isSidechain"):
            side += 1
            continue
        if model.startswith("<synthetic"):
            synth += 1
            continue
        if not seq or seq[-1] != model:
            seq.append(model)
        if model not in ids:
            ids.append(model)
    first, last = (seq[0], seq[-1]) if seq else (NOT, NOT)
    print("session %s · first %s · last %s · switches %d · ids %s · skipped sidechain %d, synthetic %d · malformed lines %d"
          % (args.session, first, last, max(len(seq) - 1, 0), ", ".join(ids) or NOT, side, synth, len(bad)))
    return 0


def main():
    ap = argparse.ArgumentParser(description="Model ids for a research result's line (stdout only).")
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--run")
    mode.add_argument("--session")
    ap.add_argument("--lane", action="append")
    ap.add_argument("--record", help="the run record file, in place of the store's (tests)")
    ap.add_argument("--projects-root")
    args = ap.parse_args()
    if args.session and (args.lane or args.record):
        return fail("--lane and --record go with --run")
    if args.run and args.projects_root:
        return fail("--projects-root goes with --session")
    return run_reading(args) if args.run else session_reading(args)


if __name__ == "__main__":
    sys.exit(main())
