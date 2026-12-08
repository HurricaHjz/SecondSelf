#!/usr/bin/env python3
"""test_close_model_check.py: the legs of the close's last head-model check and of the console's word on a
completion (fault entry 2026-11-28 16:52 b), in handsoff.py and the watch.py beside it.

  F2a a run whose items were ended by `item-done` with no later gate or boundary reads them as done after
      `close`, because the close ran one model check of each lead session that needed one;
  F2b an item with a completion and no model check after it reads as ended with its model check missing (a
      closed run) or pending (a live one), never as held for the owner;
  F2c an item with a recorded hold (a check that read the model and doubted it, or a swap) still reads as
      held for the owner;
  F2d a close whose model check cannot be made (no transcript, an unreadable one, a check that raises)
      records that and still closes, and the console says the check is missing.

Usage: python3 -B test_close_model_check.py [--target PATH/handsoff.py] [--real-record PATH.jsonl]
The target defaults to the handsoff.py beside this file; the console is the watch.py beside the target. The
fixture machinery is test_head_model.py's, loaded from beside this file: every leg runs in its own fixture
under one temporary root, with planted head transcripts and dead pids. `--real-record` names a run record
(read only) whose head starts, gates, boundaries, decisions and completions seed legs F2a.real and F2b.real:
they are copied with their run id, hand-off, pids and transcript paths replaced by the fixture's, and their
head transcripts are planted with records of the briefed model inside each session's window.

The last leg is test_head_model.py's own (no_writes): the target's folder byte-identical, with its control.
The suite ends `PASS n/n` or `FAIL k/n` and exits 0 or 1; a broken premise prints `PROBE FAILED: <what>` and
exits 2.
"""
import argparse
import importlib.util
import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("test_head_model_fixtures", os.path.join(HERE, "test_head_model.py"))
thm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(thm)
Fx, METER, OPUS, OLD, HAIKU, stamp_local, last = thm.Fx, thm.METER, thm.OPUS, thm.OLD, thm.HAIKU, thm.stamp_local, thm.last
STATES = ("done", "held", "unchecked", "running", "unresolved", "skipped", "pending")

# The child that runs the target's close with its check raising (F2d.raises).
RAISER = r"""
import importlib.util, sys
target = sys.argv[1]
spec = importlib.util.spec_from_file_location("handsoff_under_test", target)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
def boom(events, sid, *a, **k):
    raise RuntimeError("a planted failure of the check")
mod.head_model_check = boom
sys.argv = [target] + sys.argv[2:]
mod.main()
"""


def done(fx, item, mode="trial"):
    """The item ended through the target's own item-done, which marks the completion as the run does."""
    code, out, _ = fx.cli(["item-done", "--run", fx.run, item], mode)
    if code != 0:
        thm.probe_failed("item-done %s on %s exited %d: %s" % (item, fx.run, code, out[-200:]))


def close(fx, mode="trial"):
    code, out, _ = fx.cli(["close", "--run", fx.run, "--items", "fixture items", "--meter-line", METER], mode)
    return code, out, last(fx.of("run-close"))


def console(fx):
    code, lines = fx.console()
    rows = {}
    for x in lines:
        parts = x.strip("│ ").split()
        if parts and parts[0].startswith("item"):
            st = [p for p in parts[1:] if p in STATES]
            rows[parts[0]] = st[0] if st else None
    overall = [x for x in lines if "items done" in x]
    return code, rows, (overall[-1].strip("│ ") if overall else "")


def items_of(rc, key):
    return dict((h.get("item"), h.get("why")) for h in (rc.get("model_checks") or {}).get(key) or [])


