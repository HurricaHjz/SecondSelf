#!/usr/bin/env python3
"""Suite for model-ids.py: planted cases that must fire, cases that must not, premise failures, a
content-leak check (no transcript text leaves the script), and a last leg showing the fixtures are
byte-identical and no file was created, with a control that the same check catches a changed byte.
Fixtures live in a temporary folder removed at the end. Run: python3 -B test_model_ids.py
Ends PASS n/n or FAIL k/n.
"""
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "model-ids.py")
SECRET = "SECRET-CONTENT-7731"     # planted message text; must never leave the script
results = []


def check(name, cond, detail=""):
    results.append(bool(cond))
    print("%s %s%s" % ("ok  " if cond else "FAIL", name, "" if cond else "  -- " + str(detail)[:500]))


def run(args, env_extra=None):
    env = dict(os.environ)
    env.pop("LLM_WIKI_STORE", None)
    env.update(env_extra or {})
    p = subprocess.run([sys.executable, "-B", SCRIPT] + args, capture_output=True, text=True, env=env)
    return p.returncode, p.stdout, p.stderr


def write(path, lines):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        for l in lines:
            fh.write((l if isinstance(l, str) else json.dumps(l)) + "\n")


def line_of(out, lane):
    return next((l for l in out.splitlines() if l.startswith("helper %s " % lane)), "")


def tree_state(root):
    out = {}
    for d, _, files in os.walk(root):
        for f in files:
            p = os.path.join(d, f)
            with open(p, "rb") as fh:
                out[p] = hashlib.sha256(fh.read()).hexdigest()
    return out


