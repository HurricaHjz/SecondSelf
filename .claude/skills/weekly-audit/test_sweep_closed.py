#!/usr/bin/env python3
"""Suite for sweep_closed.py. Last line: PASS n/n or FAIL k/n.

  test_sweep_closed.py [--real COPY] [--writer VAULT_WRITES] [--vault LIVE_VAULT]

Fixtures live in one folder made with mkdtemp in the system's temporary folder (TMPDIR) and removed
at the end, so nothing is written beside the suite. The real
fault list is used only as a copy: `--real COPY`, or by default an unswept list built in the fixture
folder from the live fault list and its closed page (the closed page's entries put back under
`## Closed`, after the entries closed since the last sweep, and the note line taken out), so no copy
of a vault's own list has to sit beside the suite. The live vault is only read: its write tool is run
against fixture vaults, and its fault list, its closed page and their folder are checksummed before
and after (the last legs).
"""
import argparse
import contextlib
import datetime
import hashlib
import importlib.util
import io
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PROGRAM = os.path.join(HERE, "sweep_closed.py")
RESULTS = []


def leg(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print("%s  %s%s" % ("ok  " if ok else "FAIL", name, "" if ok else "  [%s]" % (detail,)))


def probe_failed(what):
    print("PROBE FAILED: %s" % what)
    sys.exit(2)


def sha(path):
    with open(path, "rb") as h:
        return hashlib.sha256(h.read()).hexdigest()


def manifest(folder):
    """{relative path: (sha256, mode)} of every file under a folder, dot-files included."""
    out = {}
    for root, dirs, files in os.walk(folder):
        for name in files:
            p = os.path.join(root, name)
            out[os.path.relpath(p, folder)] = (sha(p), stat.S_IMODE(os.stat(p).st_mode))
    return out


def changed_paths(a, b):
    return sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))


def load_module():
    spec = importlib.util.spec_from_file_location("sweep_closed_under_test", PROGRAM)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_cli(*args, env=None):
    p = subprocess.run([sys.executable, "-I", PROGRAM] + list(args), capture_output=True, text=True,
                       env=env)
    return p.returncode, p.stdout, p.stderr