def real_fixture(s, fx, path, with_close):
    """The real record's head-and-items events in the fixture; with_close keeps its run-close as written."""
    try:
        with open(path, encoding="utf-8") as f:
            real = [json.loads(x) for x in f if x.strip()]
    except (OSError, ValueError) as exc:
        thm.probe_failed("the real record %s cannot be read (%s)" % (path, exc))
    keep = {"run-open": ("ts", "session", "session_kind", "head", "regime", "regime_src", "pid_src", "model",
                         "model_src", "effort", "effort_src", "envelope_usd", "expect_items"),
            "head-successor": ("ts", "session_id", "model", "effort", "model_src", "effort_src"),
            "head-resumed": ("ts", "session_id", "model", "effort", "model_src", "effort_src"),
            "run-resume": ("ts", "session", "model", "effort", "head", "pid_src"),
            "gate": ("ts", "item", "decision", "metered", "context", "percent", "band", "orientation_tokens",
                     "model_check"),
            "phase-boundary": ("ts", "from", "to", "completion", "completion_session", "completion_why",
                               "model_check", "disposition", "context"),
            "item-done": ("ts", "items", "completion", "completion_session", "completion_why", "note"),
            "head-exit": ("ts", "band", "context"),
            "decision": ("ts", "decision_id", "phase", "what"),
            "run-close": ("ts", "items", "lanes", "model_checks", "items_unresolved", "meter")}
    rows, sessions = [], {}
    for e in real:
        kind = e.get("event")
        if kind not in keep or (kind == "run-close" and not with_close):
            continue
        r = {"run": fx.run, "event": kind}
        r.update((k, e[k]) for k in keep[kind] if k in e)
        if kind == "run-open":
            r["handoff"] = os.path.realpath(fx.ho)
        if kind in ("head-successor", "head-resumed", "run-resume"):
            r["pid"] = s.pid
        if isinstance(r.get("model_check"), dict):
            r["model_check"] = dict(r["model_check"], transcript="(fixture)")
        if kind in ("head-successor", "head-resumed") and r.get("session_id"):
            sessions.setdefault(r["session_id"], r["ts"])
        rows.append(r)
    with open(fx.rec, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    # Each head's transcript: records of the briefed model's id, every 20 minutes from a minute after its start
    # to the last event of the record.
    facts = json.load(open(os.path.join(os.path.dirname(s.target), "prices.json"), encoding="utf-8"))
    ends = max(thm_epoch(r["ts"]) for r in rows)
    for sid, ts in sessions.items():
        model = next(r.get("model") for r in rows if r.get("session_id") == sid)
        served = resolve_alias(facts, model) or model
        t, recs = thm_epoch(ts) + 60, []
        while t <= ends:
            recs.append((t - fx.base, served))
            t += 1200
        fx.transcript(recs, sid=sid)
    return rows, sessions


def thm_epoch(ts):
    from datetime import datetime
    return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S%z").timestamp()


def resolve_alias(facts, alias):
    """The id prices.json's `models.aliases` maps an alias to, as handsoff.py's model_facts reads it; an
    explicit id stands for itself."""
    block = facts.get("models") if isinstance(facts, dict) else None
    table = block.get("aliases") if isinstance(block, dict) else None
    if not isinstance(table, dict) or not table:
        thm.probe_failed("prices.json beside the target carries no models.aliases map")
    return table.get(alias)


def legs(s, real):
    # F2a: two heads, each ending an item after its last gate, nothing after: the close checks both.
    fx = Fx(s, "f2a")
    fx.transcript([(20, OPUS), (400, OPUS)])
    fx.gate("trial", item="item1")
    done(fx, "item1")
    sid2 = "sid-f2a-head2"
    fx.start("head-successor", time.time() - fx.base - 5, OPUS, sid=sid2)
    fx.transcript([(time.time() - fx.base - 3, OPUS)], sid=sid2)
    done(fx, "item2")
    code, out, rc = close(fx)
    finals = rc.get("close_model_checks") or []
    wcode, rows, overall = console(fx)
    ok = (code == 0 and [m.get("session") for m in finals] == [fx.sid, sid2]
          and all(m.get("verdict") == "verified" for m in finals) and not items_of(rc, "held")
          and not items_of(rc, "missing") and rows.get("item1") == rows.get("item2") == "done"
          and "held for the owner" not in overall and "model check" not in overall)
    s.leg("F2a.two-heads", ok, "close %d · its checks %s · held %s · missing %s · console item1 %s item2 %s · %s"
          % (code, [(m.get("session"), m.get("verdict")) for m in finals], items_of(rc, "held"),
             items_of(rc, "missing"), rows.get("item1"), rows.get("item2"), overall[:90]))

    if real:
        # F2a.real: the real run's heads, gates, boundaries and completions, closed by the target.
        fx = Fx(s, "f2areal")
        rows_, sessions = real_fixture(s, fx, real, with_close=False)
        done_items = sorted({x for r in rows_ if r["event"] == "item-done" for x in r.get("items") or []})
        code, out, rc = close(fx)
        finals = rc.get("close_model_checks") or []
        wcode, rows, overall = console(fx)
        states = dict((it, rows.get(it)) for it in done_items)
        ok = (code == 0 and len(finals) == len(sessions) and all(m.get("verdict") == "verified" for m in finals)
              and not items_of(rc, "held") and not items_of(rc, "missing")
              and all(v == "done" for v in states.values()) and "held for the owner" not in overall)
        s.leg("F2a.real-record", ok, "%d events, %d heads · close %d · its checks %s · held %s · missing %s · "
              "items ended by item-done %s · %s" % (len(rows_), len(sessions), code,
                                                    [m.get("verdict") for m in finals], items_of(rc, "held"),
                                                    items_of(rc, "missing"), states, overall[:100]))

        # F2b.real: the same run with its close as written on 28 November (its held list from before the fix):
        # the console reads those items as ended with the check missing, not held for the owner.
        fx = Fx(s, "f2breal")
        rows_, _ = real_fixture(s, fx, real, with_close=True)
        rc = last([r for r in rows_ if r["event"] == "run-close"])
        listed = items_of(rc, "held")
        wcode, rows, overall = console(fx)
        states = dict((it, rows.get(it)) for it in listed)
        ok = (wcode == 0 and listed and set(listed.values()) == {"no check after it"}
              and all(v == "unchecked" for v in states.values()) and "held for the owner" not in overall
              and ("%d ended, model check missing" % len(listed)) in overall)
        s.leg("F2b.real-close-as-written", ok, "its close lists %s · console %s · %s"
              % (listed, states, overall[:120]))

    # F2b.live: a live run, an item ended after the last gate: pending, never held.
    fx = Fx(s, "f2blive")
    fx.transcript([(20, OPUS)])
    fx.gate("trial", item="item1")
    done(fx, "item1")
    wcode, rows, overall = console(fx)
    ok = wcode == 0 and rows.get("item1") == "unchecked" and "1 ended, model check pending" in overall \
        and "held for the owner" not in overall
    s.leg("F2b.live-pending", ok, "console item1 %s · %s" % (rows.get("item1"), overall[:100]))

    # F2c: a recorded hold stays a hold: a check that read the model and doubted it (a helper-family id), and
    # a confirmed swap.
    for tag, recs, why in (("unverified", [(20, OPUS), (300, HAIKU)], "unverified"),
                           ("swap", [(20, OLD)], "swap")):
        fx = Fx(s, "f2c" + tag[:2])
        fx.transcript(recs)
        fx.gate("trial", item="item1")
        done(fx, "item1")
        code, out, rc = close(fx)
        wcode, rows, overall = console(fx)
        ok = (code == 0 and items_of(rc, "held") == {"item1": why} and rows.get("item1") == "held"
              and "1 held for the owner" in overall and "model check" not in overall)
        s.leg("F2c.%s-held" % tag, ok, "close %d · held %s · console item1 %s · %s"
              % (code, items_of(rc, "held"), rows.get("item1"), overall[:90]))

    # F2c.live: a live run, the session's check before the completion confirmed a swap, or read the model and
    # doubted it: held for the owner at once, never "pending" (reviewer R-FIX, M2).
    for tag, recs, why in (("swap", [(20, OLD)], "swap"), ("unverified", [(20, OPUS), (300, HAIKU)], "unverified")):
        fx = Fx(s, "f2cl" + tag[:2])
        fx.transcript(recs)
        fx.gate("trial", item="item1")
        done(fx, "item1")
        wcode, rows, overall = console(fx)
        ok = (wcode == 0 and rows.get("item1") == "held" and "1 held for the owner" in overall
              and "model check" not in overall)
        s.leg("F2c.live-%s-held" % tag, ok, "console item1 %s · %s" % (rows.get("item1"), overall[:100]))

    # F2c.before: a made doubt before the completion stands when the close's own check cannot be made (the
    # transcript gone by then): held for the owner at the close too, the console and the close agreeing.
    fx = Fx(s, "f2cb")
    fx.transcript([(20, OPUS), (300, HAIKU)])
    fx.gate("trial", item="item1")
    done(fx, "item1")
    os.remove(fx.transcript_path())
    code, out, rc = close(fx)
    wcode, rows, overall = console(fx)
    finals = rc.get("close_model_checks") or []
    ok = (code == 0 and finals and finals[0].get("primary_n") == 0 and items_of(rc, "held") == {"item1": "unverified"}
          and not items_of(rc, "missing") and rows.get("item1") == "held" and "1 held for the owner" in overall)
    s.leg("F2c.before-check-not-made-held", ok, "close %d · its check %s (primary_n %s) · held %s · missing %s · "
          "console item1 %s" % (code, finals[0].get("verdict") if finals else None,
                                finals[0].get("primary_n") if finals else None, items_of(rc, "held"),
                                items_of(rc, "missing"), rows.get("item1")))

    # F2a.head-login: a lead started under a second login (its head-successor records config_dir), closed from a
    # shell that names no projects folder: the close reads its transcript under that login and verifies it
    # (reviewer R-FIX, L1).
    fx = Fx(s, "f2al")
    login = os.path.join(fx.root, "logins", "second")
    os.makedirs(os.path.join(login, "projects"))
    events = fx.events()
    for e in events:
        if e.get("event") == "head-successor":
            e["config_dir"] = login
    with open(fx.rec, "w", encoding="utf-8") as f:
        for e in events:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
    tpath = os.path.join(login, "projects", thm.dashed(fx.vault), fx.sid + ".jsonl")
    os.makedirs(os.path.dirname(tpath))
    with open(tpath, "w", encoding="utf-8") as f:
        f.write(fx.record(20, OPUS) + "\n" + fx.record(400, OPUS) + "\n")
    done(fx, "item1")
    env = dict(fx.env)
    env.pop("AIMYTH_PROJECTS_DIR", None)
    import subprocess
    p = subprocess.run([sys.executable, "-B", s.target, "close", "--run", fx.run, "--items", "fixture items",
                        "--meter-line", METER], env=env, cwd=fx.root, capture_output=True, text=True, timeout=300)
    rc = last(fx.of("run-close"))
    finals = rc.get("close_model_checks") or []
    wcode, rows, overall = console(fx)
    ok = (p.returncode == 0 and len(finals) == 1 and finals[0].get("verdict") == "verified"
          and login in str(finals[0].get("transcript")) and not items_of(rc, "held") and not items_of(rc, "missing")
          and rows.get("item1") == "done")
    s.leg("F2a.head-second-login", ok, "close %d · its check %s at %s · missing %s · console item1 %s"
          % (p.returncode, finals[0].get("verdict") if finals else None,
             str(finals[0].get("transcript") if finals else None)[-60:], items_of(rc, "missing"), rows.get("item1")))

    # F2d: the close's check cannot be made: recorded with its reason, the close closes, the console says missing.
    for tag in ("no-transcript", "unreadable", "raises"):
        fx = Fx(s, "f2d" + tag[:2])
        if tag == "unreadable":
            fx.transcript([(20, OPUS)])
            os.chmod(fx.transcript_path(), 0)
        done(fx, "item1")
        if tag == "raises":
            fx.transcript([(20, OPUS)])
            import subprocess
            p = subprocess.run([sys.executable, "-B", "-c", RAISER, s.target, "close", "--run", fx.run, "--items",
                                "fixture items", "--meter-line", METER], env=fx.env, cwd=fx.root,
                               capture_output=True, text=True, timeout=300)
            code, out, rc = p.returncode, p.stdout + p.stderr, last(fx.of("run-close"))
        else:
            code, out, rc = close(fx)
        if tag == "unreadable":
            os.chmod(fx.transcript_path(), 0o644)
        finals = rc.get("close_model_checks") or []
        reason = (finals[0].get("reason") or "") if finals else ""
        want = {"no-transcript": "no readable transcript", "unreadable": "no readable transcript",
                "raises": "the close's check raised"}[tag]
        wcode, rows, overall = console(fx)
        ok = (code == 0 and rc.get("event") == "run-close" and len(finals) == 1
              and finals[0].get("verdict") == "unverified" and want in reason
              and items_of(rc, "missing") == {"item1": "check not made"} and not items_of(rc, "held")
              and rows.get("item1") == "unchecked" and "1 ended, model check missing" in overall
              and "held for the owner" not in overall and "close: model-check of session" in out)
        s.leg("F2d.%s" % tag, ok, "close %d · run-close %s · its check %s (%s) · missing %s · console item1 %s · %s"
              % (code, rc.get("event"), finals[0].get("verdict") if finals else None, reason[:70],
                 items_of(rc, "missing"), rows.get("item1"), overall[:80]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", default=os.path.join(HERE, "handsoff.py"))
    ap.add_argument("--real-record", default=None)
    a = ap.parse_args()
    s = thm.Suite(a.target, None)
    before = thm.manifest(s.folder)
    real_sha = thm.sha(a.real_record) if a.real_record else None
    try:
        legs(s, a.real_record)
        if a.real_record:
            same = thm.sha(a.real_record) == real_sha
            s.leg("Z0.real-record-untouched", same, "the real record byte-identical %s" % same)
        thm.no_writes(s, before)
    finally:
        shutil.rmtree(s.tmp, ignore_errors=True)
    failed = sum(1 for _, ok in s.results if not ok)
    n = len(s.results)
    print("PASS %d/%d" % (n, n) if not failed else "FAIL %d/%d" % (failed, n))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