def main():
    tmp = tempfile.mkdtemp(prefix="model-ids-test.")
    try:
        R = "run-x"
        op = lambda lane, model="claude-opus-5-5", effort="high": {
            "run": R, "lane": lane, "event": "lane-open", "model": model, "effort": effort}
        cl = lambda lane, **kw: dict({"run": R, "lane": lane, "event": "lane-closed",
                                      "effort_applied": ["high"]}, **kw)
        fb = lambda detected, models, **kw: dict({"detected": detected, "models": models,
                                                  "non_helper": [m for m in models if "haiku" not in m],
                                                  "expected": "claude-opus-5-5", "rule": "alias map and count",
                                                  "reason": None}, **kw)
        record = os.path.join(tmp, "store", "spawn-records", R + ".jsonl")
        write(record, [
            op("A"), cl("A", fallback=fb(False, ["claude-haiku-5-5", "claude-opus-5-5"])),
            op("B"), cl("B", usage={"modelUsage": {"claude-planted-x": {}}}),          # no fallback field
            op("C"), cl("C", fallback=fb(True, ["claude-opus-4-8", "claude-opus-5-5"])),
            "{torn line",
            op("D"), cl("D", fallback={"detected": None, "models": [], "non_helper": [], "expected": None,
                                       "rule": None, "reason": "no modelUsage on the result"}),
            op("E"),                                                                     # never closed
            op("F", model="claude-sonnet-5-5", effort="medium"),
            cl("F", fallback=fb(False, ["claude-sonnet-5-5"]), effort_applied=["medium"]),
            {"run": R, "lane": "F", "event": "lane-resumed", "model": "claude-fable-5-2", "effort": "low"},
            cl("F", fallback=fb(False, ["claude-fable-5-2"]), effort_applied=["low"]),
            op("G"), cl("G", fallback="garbage"),
            {"run": "other-run", "lane": "H", "event": "lane-open", "model": "claude-other-9"},
            {"run": "other-run", "lane": "A", "event": "lane-closed",
             "fallback": fb(True, ["claude-opus-4-8"])},                                  # another run's close
            {"run": R, "lane": "I", "event": "lane-open"}, cl("I", fallback=fb(False, ["claude-opus-5-5"]),
                                                              effort_applied=None),
            # F1 (R-CODE review 1): a helper that ran more than once
            op("Y"), cl("Y", fallback=fb(True, ["claude-opus-4-8", "claude-opus-5-5"])),
            {"run": R, "lane": "Y", "event": "lane-resumed", "resume_n": 1},
            cl("Y", fallback=fb(False, ["claude-opus-5-5"])),
            op("N2"), cl("N2", fallback=fb(False, ["claude-opus-5-5"])),
            {"run": R, "lane": "N2", "event": "lane-resumed", "resume_n": 1},
            cl("N2", fallback=fb(False, ["claude-haiku-5-5", "claude-opus-5-5"])),
            op("T"), '{"run": "run-x", "lane": "T", "event": "lane-closed", "fallback": {"detec',   # torn first close
            {"run": R, "lane": "T", "event": "lane-resumed", "resume_n": 1},
            cl("T", fallback=fb(False, ["claude-opus-5-5"])),
        ])

        # --run, every helper
        rc, out, err = run(["--run", R, "--record", record])
        check("run: exit 0", rc == 0, err)
        check("run A: ids and fallback no", line_of(out, "A") ==
              "helper A · model claude-opus-5-5 · effort high (applied high) · runs 1 · ids claude-haiku-5-5, claude-opus-5-5 · fallback no",
              line_of(out, "A"))
        check("run B (no field) fires: not recorded",
              line_of(out, "B").endswith("ids not recorded · fallback not recorded"), line_of(out, "B"))
        check("run B must not guess ids from modelUsage", "claude-planted-x" not in out, out)
        check("run C (detected) fires: fallback yes naming the ids",
              "fallback yes (expected claude-opus-5-5, the result names claude-opus-4-8, claude-opus-5-5)" in line_of(out, "C"),
              line_of(out, "C"))
        check("run A must not read yes, though another run's close for lane A says detected",
              "yes" not in line_of(out, "A"), line_of(out, "A"))
        check("run D: unknown with lane.py's reason",
              line_of(out, "D").endswith("fallback unknown (no modelUsage on the result)"), line_of(out, "D"))
        check("run E (no close): not recorded, said why",
              line_of(out, "E").endswith("runs 1 · ids not recorded · fallback not recorded (no lane-closed line)"), line_of(out, "E"))
        check("run F: both runs' models, efforts and ids, in order",
              "model claude-sonnet-5-5, claude-fable-5-2 · effort medium, low (applied medium, low) · runs 2 · "
              "ids claude-sonnet-5-5, claude-fable-5-2 · fallback no" in line_of(out, "F"), line_of(out, "F"))
        check("run G: unreadable field is not recorded",
              line_of(out, "G").endswith("fallback not recorded (field unreadable)"), line_of(out, "G"))
        check("run: another run's lane must not print", "claude-other-9" not in out and not line_of(out, "H"), out)
        check("run I: missing model, effort and applied read not recorded",
              "model not recorded · effort not recorded (applied not recorded)" in line_of(out, "I"), line_of(out, "I"))
        check("F1 two closes, detected then not, fire: yes naming run 1, runs 2",
              line_of(out, "Y").endswith("runs 2 · ids claude-opus-4-8, claude-opus-5-5 · fallback yes "
                                         "(run 1: expected claude-opus-5-5, the result names claude-opus-4-8, claude-opus-5-5)"),
              line_of(out, "Y"))
        check("F1 two closes, neither detected, must not fire: no, runs 2, both closes' ids",
              line_of(out, "N2").endswith("runs 2 · ids claude-opus-5-5, claude-haiku-5-5 · fallback no"), line_of(out, "N2"))
        check("F1 a resumed lane whose first close is torn: runs 2, run 1 not recorded, never a plain no",
              line_of(out, "T").endswith("runs 2 · ids claude-opus-5-5 · fallback run 1: not recorded "
                                         "(no lane-closed line); run 2: no"), line_of(out, "T"))
        check("run: summary counts", out.strip().splitlines()[-1] ==
              "SUMMARY run run-x · helpers 11 · fallback detected 2 · fallback not recorded 4 · malformed record lines 2",
              out.strip().splitlines()[-1])

        # lane.py's own line format: the fallback field built by its fallback_check, with the alias
        # map of prices.json beside it, read back by model-ids.py
        lane_py = os.path.join(HERE, "lane.py")
        try:
            spec = importlib.util.spec_from_file_location("lane_under_test", lane_py)
            lane = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(lane)
            facts = lane.load_model_facts()
            if facts[0] is None:
                raise ValueError(facts[1])
            alias = sorted(facts[0]["aliases"])[0]
            real = facts[0]["aliases"][alias]
            helper = "claude-%s-test" % sorted(facts[0]["helpers"])[0]
            real_rec = os.path.join(tmp, "real-format.jsonl")
            write(real_rec, [
                op("N", model=alias), cl("N", fallback=lane.fallback_check({real: {}, helper: {}}, alias, facts)),
                op("S", model=alias), cl("S", fallback=lane.fallback_check({real: {}, "claude-other-0": {}}, alias, facts)),
                op("U", model=alias), cl("U", fallback=lane.fallback_check(None, alias, facts))])
            rc, out, err = run(["--run", R, "--record", real_rec])
            check("lane.py format: a normal close reads fallback no",
                  rc == 0 and line_of(out, "N").endswith("fallback no"), line_of(out, "N") + err)
            check("lane.py format: a second id reads fallback yes", "· fallback yes (expected %s," % real in line_of(out, "S"),
                  line_of(out, "S"))
            check("lane.py format: no modelUsage reads unknown with its reason",
                  line_of(out, "U").endswith("ids not recorded · fallback unknown (no modelUsage on the result)"), line_of(out, "U"))
        except Exception as exc:     # lane.py or prices.json absent beside this suite: a broken premise
            check("lane.py format: lane.py and prices.json beside this suite load", False, repr(exc))

        # --lane filter, and an absent lane
        rc, out, err = run(["--run", R, "--record", record, "--lane", "C"])
        check("lane filter: one helper line", rc == 0 and out.count("helper ") == 1 and line_of(out, "C"), out)
        rc, out, err = run(["--run", R, "--record", record, "--lane", "Z"])
        check("absent lane: exit 3 and said", rc == 3 and "helper Z · no line in this run's record" in out, out)

        # default record path through LLM_WIKI_STORE (as lane.py's store_root)
        rc, out, err = run(["--run", R], {"LLM_WIKI_STORE": os.path.join(tmp, "store")})
        check("store: record found from LLM_WIKI_STORE", rc == 0 and line_of(out, "A"), out + err)

        # run premises
        empty = os.path.join(tmp, "empty.jsonl")
        write(empty, [])
        junk = os.path.join(tmp, "junk.jsonl")
        write(junk, ["not json", "[1, 2]"])
        nolane = os.path.join(tmp, "nolane.jsonl")
        write(nolane, [{"run": R, "event": "run-open"}])
        for name, args in (("missing record", ["--run", R, "--record", os.path.join(tmp, "absent.jsonl")]),
                           ("empty record", ["--run", R, "--record", empty]),
                           ("all lines malformed", ["--run", R, "--record", junk]),
                           ("no helper line", ["--run", R, "--record", nolane]),
                           ("run id with a separator", ["--run", "a/b", "--record", record])):
            rc, out, err = run(args)
            check("run premise, %s: exit 2, PROBE FAILED only" % name,
                  rc == 2 and out.startswith("PROBE FAILED: ") and out.count("\n") == 1, out + err)

        # --session
        root = os.path.join(tmp, "config", "projects")
        A = lambda model, side=False, typ="assistant": {
            "type": typ, "isSidechain": side,
            "message": {"role": "assistant", "model": model, "content": [{"type": "text", "text": SECRET}]}}
        U = {"type": "user", "message": {"role": "user", "content": SECRET}}
        write(os.path.join(root, "proj-a", "s-one.jsonl"), [U, A("claude-fable-5-2"), U, A("claude-fable-5-2")])
        write(os.path.join(root, "proj-a", "s-switch.jsonl"), [
            U, A("claude-fable-5-2"), A("claude-fable-5-2"), A("claude-opus-5-5"),
            A("claude-haiku-side-1", side=True), A("claude-fable-5-2"), A("<synthetic>")])
        write(os.path.join(root, "proj-b", "s-bad.jsonl"), [
            U, A("claude-opus-5-5"), '{"type": "assistant", "message": {"text": "%s"' % SECRET,
            A("claude-sonnet-5-5"), '{"torn": "%s' % SECRET])
        write(os.path.join(root, "proj-b", "s-junk.jsonl"), ['{"oops %s' % SECRET, "nonsense"])
        write(os.path.join(root, "proj-b", "s-none.jsonl"), [U, U])
        write(os.path.join(root, "proj-a", "s-twice.jsonl"), [U, A("claude-opus-5-5")])
        write(os.path.join(root, "proj-b", "s-twice.jsonl"), [U, A("claude-opus-5-5")])

        uuid = "0123abcd-0000-4000-8000-00000000000%d"
        write(os.path.join(root, "proj-a", uuid % 1 + ".jsonl"), [U, A("claude-opus-5-5")])
        write(os.path.join(root, "proj-b", uuid.replace("0123abcd", "4567ef01") % 1 + ".jsonl"), [U, A("claude-opus-5-5")])
        write(os.path.join(root, "proj-b", uuid.replace("0123abcd", "4567ef01") % 2 + ".jsonl"), [U, A("claude-opus-5-5")])
        rc, out, err = run(["--session", "0123abcd", "--projects-root", root])
        check("session short id: an 8-character prefix finds its one transcript",
              rc == 0 and "first claude-opus-5-5" in out, out + err)
        for name, sid in (("a 7-character prefix is no id", "0123abc"), ("a prefix matching two", "4567ef01")):
            rc, out, err = run(["--session", sid, "--projects-root", root])
            check("session premise, %s: exit 2" % name, rc == 2 and out.startswith("PROBE FAILED: "), out + err)

        rc, out, err = run(["--session", "s-one", "--projects-root", root])
        check("session one model: first = last, no switch", rc == 0 and out.strip() ==
              "session s-one · first claude-fable-5-2 · last claude-fable-5-2 · switches 0 · ids claude-fable-5-2 · skipped sidechain 0, synthetic 0 · malformed lines 0",
              out)
        rc, out, err = run(["--session", "s-switch", "--projects-root", root])
        check("session switch fires: 2 switches, both ids", rc == 0 and
              "first claude-fable-5-2 · last claude-fable-5-2 · switches 2 · ids claude-fable-5-2, claude-opus-5-5" in out, out)
        check("session switch: sidechain and synthetic skipped, counted, not named",
              "skipped sidechain 1, synthetic 1" in out and "haiku-side" not in out and "<synthetic" not in out, out)
        rc, out, err = run(["--session", "s-bad", "--projects-root", root])
        check("session malformed lines: counted, later lines still read", rc == 0 and
              "first claude-opus-5-5 · last claude-sonnet-5-5 · switches 1" in out and "malformed lines 2" in out, out)
        rc, out, err = run(["--session", "s-none", "--projects-root", root])
        check("session with no reply: not recorded, exit 0",
              rc == 0 and "first not recorded · last not recorded · switches 0 · ids not recorded" in out, out)
        rc, out, err = run(["--session", "s-one"], {"CLAUDE_CONFIG_DIR": os.path.join(tmp, "config")})
        check("session: projects root from CLAUDE_CONFIG_DIR", rc == 0 and "first claude-fable-5-2" in out, out + err)
        for name, args in (("all lines malformed", ["--session", "s-junk", "--projects-root", root]),
                           ("no such session", ["--session", "s-absent", "--projects-root", root]),
                           ("two transcripts", ["--session", "s-twice", "--projects-root", root]),
                           ("id with a separator", ["--session", "../proj-a/s-one", "--projects-root", root]),
                           ("projects root missing", ["--session", "s-one", "--projects-root", os.path.join(tmp, "nope")]),
                           ("mixed modes", ["--session", "s-one", "--lane", "A", "--projects-root", root])):
            rc, out, err = run(args)
            check("session premise, %s: exit 2, PROBE FAILED only" % name,
                  rc == 2 and out.startswith("PROBE FAILED: ") and out.count("\n") == 1, out + err)

        # content never leaves the script, over every session case (errors included)
        leaked = []
        for sid in ("s-one", "s-switch", "s-bad", "s-junk", "s-none", "s-twice"):
            rc, out, err = run(["--session", sid, "--projects-root", root])
            leaked += [sid] if SECRET in out + err else []
        check("transcripts rule: no message text in any output or error", not leaked, leaked)
        with open(os.path.join(root, "proj-b", "s-bad.jsonl"), encoding="utf-8") as fh:
            check("transcripts rule control: the planted text is in the fixtures", SECRET in fh.read())

        # last leg: fixtures byte-identical, nothing created; control on a copy in the same folder
        before = tree_state(tmp)
        for args in (["--run", R, "--record", record], ["--session", "s-switch", "--projects-root", root],
                     ["--session", "s-junk", "--projects-root", root]):
            run(args)
        check("protected: fixtures byte-identical and no file created", tree_state(tmp) == before)
        ctl = os.path.join(root, "proj-a", "control.jsonl")
        shutil.copyfile(os.path.join(root, "proj-a", "s-one.jsonl"), ctl)
        mid = tree_state(tmp)
        with open(ctl, "r+b") as fh:
            b = fh.read(1)
            fh.seek(0)
            fh.write(bytes([b[0] ^ 1]))
        check("protected control: a changed byte in the same folder is caught", tree_state(tmp) != mid)
    finally:
        shutil.rmtree(tmp)
    n, k = len(results), results.count(False)
    print("PASS %d/%d" % (n, n) if k == 0 else "FAIL %d/%d" % (k, n))
    return 0 if k == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