def run_inproc(module, *args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = module.main(list(args))
    return code, buf.getvalue()


# ------------------------------------------------------------------------------ fixtures

HEAD = """---
title: Fault list — test register
type: development
confidence: medium
audited: 2026-01-01
tags:
  - framework
  - register
created: 2026-01-01
updated: 2026-01-02
---

# Fault list — test register

The register's own rules sit here.

```
### [YYYY-MM-DD] <surface> — <short title> (minor)
- **Status**: open — <format example>
```

## Open

### [2026-01-10 09:00] open surface — still open (minor)
- **Symptom**: s
- **Status**: open — o

### [2026-01-09 08:00] second open — also open (minor)
- **Symptom**: s2
- **Status**: open — o2

"""

CLOSED_BODY = """### [2026-01-08 07:00] closed one — fixed (minor)
- **Symptom**: s3
- **Status**: open *(2026-01-08: closed 2026-01-08 07:30 — fixed)*

### [2026-01-07] closed two — a heading given later (minor)
- 2026-01-07 · surface: the first dated plain bullet under a heading
- **Status**: closed 2026-01-07 — fixed

### [2026-01-06 06:0x] closed three — rounded stamp (medium)
- **Severity**: minor. **Status**: closed 2026-01-06 — fixed
- **Recurrence 2026-01-06 12:00 GMT:** seen again
Observed in a plain line inside the entry.

- **[2026-01-05] bold one-liner — closed (minor)** — closed 2026-01-05: fixed
- [2026-01-04] plain one-liner — closed 2026-01-04 by the fix

"""

TAIL = """## Sources Used
- [[some-page]] — a source.

## Related
- [[other-page]] — related.
"""


def small_list(closed_body=CLOSED_BODY, head=HEAD, tail=TAIL, closed_line="## Closed\n"):
    return head + closed_line + closed_body + tail


def fixture_vault(base, name, text, mode=0o644):
    root = os.path.join(base, name)
    dev = os.path.join(root, "wiki", "developments")
    os.makedirs(dev)
    lst = os.path.join(dev, "known-issues.md")
    with open(lst, "w", encoding="utf-8", newline="") as h:
        h.write(text)
    os.chmod(lst, mode)
    return root, lst, os.path.join(dev, "known-issues-closed.md")


def read(path):
    with open(path, "rb") as h:
        return h.read()


def reconstruct(before_note_list, page):
    """Independent of the program: put the page's entries back in place of the note and the blank
    line under the list's `## Closed`, and return the bytes (the original list, if nothing was
    lost, changed or reordered and the section opened with its first entry)."""
    marker = b"\n## Closed\n"
    i = before_note_list.index(marker) + len(marker)
    j = before_note_list.index(b"\n", i) + 1          # end of the note line
    if before_note_list[j:j + 1] == b"\n":
        j += 1                                         # and its blank line
    entries = page[page.index(b"\n## Closed entries\n") + len(b"\n## Closed entries\n"):]
    return before_note_list[:i] + entries + before_note_list[j:]


def unswept_from_live(list_bytes, page_bytes):
    """The live fault list as it would stand unswept: the closed page's entries put back under
    `## Closed`, after the entries closed since the last sweep, and the note line taken out with the
    blank line under it. With no closed page the live list is already unswept."""
    if page_bytes is None:
        return list_bytes
    marker = b"\n## Closed\n"
    if list_bytes.count(marker) != 1 or page_bytes.count(b"\n## Closed entries\n") != 1:
        probe_failed("the live fault list or its closed page has no single Closed heading")
    i = list_bytes.index(marker) + len(marker)
    end, at = len(list_bytes), i
    while at < len(list_bytes):
        if list_bytes.startswith(b"# ", at) or list_bytes.startswith(b"## ", at):
            end = at
            break
        nxt = list_bytes.find(b"\n", at)
        at = len(list_bytes) if nxt < 0 else nxt + 1
    section = list_bytes[i:end]
    lead = b"Closed entries move from here to [["
    n = 0 if section.startswith(lead) else section.find(b"\n" + lead) + 1
    if n == 0 and not section.startswith(lead):
        probe_failed("the live fault list has a closed page but no note line under its Closed heading")
    rest = section[section.index(b"\n", n) + 1:]
    if rest.startswith(b"\n"):
        rest = rest[1:]
    entries = page_bytes.split(b"\n## Closed entries\n", 1)[1]
    return list_bytes[:i] + section[:n] + entries + rest + list_bytes[end:]


def heads(data):
    return sum(1 for line in data.split(b"\n") if line.startswith(b"### "))


# ------------------------------------------------------------------------------ legs

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--real")
    ap.add_argument("--writer")
    ap.add_argument("--vault", default=os.environ.get("CLAUDE_PROJECT_DIR"))
    ap.add_argument("--program", help="the program under test (default: sweep_closed.py beside this file)")
    a = ap.parse_args()
    global PROGRAM
    if a.program:
        PROGRAM = os.path.abspath(a.program)
    if not os.path.isfile(PROGRAM):
        probe_failed("no program at %s" % PROGRAM)
    if not a.vault or not os.path.isdir(a.vault):
        probe_failed("no live vault to read (--vault or CLAUDE_PROJECT_DIR)")
    writer = a.writer or os.path.join(a.vault, ".claude", "skills", "delegate", "vault-writes.py")
    if not os.path.isfile(writer):
        probe_failed("the write tool is not at %s" % writer)
    real = a.real
    if real and not os.path.isfile(real):
        probe_failed("no copy of the real fault list at %s (--real)" % real)
    live_list = os.path.join(a.vault, "wiki", "developments", "known-issues.md")
    live_dev = os.path.dirname(live_list)
    live_page = os.path.join(live_dev, "known-issues-closed.md")
    if not os.path.isfile(live_list):
        probe_failed("no live fault list at %s" % live_list)

    # Protected files: the copy the suite reads (if one is given), the live write tool it runs, the
    # live fault list; the live closed page, where it exists, is P2's.
    protected = [p for p in (real, writer, live_list) if p]
    before_protected = dict((p, sha(p)) for p in protected)
    live_names_before = sorted(n for n in os.listdir(live_dev)
                               if n == "known-issues-closed.md" or n.startswith(".sweep-closed-"))

    page_before = sha(live_page) if os.path.isfile(live_page) else None
    base = tempfile.mkdtemp(prefix="sweep-closed-test.")   # the system's temporary folder (TMPDIR), never the suite's own
    try:
        if not real:
            real = os.path.join(base, "known-issues.unswept-live.md")
            with open(real, "wb") as h:
                h.write(unswept_from_live(read(live_list), read(live_page) if page_before else None))
        legs(base, writer, real)
    except Exception as exc:                 # a crash is a failed leg, never a missing summary line
        import traceback
        traceback.print_exc(file=sys.stdout)
        leg("X1 the legs ran to their end without an exception", False, repr(exc))
    finally:
        shutil.rmtree(base)

    # Last leg: protected files byte-identical, with its control in the same folder.
    after_protected = dict((p, sha(p)) for p in protected)
    live_names_after = sorted(n for n in os.listdir(live_dev)
                              if n == "known-issues-closed.md" or n.startswith(".sweep-closed-"))
    diff = [p for p in protected if before_protected[p] != after_protected[p]]
    leg("P1 protected files byte-identical after the suite (the real copy, the live write tool, the "
        "live fault list): 0 changed", not diff, "changed: %s" % diff)
    page_after = sha(live_page) if os.path.isfile(live_page) else None
    leg("P2 the live developments folder: the suite created, changed or removed no closed page and left no "
        "sweep temp file (closed page %s)"
        % ("present, byte-identical before and after" if page_before else "absent before and after"),
        live_names_before == live_names_after
        and not [n for n in live_names_after if n.startswith(".sweep-closed-")]
        and page_before == page_after,
        "%s / %s; sha %s / %s" % (live_names_before, live_names_after, page_before, page_after))
    # The control sits beside the given copy; with none given, beside a copy of the live list in a
    # folder of its own, since the live folder is never written.
    copies = os.path.dirname(a.real) if a.real else tempfile.mkdtemp(prefix="sweep-closed-control.")
    if not a.real:
        shutil.copyfile(live_list, os.path.join(copies, "known-issues.md"))
        os.chmod(os.path.join(copies, "known-issues.md"), stat.S_IMODE(os.stat(live_list).st_mode))
    control = os.path.join(copies, ".protected-control.txt")
    with open(control, "wb") as h:
        h.write(b"control byte A\n")
    os.chmod(control, stat.S_IMODE(os.stat(a.real or live_list).st_mode))
    m1 = manifest(copies)
    with open(control, "r+b") as h:
        h.seek(13)
        h.write(b"B")
    m2 = manifest(copies)
    caught = changed_paths(m1, m2)
    os.unlink(control)
    if not a.real:
        shutil.rmtree(copies)
    leg("P3 control: one byte changed in a file in the same folder, same permissions, is caught by "
        "the same manifest check (exactly that file)", caught == [".protected-control.txt"], caught)

    failed = RESULTS.count(False)
    total = len(RESULTS)
    print("PASS %d/%d" % (total, total) if not failed else "FAIL %d/%d" % (failed, total))
    return 0 if not failed else 1


def legs(base, writer, real):
    mod = load_module()
    today = datetime.date.today().isoformat()

    # ---------------------------------------------------------------- dry run on a small list
    root, lst, page = fixture_vault(base, "dry", small_list())
    m0 = manifest(root)
    code, out, err = run_cli(lst, page)
    m1 = manifest(root)
    leg("D1 dry run exits 0, names 3 entries (3 headed, 0 one-liners outside a heading), the bytes, first and last",
        code == 0 and "closed entries: 3 (3 under a '### ' heading, 0 one-line entries outside one)" in out
        and "first: line" in out and "closed three" in out.split("last:")[1]
        and "dry run: nothing written" in out, out + err)
    leg("D2 dry run writes nothing: the folder is byte-identical and no page exists",
        changed_paths(m0, m1) == [] and not os.path.exists(page), changed_paths(m0, m1))
    moving = len(CLOSED_BODY.encode())
    leg("D3 dry run's byte count is the section's entry bytes (%d)" % moving,
        ("to move: 3 entries, %d bytes" % moving) in out, out)

    # ---------------------------------------------------------------- first sweep, small list
    root, lst, page = fixture_vault(base, "first", small_list(), mode=0o640)
    original = read(lst)
    code, out, err = run_cli(lst, page, "--apply")
    after, pg = read(lst), read(page)
    leg("F1 first sweep exits 0 and reports 3 entries moved", code == 0 and "done: 3 entries moved" in out, out + err)
    leg("F2 independent: putting the page's entries back in place of the note gives the original "
        "list byte for byte", reconstruct(after, pg) == original)
    leg("F3 headings: before = after + on the page", heads(original) == heads(after) + heads(
        pg.split(b"## Closed entries\n", 1)[1]), (heads(original), heads(after)))
    note = b"Closed entries move from here to [[known-issues-closed]]"
    sec = after.split(b"\n## Closed\n", 1)[1].split(b"\n## Sources Used\n", 1)[0]
    leg("F4 the list keeps '## Closed' once, with only the note line and a blank line under it",
        after.count(b"\n## Closed\n") == 1 and sec.startswith(note) and sec.count(b"\n") == 1, sec[:200])
    leg("F5 outside the Closed section the list is byte-identical",
        after.split(b"\n## Closed\n")[0] == original.split(b"\n## Closed\n")[0]
        and after.endswith(TAIL.encode()), "")
    fm = pg.split(b"\n---\n", 1)[0].decode()
    want = ["title: \"Fault list — test register: closed entries\"", "type: development", "confidence: medium",
            "tags:\n  - framework\n  - register", "sources: [wiki/developments/known-issues.md]",
            "created: %s" % today, "updated: %s" % today]
    leg("F6 the new page's frontmatter: title, type development, confidence, tags, sources, created, "
        "updated, and no `audited:` (no one has checked the page at its creation)",
        all(w in fm for w in want) and "audited:" not in fm, fm)
    body = pg.decode()
    leg("F7 the page has one opening paragraph (append-only, never edited, found by the stamp), "
        "Sources Used and Related linking [[known-issues]], and '## Closed entries' last",
        "It is append-only" in body and "nothing on it is ever edited" in body and "found by the stamp in its heading" in body
        and "\n## Related\n\n- [[known-issues]]" in body and "\n## Sources Used\n\n- [[known-issues]]" in body
        and body.rstrip("\n").split("\n## ")[-1].startswith("Closed entries\n"), body[:900])
    leg("F8 modes kept: the list stays 0640 and the new page takes the list's mode",
        stat.S_IMODE(os.stat(lst).st_mode) == 0o640 and stat.S_IMODE(os.stat(page).st_mode) == 0o640,
        (oct(os.stat(lst).st_mode), oct(os.stat(page).st_mode)))
    leg("F9 no temp file left in the folder",
        not [n for n in os.listdir(os.path.dirname(lst)) if n.startswith(".sweep-closed-")])

    # ---------------------------------------------------------------- second sweep moves nothing
    s_list, s_page = sha(lst), sha(page)
    code, out, err = run_cli(lst, page, "--apply")
    leg("S1 second sweep exits 0, 'nothing to move', both files byte-identical",
        code == 0 and "nothing to move" in out and sha(lst) == s_list and sha(page) == s_page, out + err)

    # ---------------------------------------------------------------- the write tool on the swept list
    W = [sys.executable, writer]
    def tool(*args):
        p = subprocess.run(W + list(args), capture_output=True, text=True)
        return p.returncode, p.stdout + p.stderr
    rc, o = tool("register", "close", "--vault", root, "--match", "[2026-01-10 09:00]", "--date", today,
                 "--status", "closed %s — test close on a swept list" % today)
    after2 = read(lst)
    sec2 = after2.split(b"\n## Closed\n", 1)[1].split(b"\n## Sources Used\n", 1)[0]
    leg("W1 the write tool's own `register close` closes an entry on the swept list: ok, the entry is the "
        "first under '## Closed', above the note", rc == 0 and o.startswith("ok register-close")
        and sec2.startswith(b"### [2026-01-10 09:00]") and note in sec2, o)
    rc_a, o_a = tool("register", "annotate", "--vault", root, "--match", "[2026-01-09 08:00]", "--kind",
                     "Recurrence", "--note", "seen again on a swept list", "--dry-run")
    rc_d, o_d = tool("register", "add", "--vault", root, "--date", today, "--surface", "s — t", "--symptom", "y",
                     "--cause", "c", "--why-not-fixed-now", "r", "--severity", "minor", "--status", "open — x",
                     "--dry-run")
    leg("W2 `register annotate` and `register add` (dry runs) read the swept list: both exit 0",
        rc_a == 0 and rc_d == 0 and o_a.startswith("dry-run") and o_d.startswith("dry-run"), o_a + o_d)
    code, out, err = run_cli(lst, page, "--apply")
    pg2 = read(page)
    leg("W3 the next sweep carries the newly closed entry over: 1 moved, now once on the page, the "
        "earlier page bytes its first bytes", code == 0 and "done: 1 entries moved" in out
        and pg2.startswith(pg) and pg2.count(b"### [2026-01-10 09:00]") == 1, out + err)

    # ---------------------------------------------------------------- no closed entries
    root, lst, page = fixture_vault(base, "empty", small_list(closed_body="\n"))
    s0 = sha(lst)
    code, out, err = run_cli(lst, page, "--apply")
    leg("E1 a list with no closed entries: exit 0, 'nothing to move', list byte-identical, no page",
        code == 0 and "nothing to move" in out and sha(lst) == s0 and not os.path.exists(page), out + err)

    # ---------------------------------------------------------------- refusals, nothing written
    def refusal(name, text, want, page_text=None, extra=()):
        root, lst, page = fixture_vault(base, name, text)
        if page_text is not None:
            with open(page, "w", encoding="utf-8", newline="") as h:
                h.write(page_text)
        m0 = manifest(root)
        code, out, err = run_cli(lst, page, "--apply", *extra)
        m1 = manifest(root)
        return code == 2 and out.startswith("refused:") and want in out and changed_paths(m0, m1) == [], out + err

    ok, o = refusal("noclosed", small_list(closed_line=""), "holds the line '## Closed' 0 times")
    leg("R1 '## Closed' missing: refused, exit 2, with the reason, nothing written", ok, o)
    ok, o = refusal("twoclosed", small_list(closed_line="## Closed\n## Closed\n"), "holds the line '## Closed' 2 times")
    leg("R2 '## Closed' twice: refused, nothing written", ok, o)
    swapped = small_list().replace("## Open\n", "## Openx\n", 1).replace("## Sources Used\n", "## Open\n\n## Sources Used\n")
    ok, o = refusal("above", swapped, "sits above its '## Open'")
    leg("R3 '## Closed' above '## Open': refused, nothing written", ok, o)
    ok, o = refusal("orphan", small_list(closed_body="A plain paragraph with no heading.\n\n" + CLOSED_BODY),
                    "belongs to no entry")
    leg("R4 a line under '## Closed' that belongs to no entry: refused, nothing written", ok, o)
    dup = CLOSED_BODY + "### [2026-01-08 07:00] closed one — fixed (minor)\n- **Status**: closed — again\n\n"
    ok, o = refusal("dup", small_list(closed_body=dup), "share the heading")
    leg("R5 two closed entries with one heading: refused, nothing written", ok, o)
    ok, o = refusal("fence", small_list(closed_body=CLOSED_BODY.replace("Observed in", "```\n## x\n```\nObserved in")),
                    "fence line")
    leg("R6 a fence inside the Closed section: refused, nothing written", ok, o)

    # the closed page already holds an entry with the same heading and other bytes
    root0, lst0, page0 = fixture_vault(base, "seed", small_list())
    run_cli(lst0, page0, "--apply")
    seeded = read(page0).decode()
    other = seeded.replace("- **Symptom**: s3\n", "- **Symptom**: s3, edited on the page\n")
    ok, o = refusal("otherbytes", small_list(), "already holds an entry headed like the one", page_text=other)
    leg("R7 the closed page holds one of the entries with other bytes: refused, nothing written", ok, o)
    # control: the same entry with the same bytes is the interrupted-run path, not a refusal
    root, lst, page = fixture_vault(base, "samebytes", small_list())
    with open(page, "w", encoding="utf-8", newline="") as h:
        h.write(seeded.split("### [2026-01-07]")[0])         # the page with only the first entry on it
    code, out, err = run_cli(lst, page, "--apply")
    pgs = read(page)
    leg("R7c control: the page already holds the first entry byte-identical: exit 0, it is not appended "
        "twice (heading once), the other two are appended", code == 0
        and "already on it, byte-identical, not appended again: 1" in out
        and pgs.count(b"### [2026-01-08 07:00]") == 1 and pgs.count(b"### [2026-01-06 06:0x]") == 1, out + err)
    ok, o = refusal("pagenonl", small_list(), "does not end with a line break", page_text=seeded.rstrip("\n"))
    leg("R8 a closed page with no final line break: refused, nothing written", ok, o)
    ok, o = refusal("pagehead", small_list(), "must be its last", page_text=seeded + "\n## Later\n")
    leg("R9 a closed page with a heading below its entries heading: refused, nothing written", ok, o)
    edited = small_list(closed_body=CLOSED_BODY + "Closed entries now go to [[known-issues-closed]] weekly.\n\n")
    ok, o = refusal("editednote", edited, "restore its opening words")
    leg("R10 an edited note line sitting inside an entry: refused, nothing written", ok, o)

    # links and grants
    root, lst, page = fixture_vault(base, "link", small_list())
    target = lst + ".real"
    os.rename(lst, target)
    os.symlink(target, lst)
    m0 = manifest(root)
    code, out, err = run_cli(lst, page, "--apply")
    leg("R11 the fault list is a symbolic link: refused, nothing written",
        code == 2 and "symbolic link" in out and changed_paths(m0, manifest(root)) == [], out + err)
    root, lst, page = fixture_vault(base, "hard", small_list())
    os.link(lst, lst + ".second")
    m0 = manifest(root)
    code, out, err = run_cli(lst, page, "--apply")
    leg("R12 the fault list has a second hard link: refused, nothing written",
        code == 2 and "second hard link" in out and changed_paths(m0, manifest(root)) == [], out + err)
    root, lst, page = fixture_vault(base, "grant", small_list())
    env = dict(os.environ)
    env["LLM_WIKI_LANE_WRITES"] = os.path.join(base, "elsewhere")
    m0 = manifest(root)
    code, out, err = run_cli(lst, page, "--apply", env=env)
    leg("R13 inside a helper whose write grant does not cover the files: refused, nothing written",
        code == 2 and "outside this helper's write grants" in out and changed_paths(m0, manifest(root)) == [], out + err)
    env["LLM_WIKI_LANE_WRITES"] = root
    code, out, err = run_cli(lst, page, "--apply", env=env)
    leg("R13c control: a grant covering both files: the sweep runs", code == 0 and "done: 3" in out, out + err)

    # ---------------------------------------------------------------- the fault list changes mid-run
    root, lst, page = fixture_vault(base, "mid1", small_list())
    other_writer = small_list().replace("- **Symptom**: s\n", "- **Symptom**: s, edited by another writer\n")
    def at_planned(name):
        if name == "planned":
            with open(lst, "w", encoding="utf-8", newline="") as h:
                h.write(other_writer)
    mod.checkpoint = at_planned
    code, out = run_inproc(mod, lst, page, "--apply")
    leg("M1 the fault list changes after the read, before any write: refused (exit 2), no page, the list "
        "exactly as the other writer left it", code == 2 and "changed since this run read it" in out
        and not os.path.exists(page) and read(lst) == other_writer.encode(), out)
    root, lst, page = fixture_vault(base, "mid2", small_list())
    def at_page(name):
        if name == "page-written":
            with open(lst, "w", encoding="utf-8", newline="") as h:
                h.write(other_writer)
    mod.checkpoint = at_page
    code, out = run_inproc(mod, lst, page, "--apply")
    pg_mid = read(page) if os.path.exists(page) else b""
    leg("M2 the fault list changes after the page is written: refused (exit 3), the page holds the 3 "
        "entries, the list exactly as the other writer left it (duplicate, never a loss)",
        code == 3 and "run the sweep again" in out and heads(pg_mid.split(b"## Closed entries\n")[-1]) == 3
        and read(lst) == other_writer.encode(), out)
    mod.checkpoint = lambda name: None
    code, out = run_inproc(mod, lst, page, "--apply")
    fin, pgf = read(lst), read(page)
    leg("M3 run again after M2: exit 0, 3 already on the page and not appended twice, each heading once, "
        "the other writer's change kept on the list", code == 0
        and "already on it, byte-identical, not appended again: 3" in out and pgf == pg_mid
        and all(pgf.count(k) == 1 for k in (b"### [2026-01-08 07:00]", b"### [2026-01-07]", b"### [2026-01-06 06:0x]"))
        and b"edited by another writer" in fin and reconstruct(fin, pgf) == other_writer.encode(), out)

    # ---------------------------------------------------------------- a folder that refuses hard links
    root, lst, page = fixture_vault(base, "nolink", small_list())
    original = read(lst)
    real_link = mod.os.link
    def refuse_link(src, dst):
        raise PermissionError(1, "Operation not permitted (planted: this folder refuses hard links)")
    mod.os.link = refuse_link
    try:
        code, out = run_inproc(mod, lst, page, "--apply")
    finally:
        mod.os.link = real_link
    leg("L1 where the folder refuses hard links, the page is still created (exclusive claim, then a "
        "rename over it): exit 0, the page whole with the list's mode, nothing lost, no temp file", code == 0
        and reconstruct(read(lst), read(page)) == original
        and stat.S_IMODE(os.stat(page).st_mode) == stat.S_IMODE(os.stat(lst).st_mode)
        and not [n for n in os.listdir(os.path.dirname(lst)) if n.startswith(".sweep-closed-")], out)
    root, lst, page = fixture_vault(base, "nolink2", small_list())
    def refuse_link_and_race(src, dst):
        with open(dst, "w") as h:
            h.write("another writer's page\n")
        raise PermissionError(1, "Operation not permitted (planted)")
    mod.os.link = refuse_link_and_race
    try:
        code, out = run_inproc(mod, lst, page, "--apply")
    finally:
        mod.os.link = real_link
    leg("L2 the same folder, with a page appearing just before the claim: refused (exit 2), the other "
        "page kept, the list unchanged, no temp file", code == 2 and "appeared since this run looked" in out
        and read(page) == b"another writer's page\n" and read(lst) == small_list().encode()
        and not [n for n in os.listdir(os.path.dirname(lst)) if n.startswith(".sweep-closed-")], out)

    # ---------------------------------------------------------------- a disk error at either write
    root, lst, page = fixture_vault(base, "enospc1", small_list())
    original = read(lst)
    real_mkstemp = mod.tempfile.mkstemp
    def no_space(*a, **k):
        raise OSError(28, "No space left on device (planted)")
    mod.tempfile.mkstemp = no_space
    try:
        code, out = run_inproc(mod, lst, page, "--apply")
    finally:
        mod.tempfile.mkstemp = real_mkstemp
    leg("O1 a disk error at the closed page's write: one line, exit 2, the list unchanged, no page",
        code == 2 and out.strip().splitlines()[-1].startswith("refused:") and "No space left" in out
        and "the fault list is unchanged" in out and read(lst) == original
        and not os.path.exists(page), out)
    root, lst, page = fixture_vault(base, "enospc2", small_list())
    original = read(lst)
    real_replace = mod.os.replace
    def no_space_replace(src, dst):
        raise OSError(28, "No space left on device (planted)")
    mod.os.replace = no_space_replace
    try:
        code, out = run_inproc(mod, lst, page, "--apply")
    finally:
        mod.os.replace = real_replace
    pg_half = read(page) if os.path.exists(page) else b""
    leg("O2 a disk error at the fault list's write, after the page was created: exit 3, the page holds the "
        "entries, the list unchanged, no temp file", code == 3 and "run the sweep again" in out
        and read(lst) == original and heads(pg_half.split(b"## Closed entries\n")[-1]) == 3
        and not [n for n in os.listdir(os.path.dirname(lst)) if n.startswith(".sweep-closed-")], out)
    code, out = run_inproc(mod, lst, page, "--apply")
    leg("O3 run again after O2: exit 0, nothing appended twice, nothing lost",
        code == 0 and "not appended again: 3" in out and read(page) == pg_half
        and reconstruct(read(lst), read(page)) == original, out)

    # ---------------------------------------------------------------- the lock is the write tool's
    root, lst, page = fixture_vault(base, "lock", small_list())
    seen = {}
    def at_planned_lock(name):
        if name == "planned":
            t0 = time.monotonic()
            p = subprocess.run(W + ["register", "annotate", "--vault", root, "--match", "[2026-01-09 08:00]",
                                    "--kind", "Recurrence", "--note", "during the sweep"],
                               capture_output=True, text=True)
            seen["rc"], seen["out"], seen["s"] = p.returncode, p.stdout + p.stderr, time.monotonic() - t0
    mod.checkpoint = at_planned_lock
    code, out = run_inproc(mod, lst, page, "--apply")
    mod.checkpoint = lambda name: None
    leg("K1 while the sweep holds its lock, the write tool's `register annotate` on the same folder waits "
        "and refuses (it holds the same lock); the sweep then completes", code == 0
        and seen.get("rc") == 2 and "held the lock" in seen.get("out", "") and seen.get("s", 0) >= 5, (seen, out))
    import fcntl
    root2, lst2, page2 = fixture_vault(base, "lock2", small_list())
    holder = os.open(os.path.dirname(lst2), os.O_RDONLY)
    fcntl.flock(holder, fcntl.LOCK_EX)
    mod.LOCK_WAIT = 0.5
    m0 = manifest(root2)
    code, out = run_inproc(mod, lst2, page2, "--apply")
    os.close(holder)
    mod.LOCK_WAIT = 10.0
    leg("K2 a lock held by another writer: the sweep refuses after its wait, nothing written",
        code == 2 and "held the lock" in out and changed_paths(m0, manifest(root2)) == [], out)

    # ---------------------------------------------------------------- --keep-from
    root, lst, page = fixture_vault(base, "keep", small_list())
    original = read(lst)
    code, out, err = run_cli(lst, page, "--apply", "--keep-from", "2026-01-07")
    after, pg = read(lst), read(page)
    sec = after.split(b"\n## Closed\n", 1)[1]
    leg("KF1 --keep-from 2026-01-07: the two entries dated on or after it stay under the note in their "
        "order; the one dated 2026-01-06 moves (with the one-liners inside its span)", code == 0
        and "kept on the list (--keep-from): 2 entries" in out
        and sec.startswith(note) and sec.index(b"### [2026-01-08 07:00]") < sec.index(b"### [2026-01-07]")
        and b"### [2026-01-06 06:0x]" not in after and pg.count(b"### [2026-01-06 06:0x]") == 1, out + err)
    leg("KF2 nothing lost with --keep-from: headings add up, and the kept entries then the page's entries "
        "join back to the original section byte for byte",
        heads(original) == heads(after) + heads(pg.split(b"## Closed entries\n")[1])
        and CLOSED_BODY.encode() == sec.split(b"## Sources Used\n")[0][sec.index(b"\n") + 2:]
        + pg.split(b"## Closed entries\n")[1], (heads(original), heads(after)))
    code, out, err = run_cli(lst, page, "--apply")
    pg2 = read(page)
    leg("KF3 a later sweep without --keep-from takes the kept entries; each heading once on the page",
        code == 0 and "done: 2 entries moved" in out and pg2.startswith(pg)
        and all(pg2.count(k) == 1 for k in (b"### [2026-01-08 07:00]", b"### [2026-01-07]", b"### [2026-01-06 06:0x]")), out + err)

    # ---------------------------------------------------------------- hand-written one-line entries
    # The list's rules let a session close an entry by hand "as a dated one-liner" under `## Closed`
    # (the fault list's line 17; deep-lint's register review). After a first sweep such a line stands
    # outside every heading's span (above the entries, or below the note): it moves as its own entry,
    # and on the page it follows another entry. Expected bytes are written out here, not taken from
    # the program.
    note_text = mod.note_line("known-issues-closed").decode("utf-8")
    R_TEXT = "### [2026-01-12 10:00] closed by the tool — register close (minor)\n- **Status**: closed 2026-01-12 — fixed\n\n"
    OLD_TEXT = "### [2026-01-03 05:00] old surface — closed long ago (minor)\n- **Status**: closed 2026-01-03 — fixed\n\n"
    TOP_ONE = "- [2026-01-13] top surface — closed by hand above the entries, as a dated one-liner\n\n"
    END_ONE = ("- **[2026-01-14] end surface — closed by hand** — closed 2026-01-14: fixed\n"
               "- [2026-01-14] a second hand-closed one-liner under it\n\n")
    swept_list = small_list(closed_body=note_text + "\n")

    def hand_fixture(name, body):
        root, lst, page = fixture_vault(base, name, small_list())
        run_cli(lst, page, "--apply")                  # the first sweep: the page exists, 3 entries on it
        with open(lst, "w", encoding="utf-8", newline="") as h:
            h.write(small_list(closed_body=body))
        return root, lst, page, read(page)

    root, lst, page, pg0 = hand_fixture("hand1", TOP_ONE + R_TEXT + note_text + "\n" + END_ONE)
    code, out, err = run_cli(lst, page, "--apply")
    leg("H1 a later sweep with hand-written one-liners above the entries and below the note: exit 0, 3 "
        "moved, the page is its old bytes then exactly those blocks in their order, the list exactly as "
        "after a first sweep", code == 0 and "done: 3 entries moved" in out
        and read(page) == pg0 + (TOP_ONE + R_TEXT + END_ONE).encode() and read(lst) == swept_list.encode(),
        out + err)
    s_list, s_page = sha(lst), sha(page)
    code, out, err = run_cli(lst, page, "--apply")
    leg("H2 the sweep after H1 moves nothing; both files byte-identical",
        code == 0 and "nothing to move" in out and sha(lst) == s_list and sha(page) == s_page, out + err)

    root, lst, page, pg0 = hand_fixture("hand3", TOP_ONE + R_TEXT + note_text + "\n" + END_ONE)
    real_replace = mod.os.replace
    calls = []
    def second_replace_fails(src, dst):
        calls.append(dst)
        if len(calls) == 2:                            # the page's rename went through; the list's fails
            raise OSError(28, "No space left on device (planted)")
        return real_replace(src, dst)
    mod.os.replace = second_replace_fails
    try:
        code, out = run_inproc(mod, lst, page, "--apply")
    finally:
        mod.os.replace = real_replace
    half = read(page)
    code2, out2 = run_inproc(mod, lst, page, "--apply")
    leg("H3 interrupted after the page write (exit 3), the re-run finds the 3 blocks, one-liners "
        "included, already on the page and appends nothing twice; the list then as after a first sweep",
        code == 3 and half == pg0 + (TOP_ONE + R_TEXT + END_ONE).encode() and code2 == 0
        and "already on it, byte-identical, not appended again: 3" in out2 and read(page) == half
        and read(lst) == swept_list.encode(), out + out2)

    root, lst, page, pg0 = hand_fixture("hand4", R_TEXT + OLD_TEXT + note_text + "\n" + END_ONE)
    code, out, err = run_cli(lst, page, "--apply", "--keep-from", "2026-01-12")
    kept_list = small_list(closed_body=note_text + "\n" + R_TEXT + END_ONE)
    leg("H4 --keep-from with a kept entry above the note and a kept hand-written one-liner below it: "
        "exit 0, the old entry moved, the two kept in their order under the note",
        code == 0 and "kept on the list (--keep-from): 2 entries" in out and read(lst) == kept_list.encode()
        and read(page) == pg0 + OLD_TEXT.encode(), out + err)
    code, out, err = run_cli(lst, page, "--apply")
    leg("H4b the next sweep without --keep-from takes the kept entry and the one-liner (now inside its "
        "span) as one block: exit 0, nothing lost, nothing twice", code == 0 and "done: 1 entries moved" in out
        and read(page) == pg0 + (OLD_TEXT + R_TEXT + END_ONE).encode() and read(lst) == swept_list.encode(),
        out + err)

    dup_body = (R_TEXT.replace("\n\n", "\n- [2026-01-13] a line copied word for word\n\n", 1) + note_text + "\n"
                + "- [2026-01-13] a line copied word for word\n")
    ok, o = refusal("hand5", small_list(closed_body=dup_body), "repeats the one-line entry")
    leg("H5 a hand-written one-liner whose line also stands inside another entry: refused, the line "
        "named, nothing written", ok and "line " in o, o)
    ok, o = refusal("hand6", small_list(closed_body=note_text + "\n" + "Closed by hand: the thing was fixed.\n"),
                    "belongs to no entry")
    leg("H6 an undated hand-written line below the note: refused with its line number and text, nothing "
        "written", ok and "Closed by hand: the thing was fixed." in o, o)

    # ---------------------------------------------------------------- the write tool's one-stamp check
    # Not a fault of the sweep: the live `register add` reads stamps from the fault list only until
    # diffs/vault-writes.diff is installed, which makes it read the closed page too. G1 runs the live
    # tool and expects whichever behaviour its source says it has; G2 runs the staged patched copy.
    patched_live = b"known-issues-closed" in read(writer)
    staged = os.path.join(HERE, "diffs", "new", "vault-writes", "vault-writes.py")
    for attempt in range(3):
        hm = time.strftime("%H:%M")
        planted = small_list(closed_body="### [%s %s] planted — closed this minute (minor)\n- **Status**: closed\n\n"
                             % (today, hm) + CLOSED_BODY)
        root, lst, page = fixture_vault(base, "stamp%d" % attempt, planted)
        add = ["register", "add", "--vault", root, "--date", today, "--surface", "s — t", "--symptom", "y",
               "--cause", "c", "--why-not-fixed-now", "r", "--severity", "minor", "--status", "open — x", "--dry-run"]
        rc1, o1 = tool(*add)
        run_cli(lst, page, "--apply")
        rc2, o2 = tool(*add)
        p3 = subprocess.run([sys.executable, "-B", staged] + add, capture_output=True, text=True) \
            if os.path.isfile(staged) else None
        if time.strftime("%H:%M") == hm:
            break
    bare, suffixed = "[%s %s]" % (today, hm), "[%s %s b]" % (today, hm)
    if patched_live:
        leg("G1 the live write tool reads the closed page (vault-writes.diff installed): after a sweep "
            "`register add` still suffixes the swept stamp (%s)" % suffixed,
            rc1 == 0 and rc2 == 0 and suffixed in o1 and suffixed in o2, o1 + o2)
    else:
        leg("G1 (gap shown; vault-writes.diff not installed) before a sweep `register add` would suffix a "
            "stamp a closed entry holds (%s); after it, the stamp is free on the list and it would write "
            "the bare stamp the closed page holds" % suffixed,
            rc1 == 0 and rc2 == 0 and suffixed in o1 and bare in o2 and suffixed not in o2, o1 + o2)
    if p3 is not None:
        leg("G2 the staged patched write tool (diffs/new) after the same sweep suffixes the swept stamp (%s)"
            % suffixed, p3.returncode == 0 and suffixed in p3.stdout, p3.stdout + p3.stderr)
    else:
        leg("G2 no staged patched write tool beside the suite: the live tool is the patched one, which G1 ran",
            patched_live, "the live write tool lacks vault-writes.diff and none is staged at %s" % staged)

    # ---------------------------------------------------------------- the real fault list, as a copy
    root, lst, page = fixture_vault(base, "real", "")
    shutil.copyfile(real, lst)
    original = read(lst)
    m0 = manifest(root)
    code, out, err = run_cli(lst, page)
    leg("Q1 real copy, dry run: exit 0, writes nothing", code == 0 and changed_paths(m0, manifest(root)) == [], out + err)
    print("    real copy, dry run:\n" + "".join("      " + l + "\n" for l in out.splitlines()))
    code, out, err = run_cli(lst, page, "--apply")
    after, pg = read(lst), read(page)
    print("    real copy, first sweep:\n" + "".join("      " + l + "\n" for l in out.splitlines()))
    leg("Q2 real copy, first sweep: exit 0; independent reconstruction gives the original byte for byte",
        code == 0 and reconstruct(after, pg) == original, out + err)
    i = after.index(b"\n## Closed\n") + len(b"\n## Closed\n")
    noteline = after[i:after.index(b"\n", i) + 1]
    moved_b = len(pg.split(b"## Closed entries\n")[1])
    print("    real copy, independent sums: %d bytes before + %d note line and blank = %d after + %d moved; "
          "headings %d before = %d after + %d on the page" % (len(original), len(noteline) + 1, len(after), moved_b,
          heads(original), heads(after), heads(pg.split(b"## Closed entries\n")[1])))
    leg("Q3 real copy: headings before = list after + page; bytes before + note line and blank = list "
        "after + moved", heads(original) == heads(after) + heads(pg.split(b"## Closed entries\n")[1])
        and len(original) + len(noteline) + 1 == len(after) + moved_b, (len(original), len(after), len(pg)))
    s_list, s_page = sha(lst), sha(page)
    code, out, err = run_cli(lst, page, "--apply")
    leg("Q4 real copy, second sweep: nothing to move, both byte-identical",
        code == 0 and "nothing to move" in out and sha(lst) == s_list and sha(page) == s_page, out + err)
    first_open = [l for l in after.decode().split("\n## Open\n", 1)[1].split("\n") if l.startswith("### [")][0]
    match = first_open[4:first_open.index("]") + 1]
    rc, o = tool("register", "close", "--vault", root, "--match", match, "--date", today,
                 "--status", "closed %s — test close on the swept real copy" % today)
    after2 = read(lst)
    sec2 = after2.split(b"\n## Closed\n", 1)[1]
    leg("Q5 real copy: the write tool's `register close` closes the first open entry under '## Closed' of "
        "the swept list (%s)" % match, rc == 0 and sec2.startswith(first_open.encode()), o)
    code, out, err = run_cli(lst, page, "--apply")
    leg("Q6 real copy: the next sweep carries it over (1 moved), the page grows only at its end",
        code == 0 and "done: 1 entries moved" in out and read(page).startswith(pg), out + err)


if __name__ == "__main__":
    sys.exit(main())
