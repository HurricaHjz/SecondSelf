#!/usr/bin/env python3
"""test_launch_login.py: the legs of handsoff.py launch-check's helper reading under a login folder (fault
entry 2026-11-27 21:36): F3a a helper opened with --config-dir X whose transcript sits under X/projects reads
as working; F3b a helper with no transcript under its own login folder or the default reads as silent; F3c a
helper on the default login reads exactly as before; F3d a recorded login folder that cannot be read is
cannot-decide (unverified), never silent and never working. The M legs carry the same lookup to every other
reader of a helper's transcript (the run meter's `unmetered: lane …` of 29 November 2026): M1 `run-spend`
(the gate's, boundary's and close's figure) meters a helper on a second login from its own login folder, a
resumed pass included; M2 a default-login helper is metered as before; M3 a recorded login folder that cannot
be read is cannot-decide, never metered from a transcript under the default folder; M4 `waste-table` bills
such a helper's unpriced close from its own transcript; M5 a hold's last call reads the helper's login folder.
The M legs run the real meter (fable-share.py beside the target) on planted transcripts of one-million-token
calls priced at the opus input rate of the prices.json beside the target.

Usage: python3 -B test_launch_login.py [--target PATH/handsoff.py] [--base PATH/handsoff.py]
       [--real-record PATH.jsonl]
The target defaults to the handsoff.py beside this file. `--base` names the handsoff.py before the fix: F3c
then requires the target's line for a default-login helper to equal the base's on the same fixture.
`--real-record` names a run record (read only) whose lane-open lines on a second login seed leg F3a.real: the
lines are copied with their login folder, session id, times and pids replaced by the fixture's own.

Every leg runs `launch-check` as a program on a fixture record under one temporary root (LLM_WIKI_STORE,
AIMYTH_STATE_DIR, AIMYTH_PROJECTS_DIR, CLAUDE_PROJECT_DIR and HOME point into it; CLAUDE_CONFIG_DIR is unset).
The head and the helpers are `sleep` processes this suite starts and stops. The last leg proves the checks
left the fixture tree byte-identical, with its control (one byte of a fixture file changed under its own mode,
caught). The suite ends `PASS n/n` or `FAIL k/n` and exits 0 or 1; a broken premise prints
`PROBE FAILED: <what>` and exits 2.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))


def probe_failed(what):
    print("PROBE FAILED: %s" % what)
    sys.exit(2)


def stamp(t):
    return time.strftime("%Y-%m-%dT%H:%M:%S%z", time.localtime(t))


def dashed(path):
    return re.sub(r"[^A-Za-z0-9]", "-", os.path.realpath(path))


def manifest(folder):
    out = {}
    for d, _, files in os.walk(folder):
        for name in files:
            p = os.path.join(d, name)
            with open(p, "rb") as f:
                out[os.path.relpath(p, folder)] = (hashlib.sha256(f.read()).hexdigest(),
                                                   stat.S_IMODE(os.stat(p).st_mode))
    return out


def sleeper():
    return subprocess.Popen(["sleep", "300"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL, start_new_session=True)


class Suite:
    def __init__(self, target, base, real_record):
        self.target = os.path.realpath(target)
        if not os.path.isfile(self.target):
            probe_failed("no target %s" % self.target)
        self.base = os.path.realpath(base) if base else None
        if self.base and not os.path.isfile(self.base):
            probe_failed("no base %s" % self.base)
        self.real = real_record
        self.tmp = tempfile.mkdtemp(prefix="test_launch_login-")
        self.results = []
        self.procs = [sleeper(), sleeper()]
        self.head_pid, self.lane_pid = self.procs[0].pid, self.procs[1].pid
        time.sleep(1.2)          # the processes start before every event that names them
        self.env = dict(os.environ)
        for key in [k for k in self.env if k.startswith(("AIMYTH_", "LLM_WIKI_", "CLAUDE"))]:
            del self.env[key]
        self.root = os.path.join(self.tmp, "root")
        for sub in ("home", "store/spawn-records", "state", "projects", "vault", "logins/second"):
            os.makedirs(os.path.join(self.root, sub))
        self.default = os.path.join(self.root, "projects")
        self.login = os.path.realpath(os.path.join(self.root, "logins", "second"))
        os.makedirs(os.path.join(self.login, "projects"))
        self.env.update({"HOME": os.path.join(self.root, "home"),
                         "LLM_WIKI_STORE": os.path.join(self.root, "store"),
                         "AIMYTH_STATE_DIR": os.path.join(self.root, "state"),
                         "AIMYTH_PROJECTS_DIR": self.default,
                         "CLAUDE_PROJECT_DIR": os.path.join(self.root, "vault"),
                         "PYTHONDONTWRITEBYTECODE": "1",
                         "USAGE_CLAUDE_BIN": "/usr/bin/false", "USAGE_CODEX_BIN": "/usr/bin/false"})
        self.lane_home = os.path.join(self.root, "lane-home")

    def close(self):
        for p in self.procs:
            p.kill()
            p.wait()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def leg(self, name, ok, detail):
        self.results.append((name, bool(ok)))
        print("%s %s · %s" % ("PASS" if ok else "FAIL", name, detail), flush=True)

    def record(self, run, lanes):
        """A run with a live head (head-successor, then its own run-resume) and the given lane events."""
        now = time.time()
        rows = [{"ts": stamp(now - 120), "run": run, "event": "run-open", "session": "sid-%s-seed" % run,
                 "head": "fixture head", "model": "fixture-model", "model_src": "arg"},
                {"ts": stamp(now - 1), "run": run, "event": "head-successor", "session_id": "sid-%s" % run,
                 "pid": self.head_pid, "model": "fixture-model", "effort": "max"},
                {"ts": stamp(now - 1), "run": run, "event": "run-resume", "session": "sid-%s" % run,
                 "head": "fixture head", "detail": "its first act", "pid": self.head_pid,
                 "pid_src": "parent-walk"}]
        rows += lanes
        path = os.path.join(self.root, "store", "spawn-records", run + ".jsonl")
        with open(path, "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        return path

    def record_rows(self, run, rows):
        """A record holding exactly `rows`, at the run store's path."""
        path = os.path.join(self.root, "store", "spawn-records", run + ".jsonl")
        with open(path, "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        return path

    def lane(self, run, lane, ago=60, config=None, keyless=False, resumed=False, env_root=None):
        """A helper's open and spawn `ago` seconds back; `config` its login folder (None: the default
        login, recorded as null; `keyless`: no config_dir key at all, an older open line)."""
        t = time.time() - ago
        sid = "sid-%s-%s" % (run, lane)
        opened = {"ts": stamp(t), "run": run, "lane": lane, "event": "lane-open", "harness": "claude",
                  "class": "builder", "model": "opus", "session_id": sid}
        if not keyless:
            opened["config_dir"] = config
            opened["projects_root"] = os.path.join(config, "projects") if isinstance(config, str) else None
        if env_root:                      # a login inherited from CLAUDE_CONFIG_DIR: config_dir null
            opened["projects_root"] = env_root
        rows = [opened, {"ts": stamp(t), "run": run, "lane": lane, "event": "lane-spawned", "session_id": sid,
                         "pid": self.lane_pid, "wrapper_pid": self.lane_pid}]
        if resumed:
            rows += [{"ts": stamp(t + 10), "run": run, "lane": lane, "event": "lane-resumed", "session_id": sid},
                     {"ts": stamp(t + 10), "run": run, "lane": lane, "event": "lane-respawned", "session_id": sid,
                      "pid": self.lane_pid, "wrapper_pid": self.lane_pid}]
        return rows, sid

    def transcript(self, folder, sid, ago=20):
        path = os.path.join(folder, dashed(self.lane_home), sid + ".jsonl")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(json.dumps({"type": "assistant", "timestamp": stamp(time.time() - ago),
                                "message": {"role": "assistant", "content": [{"type": "text", "text": "working"}]}})
                    + "\n")
        return path

    def check(self, run, lanes, wait="0", target=None):
        p = subprocess.run([sys.executable, "-B", target or self.target, "launch-check", "--run", run, "--lanes",
                            lanes, "--wait", wait, "--poll-s", "0.5", "--detach-safe"], env=self.env,
                           cwd=self.root, capture_output=True, text=True, timeout=120)
        return p.returncode, (p.stdout + p.stderr).strip()


def priced_transcript(folder, home, sid, calls):
    """A transcript the real meter prices: `calls` assistant calls of 1 000 000 input tokens on an opus-family
    id, one minute apart, under <folder>/<dashed home>/<sid>.jsonl (test_handsoff.sh's pricedscript)."""
    path = os.path.join(folder, dashed(home), sid + ".jsonl")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    start = time.time() - 3600
    with open(path, "w", encoding="utf-8") as f:
        for i in range(calls):
            f.write(json.dumps({"type": "assistant", "isSidechain": False,
                                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(start + 60 * i)) + ".000Z",
                                "message": {"id": "msg-%s-%d" % (sid, i), "role": "assistant",
                                            "model": "claude-fixture-opus-1",
                                            "content": [{"type": "text", "text": "fixture call"}],
                                            "usage": {"input_tokens": 1000000, "cache_creation_input_tokens": 0,
                                                      "cache_read_input_tokens": 0, "output_tokens": 0}}}) + "\n")
    return path


