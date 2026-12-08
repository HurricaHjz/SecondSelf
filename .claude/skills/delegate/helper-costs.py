#!/usr/bin/env python3
"""helper-costs.py: the measured cost and time of each kind of helper, read from the run records.

Read only: it opens the records for reading and prints; it creates, changes, moves and deletes no file.

    python3 helper-costs.py --since 2026-11-24 [--until 2026-11-28] [--records DIR] [--glob PATTERN ...]
                            [--all-files]

A helper's passes are its `lane-open` and each `lane-resumed` of the same lane id, each ended by a
`lane-closed`. Every line is folded with json.loads; nothing is counted by a pattern over the text.

Cost of a pass. A Claude helper's `total_cost_usd` is a running total of its session: each later
close of a resumed session repeats the earlier passes' cost (the weekly waste reader's note on
priced spend, which dates the change to 19 September 2026). So a pass costs its close's total less
the previous priced close of the same lane and session, and a session's first close costs its whole
total. Where that cannot be read the pass is skipped and the reason printed, never guessed: no cost
recorded; a session total that falls (it then reads as neither running totals nor per-pass costs,
so every pass of that session is skipped); a rise that spans an earlier unpriced pass; a malformed
line lying between the close and the session's previous line, which could have been one of its
closes. Before 19 September a resumed pass recorded its own cost, so a window starting earlier is
refused rather than misread.

Time of a pass: from its `lane-open` or `lane-resumed` line to its `lane-closed` line, matched by
`pass_id` (a line without one: the lane's latest unmatched start). A pass is in the window when its
close falls in [since, until), UTC.

Kind of a pass: class, model, effort and work kind. A resumed pass carries its own effort where the
resume recorded one (a resume may raise it); its model and work kind are its lane-open's.

Exit 0 with the figures; exit 2 with `PROBE FAILED: <what>` when the premise fails (no record
directory, no file matched, a file unreadable, an unparseable or too early date, or no
`lane-closed` line in any file read, which would make every zero meaningless).
"""
import argparse
import datetime
import glob
import json
import math
import os
import statistics
import sys

# From this date a close's total_cost_usd is the session's running total (weekly-waste.py, the
# priced-spend note: "From 19 September 2026 the records show a running total of the helper's session").
RUNNING_FROM = datetime.datetime(2026, 9, 19, tzinfo=datetime.timezone.utc)
LANE_EVENTS = ("lane-open", "lane-resumed", "lane-closed")
SIDE_FILES = "-unplaced-reads.jsonl"     # the read-placement side files beside a record: no lane events


def fail(what):
    print("PROBE FAILED: %s" % what)
    sys.exit(2)


def store_records():
    """The run store's record directory, derived as lane.py derives it (store_root)."""
    given = os.environ.get("LLM_WIKI_STORE") or os.path.join(os.path.expanduser("~"), ".llm-wiki")
    return os.path.join(os.path.realpath(os.path.expanduser(given)), "spawn-records")


def day(text, flag):
    try:
        return datetime.datetime.strptime(text, "%Y-%m-%d").replace(tzinfo=datetime.timezone.utc)
    except (TypeError, ValueError):
        fail("%s %r is not a date in the form YYYY-MM-DD" % (flag, text))


def stamp(value):
    if not isinstance(value, str):
        return None
    for form in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%S.%f%z"):
        try:
            return datetime.datetime.strptime(value, form)
        except ValueError:
            continue
    return None


def price(value):
    """A recorded cost as a float, or None where none is recorded or it is not a usable number."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    if not math.isfinite(value) or value < 0:
        return None
    return float(value)


def read_rows(path):
    """(rows, malformed): each line parsed with json.loads; a line that does not parse, or parses to
    something other than an object, is malformed and named by its line number. Blank lines are skipped."""
    rows, malformed = [], []
    try:
        handle = open(path, "rb")
    except OSError as exc:
        fail("cannot read %s: %s" % (path, exc))
    with handle:
        for n, raw in enumerate(handle, 1):
            if not raw.strip():
                continue
            try:
                obj = json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError, ValueError) as exc:
                malformed.append((n, "does not parse as JSON (%s)" % str(exc).split(":")[0]))
                continue
            if not isinstance(obj, dict):
                malformed.append((n, "parses to a %s, not an object" % type(obj).__name__))
                continue
            rows.append((n, obj))
    return rows, malformed


def passes_of(path, rows, malformed):
    """(passes, skipped, unclosed, closes) of one record. A pass is a dict; a skip is (line, lane, why)."""
    bad_lines = [n for n, _ in malformed]
    opens, starts, pending = {}, {}, {}
    sessions = {}            # (lane, session) -> {"cost", "line", "gap", "fell", "passes"}
    passes, skipped, closes = [], [], 0
    for n, row in rows:
        event = row.get("event")
        if event not in LANE_EVENTS:
            continue
        lane = row.get("lane")
        if not isinstance(lane, str) or not lane.strip():
            skipped.append((n, "?", "a %s line names no lane id" % event, None))
            continue
        sid = row.get("session_id")
        if event in ("lane-open", "lane-resumed"):
            if event == "lane-open":
                opens[lane] = row
            start = (n, row)
            if row.get("pass_id"):
                starts[row["pass_id"]] = start
            else:
                pending[lane] = start
            if isinstance(sid, str) and sid and (lane, sid) not in sessions:
                sessions[(lane, sid)] = {"cost": None, "line": n, "gap": False, "fell": None, "passes": []}
            continue
        closes += 1
        ts = stamp(row.get("ts"))
        pid = row.get("pass_id")
        start = starts.pop(pid, None) if pid else pending.pop(lane, None)
        if ts is None:
            skipped.append((n, lane, "its close time %r does not parse" % (row.get("ts"),), None))
            continue
        if not isinstance(sid, str) or not sid:
            skipped.append((n, lane, "its close names no session, so its share of a running total "
                                     "cannot be read", ts))
            continue
        sess = sessions.setdefault((lane, sid), {"cost": None, "line": n, "gap": False, "fell": None,
                                                 "passes": []})
        cost = price(row.get("total_cost_usd"))
        if cost is None:
            why = ("no cost recorded (total_cost_usd %s, exit %s)"
                   % (json.dumps(row.get("total_cost_usd")), row.get("exit_class")))
            skipped.append((n, lane, why, ts))
            sess["gap"] = True      # the next priced close of the session includes this pass's spend
            sess["line"] = n
            continue
        base = sess["cost"] or 0.0
        if sess["cost"] is not None and cost < sess["cost"] and sess["fell"] is None:
            sess["fell"] = "its session's total falls from $%.2f to $%.2f at line %d" % (sess["cost"], cost, n)
        why = None
        if sess["fell"]:
            why = sess["fell"] + ", so the session reads as neither running totals nor per-pass costs"
        elif sess["gap"]:
            why = "its rise spans an earlier pass of the session that recorded no cost"
        elif any(sess["line"] < b < n for b in bad_lines):
            why = ("a malformed line lies between it and its session's line %d, and could have been "
                   "one of the session's closes" % sess["line"])
        elif start is None:
            why = "no lane-open or lane-resumed line for its pass"
        elif stamp(start[1].get("ts")) is None:
            why = "its start time %r does not parse" % (start[1].get("ts"),)
        sess["cost"], sess["line"], sess["gap"] = cost, n, False
        if why:
            skipped.append((n, lane, why, ts))
            continue
        opened = opens.get(lane) or {}
        srow = start[1]
        kind = (srow.get("class") or row.get("class") or opened.get("class") or "-",
                srow.get("model") or opened.get("model") or "-",
                srow.get("effort") or opened.get("effort") or "-",
                srow.get("work_kind") or opened.get("work_kind") or "-")
        record = {"line": n, "lane": lane, "kind": kind, "usd": cost - base, "ts": ts,
                  "minutes": (ts - stamp(srow.get("ts"))).total_seconds() / 60.0,
                  "start": stamp(srow.get("ts")), "session": (lane, sid)}
        sess["passes"].append(record)
        passes.append(record)
    fell = {key for key, s in sessions.items() if s["fell"]}
    for p in [p for p in passes if p["session"] in fell]:
        passes.remove(p)
        skipped.append((p["line"], p["lane"], sessions[p["session"]]["fell"] + ", so every pass of the "
                        "session is skipped", p["ts"]))
    unclosed = [(start[0], start[1].get("lane"), stamp(start[1].get("ts")))
                for start in list(starts.values()) + list(pending.values())]
    return passes, skipped, sorted(unclosed), closes


def spread(values, fmt):
    return "%s [%s–%s]" % (fmt % statistics.median(values), fmt % min(values), fmt % max(values))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Measured cost and time per kind of helper, from the run records (read only).")
    ap.add_argument("--since", required=True, help="first day of the window, YYYY-MM-DD (UTC, inclusive)")
    ap.add_argument("--until", help="day after the window, YYYY-MM-DD (UTC, exclusive); default: no end")
    ap.add_argument("--records", default=None, help="the record directory (default: the run store's spawn-records)")
    ap.add_argument("--glob", action="append", default=None,
                    help="file pattern within the directory, repeatable (default: run-*.jsonl)")
    ap.add_argument("--all-files", action="store_true",
                    help="also read files last written before the window starts")
    a = ap.parse_args(argv)
    since = day(a.since, "--since")
    until = day(a.until, "--until") if a.until else None
    if since < RUNNING_FROM:
        fail("--since %s is before %s: a resumed pass then recorded its own cost, which this reader "
             "would misread as a running total" % (a.since, RUNNING_FROM.date()))
    if until is not None and until <= since:
        fail("--until %s is not after --since %s" % (a.until, a.since))
    root = os.path.realpath(os.path.expanduser(a.records or store_records()))
    if not os.path.isdir(root):
        fail("no record directory at %s" % root)
    patterns = a.glob or ["run-*.jsonl"]
    files = sorted({f for pat in patterns for f in glob.glob(os.path.join(root, pat))})
    side = [f for f in files if f.endswith(SIDE_FILES)]
    files = [f for f in files if not f.endswith(SIDE_FILES) and os.path.isfile(f)]
    if not files:
        fail("no record file matches %s in %s" % (" ".join(patterns), root))
    old = [] if a.all_files else [f for f in files if os.path.getmtime(f) < since.timestamp()]
    files = [f for f in files if f not in old]

    passes, skipped, malformed_all, unclosed_all, closes_seen, runs = [], [], [], [], 0, []
    for path in files:
        rows, malformed = read_rows(path)
        got, skips, unclosed, closes = passes_of(path, rows, malformed)
        closes_seen += closes
        name = os.path.basename(path)[:-len(".jsonl")]
        inwin = lambda ts: ts is not None and ts >= since and (until is None or ts < until)
        got = [dict(p, run=name) for p in got if inwin(p["ts"])]
        skips = [(name, n, lane, why) for n, lane, why, ts in skips if ts is None or inwin(ts)]
        passes += got
        skipped += skips
        malformed_all += [(name, n, why) for n, why in malformed]
        unclosed = [(n, lane) for n, lane, ts in unclosed if ts is None or inwin(ts)]
        unclosed_all += [(name, n, lane) for n, lane in unclosed]
        if got or skips or malformed or unclosed:
            runs.append((name, len(got), len(skips), len(malformed)))
    if closes_seen == 0:
        fail("no lane-closed line in the %d file(s) read under %s: the directory or the pattern is wrong"
             % (len(files), root))

    window = "%s to %s" % (since.date(), until.date() if until else "now")
    print("helper-costs: window %s (close time, UTC) · records %s · pattern %s" % (window, root, " ".join(patterns)))
    print("files: %d read, %d last written before the window and not read, %d side files (-unplaced-reads) "
          "not read · lane-closed lines read in all files: %d" % (len(files), len(old), len(side), closes_seen))
    print()
    print("Per pass, by kind (class · model · effort · work kind); cost is the pass's own rise in its session's total")
    print("| Kind | Passes | Helpers | USD per pass, median [range] | Minutes per pass, median [range] | USD summed |")
    print("|---|---|---|---|---|---|")
    kinds = {}
    for p in passes:
        kinds.setdefault(p["kind"], []).append(p)
    for kind, group in sorted(kinds.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        print("| %s | %d | %d | %s | %s | %.2f |" % (
            " · ".join(kind), len(group), len({(p["run"], p["lane"]) for p in group}),
            spread([p["usd"] for p in group], "%.2f"), spread([p["minutes"] for p in group], "%.0f"),
            sum(p["usd"] for p in group)))
    print()
    helpers = {}
    for p in passes:
        helpers.setdefault((p["run"], p["lane"]), []).append(p)
    broken = {(run, lane) for run, _, lane, _ in skipped}
    print("Per helper (all its passes in the window; kind of its first pass; a helper with a skipped pass "
          "is left out: %d)" % len(broken & set(helpers)))
    print("| Kind | Helpers | Passes per helper, median [range] | USD per helper, median [range] | "
          "Minutes first open to last close, median [range] | USD summed |")
    print("|---|---|---|---|---|---|")
    hk = {}
    for key, group in helpers.items():
        if key in broken:
            continue
        group = sorted(group, key=lambda p: p["ts"])
        hk.setdefault(group[0]["kind"], []).append(
            (len(group), sum(p["usd"] for p in group), (group[-1]["ts"] - group[0]["start"]).total_seconds() / 60.0))
    for kind, group in sorted(hk.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        print("| %s | %d | %s | %s | %s | %.2f |" % (
            " · ".join(kind), len(group), spread([g[0] for g in group], "%d"),
            spread([g[1] for g in group], "%.2f"), spread([g[2] for g in group], "%.0f"),
            sum(g[1] for g in group)))
    print()
    print("Runs read with lane lines in the window (passes counted · skipped · malformed lines in the file):")
    for name, n_pass, n_skip, n_bad in runs:
        print("  %s · %d · %d · %d" % (name, n_pass, n_skip, n_bad))
    print("Skipped passes (%d):" % len(skipped))
    for name, n, lane, why in skipped:
        print("  %s:%d %s: %s" % (name, n, lane, why))
    print("Malformed lines (%d; they belong to no helper):" % len(malformed_all))
    for name, n, why in malformed_all:
        print("  %s:%d %s" % (name, n, why))
    print("Opened with no close yet (%d; running, or lost):" % len(unclosed_all))
    for name, n, lane in unclosed_all:
        print("  %s:%d %s" % (name, n, lane))
    print("total: %d passes of %d helpers in %d runs · $%.2f · %.0f helper-minutes · %d skipped · %d malformed lines"
          % (len(passes), len(helpers), len({p["run"] for p in passes}), sum(p["usd"] for p in passes),
             sum(p["minutes"] for p in passes), len(skipped), len(malformed_all)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