# The child for M5: a hold's last call (lane_last_call) for the record's lane T1, given its lane-open.
LAST_CALL = r"""
import importlib.util, json, sys
target, rec = sys.argv[1:3]
spec = importlib.util.spec_from_file_location("handsoff_under_test", target)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
events = mod.read_record(rec)[0]
opened = [e for e in events if e.get("event") == "lane-open"][-1]
closed = [e for e in events if e.get("event") == "lane-closed"][-1]
t, src = mod.lane_last_call(events, "T1", opened, closed)
print(json.dumps({"t": t, "src": src}))
"""


def meter_legs(s):
    second = os.path.join(s.login, "projects")
    facts = json.load(open(os.path.join(os.path.dirname(s.target), "prices.json"), encoding="utf-8"))
    rate = float(facts["families"]["opus"]["input"])
    want = "%.2f" % (2 * rate)

    def spend_record(run, lane_rows):
        rows = [{"ts": stamp(time.time() - 600), "run": run, "event": "run-open", "session": "sid-%s-seed" % run,
                 "session_kind": "seed", "head": "fixture head", "model": "fixture-model", "model_src": "arg"}]
        return s.record_rows(run, rows + lane_rows)

    def lane_rows(run, config, resumed=False, cost=None, keyless=False, projects_root=True, env_root=None):
        t, sid = time.time() - 300, "sid-%s-L1" % run
        opened = {"ts": stamp(t), "run": run, "lane": "L1", "event": "lane-open", "harness": "claude",
                  "class": "builder", "model": "opus", "session_id": sid, "cwd": s.lane_home}
        if not keyless:
            opened["config_dir"] = config
        if projects_root and isinstance(config, str):
            opened["projects_root"] = os.path.join(config, "projects")
        if env_root:                      # a login inherited from CLAUDE_CONFIG_DIR: config_dir null
            opened["projects_root"] = env_root
        rows = [opened, {"ts": stamp(t + 1), "run": run, "lane": "L1", "event": "lane-closed", "session_id": sid,
                         "exit_class": "limit" if resumed else "deadline", "total_cost_usd": cost}]
        if resumed:
            rows += [{"ts": stamp(t + 10), "run": run, "lane": "L1", "event": "lane-resumed", "session_id": sid},
                     {"ts": stamp(t + 20), "run": run, "lane": "L1", "event": "lane-closed", "session_id": sid,
                      "exit_class": "deadline", "total_cost_usd": None}]
        return rows, sid

    def spend(run, target=None):
        p = subprocess.run([sys.executable, "-B", target or s.target, "run-spend", "--run", run, "--no-cache"],
                           env=s.env, cwd=s.root, capture_output=True, text=True, timeout=180)
        return p.returncode, (p.stdout + p.stderr).strip()

    # M1: a helper on the second login, an unpriced close: metered from its own login folder; a resumed pass too.
    for tag, resumed in (("", False), ("resumed", True)):
        run = "rm1" + tag
        rows, sid = lane_rows(run, s.login, resumed=resumed)
        spend_record(run, rows)
        priced_transcript(second, s.lane_home, sid, 2)
        code, out = spend(run)
        ok = code == 0 and ("lane L1: $%s" % want) in out and "unmetered: lane L1" not in out and second in out
        s.leg("M1.run-spend-second-login%s" % ("-" + tag if tag else ""), ok,
              "exit %d · want lane L1 $%s metered under the login folder · %s" % (code, want, out.replace("\n", " | ")[:260]))

    # M1: a helper whose login came from the environment (config_dir null, projects_root its login's) is metered
    # from that folder (reviewer R-FIX, M1).
    run = "rm1env"
    rows, sid = lane_rows(run, None, env_root=second)
    spend_record(run, rows)
    priced_transcript(second, s.lane_home, sid, 2)
    code, out = spend(run)
    ok = code == 0 and ("lane L1: $%s" % want) in out and "unmetered: lane L1" not in out and second in out
    s.leg("M1.run-spend-env-login", ok, "exit %d · want lane L1 $%s metered under the login folder · %s"
          % (code, want, out.replace("\n", " | ")[:220]))

    # M2: a default-login helper (config_dir null, and no key at all) is metered as before, the line the base's.
    for tag, keyless in (("null", False), ("keyless", True)):
        run = "rm2" + tag
        rows, sid = lane_rows(run, None, keyless=keyless)
        spend_record(run, rows)
        priced_transcript(s.default, s.lane_home, sid, 2)
        code, out = spend(run)
        same = None
        if s.base:
            same = spend(run, s.base) == (code, out)
        s.leg("M2.run-spend-default-%s" % tag, code == 0 and ("lane L1: $%s" % want) in out and same is not False,
              "exit %d · same as the base %s · %s" % (code, "n/a (no --base)" if same is None else same,
                                                     out.replace("\n", " | ")[:160]))

    # M3: a recorded login folder that cannot be read: cannot decide, unmetered, and the transcript under the
    # default folder is never taken as this helper's; its folder present but empty while the default holds one
    # of its session: the same.
    gone = os.path.join(s.root, "logins", "gone")
    for tag, config in (("missing-folder", gone), ("default-only", s.login)):
        run = "rm3" + tag.replace("-", "")
        rows, sid = lane_rows(run, config, projects_root=False)
        spend_record(run, rows)
        priced_transcript(s.default, s.lane_home, sid, 2)
        code, out = spend(run)
        # exit 1: run-spend's word for a figure that is a floor or unmeasured
        ok = code == 1 and "unmetered: lane L1" in out and "cannot decide" in out and ("lane L1: $%s" % want) not in out
        s.leg("M3.run-spend-%s-undecided" % tag, ok, "exit %d · %s" % (code, out.replace("\n", " | ")[:260]))

    # M4: waste-table bills the helper's unpriced close from its own login folder.
    run = "rm4"
    rows, sid = lane_rows(run, s.login)
    spend_record(run, rows)
    priced_transcript(second, s.lane_home, sid, 2)
    p = subprocess.run([sys.executable, "-B", s.target, "waste-table", "--run", run, "--out",
                        os.path.join(s.root, "rm4-waste.md")], env=s.env, cwd=s.root, capture_output=True, text=True,
                       timeout=180)
    out = p.stdout + p.stderr
    try:
        table = open(os.path.join(s.root, "rm4-waste.md"), encoding="utf-8").read()
    except OSError:
        table = ""
    text = out + table
    ok = p.returncode == 0 and ("$%s" % want) in text and second in text and "no transcript for lane session" not in text
    s.leg("M4.waste-table-second-login", ok, "exit %d · want $%s billed from %s · %s"
          % (p.returncode, want, second, " | ".join(l for l in text.splitlines() if "L1" in l)[:260]))

    # M5: a hold's last call, on an older open line that records the login but no projects folder.
    run = "rm5"
    rows, sid = lane_rows(run, s.login, projects_root=False)
    for r in rows:
        r["lane"] = "T1"
    path = spend_record(run, rows)
    tx = priced_transcript(second, s.lane_home, sid, 2)
    p = subprocess.run([sys.executable, "-B", "-c", LAST_CALL, s.target, path], env=s.env, cwd=s.root,
                       capture_output=True, text=True, timeout=120)
    try:
        got = json.loads(p.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        got = {"src": (p.stdout + p.stderr)[-200:]}
    s.leg("M5.hold-last-call-second-login", tx in str(got.get("src")) and "transcript last assistant record" in str(got.get("src")),
          "source %s" % str(got.get("src"))[:200])


def verdict_of(out, lane):
    m = re.search(r"(?:: |, )%s (\w+) \(" % re.escape(lane), out)
    return m.group(1) if m else None


def legs(s):
    second = os.path.join(s.login, "projects")

    # F3a: a helper on the second login, its transcript under that login's projects folder: working.
    rows, sid = s.lane("rla", "T1", config=s.login)
    s.record("rla", rows)
    s.transcript(second, sid)
    code, out = s.check("rla", "T1")
    s.leg("F3a.second-login-working", code == 0 and "STARTED CLEAN" in out and verdict_of(out, "T1") == "progressing",
          "exit %d · T1 %s · %s" % (code, verdict_of(out, "T1"), out[:220]))

    # F3a: a resumed attempt (its lane-resumed records no login) keeps the open's login folder.
    rows, sid = s.lane("rlares", "T1", config=s.login, resumed=True)
    s.record("rlares", rows)
    s.transcript(second, sid, ago=5)
    code, out = s.check("rlares", "T1")
    s.leg("F3a.resumed-keeps-login", code == 0 and verdict_of(out, "T1") == "progressing",
          "exit %d · T1 %s · %s" % (code, verdict_of(out, "T1"), out[:200]))

    # F3a: a helper whose login came from the environment (CLAUDE_CONFIG_DIR, no --config-dir): lane.py records
    # config_dir null and projects_root its login's; it writes there and reads as working (reviewer R-FIX, M1).
    rows, sid = s.lane("rlaenv", "T1", config=None, env_root=second)
    s.record("rlaenv", rows)
    s.transcript(second, sid)
    code, out = s.check("rlaenv", "T1")
    s.leg("F3a.env-login-working", code == 0 and verdict_of(out, "T1") == "progressing",
          "exit %d · T1 %s · %s" % (code, verdict_of(out, "T1"), out[:160]))

    # F3a: a mixed first batch, one helper on each login, both working.
    r1, sid1 = s.lane("rlamix", "T1", config=s.login)
    r2, sid2 = s.lane("rlamix", "T2", config=None)
    s.record("rlamix", r1 + r2)
    s.transcript(second, sid1)
    s.transcript(s.default, sid2)
    code, out = s.check("rlamix", "T1,T2")
    s.leg("F3a.mixed-batch", code == 0 and verdict_of(out, "T1") == verdict_of(out, "T2") == "progressing",
          "exit %d · T1 %s · T2 %s" % (code, verdict_of(out, "T1"), verdict_of(out, "T2")))

    # F3a.real: the lane-open lines of a real run on a second login, their login folder, ids, times and pids
    # replaced by the fixture's.
    if s.real:
        try:
            with open(s.real, encoding="utf-8") as f:
                real = [json.loads(x) for x in f if x.strip()]
        except (OSError, ValueError) as exc:
            probe_failed("the real record %s cannot be read (%s)" % (s.real, exc))
        opens = [e for e in real if e.get("event") == "lane-open" and isinstance(e.get("config_dir"), str)]
        if not opens:
            probe_failed("the real record %s holds no lane-open with a config_dir" % s.real)
        counts = {}
        for e in opens:
            counts[e["config_dir"]] = counts.get(e["config_dir"], 0) + 1
        logins = sorted(counts, key=lambda k: (-counts[k], k))      # the login most of its helpers ran on
        pick = [e for e in opens if e["config_dir"] == logins[0]][:6]
        rows, names = [], []
        for e in pick:
            e = dict(e, ts=stamp(time.time() - 60), run="rlareal", config_dir=s.login,
                     projects_root=second, session_id="sid-rlareal-%s" % e["lane"])
            rows += [e, {"ts": e["ts"], "run": "rlareal", "lane": e["lane"], "event": "lane-spawned",
                         "session_id": e["session_id"], "pid": s.lane_pid, "wrapper_pid": s.lane_pid}]
            s.transcript(second, e["session_id"])
            names.append(e["lane"])
        s.record("rlareal", rows)
        code, out = s.check("rlareal", ",".join(names))
        states = [verdict_of(out, n) for n in names]
        s.leg("F3a.real-record-lines", code == 0 and states == ["progressing"] * len(names),
              "%d real lane-open lines of the login %d of its %d helper opens ran on (%d logins there) · exit %d · "
              "states %s" % (len(pick), counts[logins[0]], len(opens), len(logins), code, states))

    # F3b: a helper on the second login with no transcript under its login folder or the default: silent. A
    # default-login helper with none: silent.
    for tag, config in (("nowhere", s.login), ("default-login-none", None)):
        run = "rlb" + tag.replace("-", "")
        rows, sid = s.lane(run, "T1", config=config)
        s.record(run, rows)
        code, out = s.check(run, "T1")
        s.leg("F3b.%s-silent" % tag, code == 1 and "NOT CLEAN" in out and verdict_of(out, "T1") == "silent",
              "exit %d · T1 %s · %s" % (code, verdict_of(out, "T1"), out[:200]))

    # F3c: the default login, its open line with config_dir null and with no key at all: working, and the
    # line the same as the base's on the same record.
    for tag, keyless in (("null", False), ("keyless", True)):
        run = "rlc" + tag
        rows, sid = s.lane(run, "T1", config=None, keyless=keyless)
        s.record(run, rows)
        s.transcript(s.default, sid)
        code, out = s.check(run, "T1")
        same = None
        if s.base:
            bcode, bout = s.check(run, "T1", target=s.base)
            norm = lambda x: re.sub(r"running \d+ s\)", "running N s)", re.sub(r"seen \d+ s after", "seen N s after", x))
            same = (bcode, norm(bout)) == (code, norm(out))
        s.leg("F3c.default-%s" % tag, code == 0 and verdict_of(out, "T1") == "progressing" and same is not False,
              "exit %d · T1 %s · same as the base %s" % (code, verdict_of(out, "T1"),
                                                         "n/a (no --base)" if same is None else same))
    # F3c: a default-login helper with no transcript reads as the base reads it (silent, the same line).
    if s.base:
        run = "rlcsilent"
        rows, sid = s.lane(run, "T1", config=None)
        s.record(run, rows)
        code, out = s.check(run, "T1")
        bcode, bout = s.check(run, "T1", target=s.base)
        norm = lambda x: re.sub(r"running \d+ s\)", "running N s)", x)
        s.leg("F3c.default-silent-as-before", (code, norm(out)) == (bcode, norm(bout)) and verdict_of(out, "T1") == "silent",
              "exit %d / base %d · same line %s" % (code, bcode, norm(out) == norm(bout)))

    # F3d: a recorded login folder that cannot be read: cannot decide, unverified, NOT CLEAN at the deadline,
    # never silent, never STARTED CLEAN, the reason named.
    # The last case: its login folder is readable and holds no transcript, while the default folder holds one of
    # its session, which its login does not write to; the record and the disk disagree.
    gone = os.path.join(s.root, "logins", "gone")
    for tag, config, reason in (("missing-folder", gone, "is not a directory"),
                                ("not-a-path", 5, "is not a path"),
                                ("relative", "logins/second", "is relative"),
                                ("default-only", s.login, "yet a transcript of its session sits under the default")):
        run = "rld" + tag.replace("-", "")
        rows, sid = s.lane(run, "T1", config=config)
        s.record(run, rows)
        s.transcript(s.default, sid)     # a transcript elsewhere is no fall-back
        code, out = s.check(run, "T1")
        s.leg("F3d.%s-undecided" % tag, code == 1 and verdict_of(out, "T1") == "unverified" and reason in out
              and "STARTED CLEAN" not in out, "exit %d · T1 %s · %s" % (code, verdict_of(out, "T1"), out[:240]))

    # A helper whose processes are gone still reads failed at once, whatever its login.
    dead = subprocess.Popen(["/usr/bin/true"])
    dead.wait()
    rows, sid = s.lane("rlefail", "T1", config=s.login)
    for r in rows:
        if r["event"] == "lane-spawned":
            r["pid"] = r["wrapper_pid"] = dead.pid
    s.record("rlefail", rows)
    code, out = s.check("rlefail", "T1", wait="5")
    s.leg("F3e.dead-helper-failed", code == 1 and verdict_of(out, "T1") == "failed",
          "exit %d · T1 %s" % (code, verdict_of(out, "T1")))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", default=os.path.join(HERE, "handsoff.py"))
    ap.add_argument("--base", default=None)
    ap.add_argument("--real-record", default=None)
    a = ap.parse_args()
    s = Suite(a.target, a.base, a.real_record)
    real_before = None
    if s.real:
        with open(s.real, "rb") as f:
            real_before = hashlib.sha256(f.read()).hexdigest()
    try:
        before = None
        legs(s)
        meter_legs(s)
        # The checks read and never write: the fixture tree, taken now, is unchanged by one more round of them.
        before = manifest(s.root)
        for run, lanes in (("rla", "T1"), ("rlbnowhere", "T1"), ("rldmissingfolder", "T1")):
            s.check(run, lanes)
        after = manifest(s.root)
        probe = os.path.join(s.root, "projects", "control.txt")
        with open(probe, "w") as f:
            f.write("control A\n")
        os.chmod(probe, 0o644)
        m1 = manifest(s.root)
        with open(probe, "r+b") as f:
            f.seek(8)
            f.write(b"B")
        caught = manifest(s.root) != m1
        os.unlink(probe)
        real_same = True
        if s.real:
            with open(s.real, "rb") as f:
                real_same = hashlib.sha256(f.read()).hexdigest() == real_before
        s.leg("Z1.read-only", before == after and caught and real_same,
              "%d fixture files identical before and after three more checks %s · control (one byte of a fixture "
              "file, mode 644) caught %s · the real record byte-identical %s"
              % (len(before), before == after, caught, real_same if s.real else "n/a"))
    finally:
        s.close()
    failed = sum(1 for _, ok in s.results if not ok)
    n = len(s.results)
    print("PASS %d/%d" % (n, n) if not failed else "FAIL %d/%d" % (failed, n))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
