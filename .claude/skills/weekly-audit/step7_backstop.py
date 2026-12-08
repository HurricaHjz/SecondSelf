#!/usr/bin/env python3
"""The approvals list: the weekly review's report on the output skill's Step 7. Reports to stdout only;
writes nothing.

Usage: step7_backstop.py VAULT [--control REL] [--drift] [--show]
       step7_backstop.py --help
Step 7 keeps its record of each approved text beside the file, not in it: one line in the register
VAULT/output/approvals.md, in one form, for a deliverable of any type (Markdown, LaTeX, PDF, an image):
  - **Approved YYYY-MM-DD HH:MM (owner, <locator>):** `<path>`, sha256 <first 12 hex of the file's bytes>[, commit <id>]; facts on <page>, <section>[; held for their yes: <subjects>][; gone YYYY-MM-DD (<where>)].
Where the owner says a deliverable the list names is not an approved text, the session writes in the same
register one line in a second form, a line of its own and no list item, never read as a record (no facts,
no hold; never counted as a register line, nor listed under B, D, E or F):
  **Not an approved text YYYY-MM-DD HH:MM (owner, <locator>):** `<path>`, sha256 <first 12 hex of the file's bytes>.
The weekly list names five conditions, each with an action that clears it:
  A  NO RECORD     a deliverable whose first 12 lines record a sending, a submission or an approval of a
                   final text (the census's strong pattern; .md and .tex, the text types the census reads)
                   and that no register line names (clears: a register line in the first form above that
                   names the file, which Step 7 writes, or, for a file the owner says is not an approved
                   text, a line in the second form that names it with the sha256 of its bytes; once the
                   file's bytes change from that sha256, its row returns, since the text has changed);
  B  HELD          a register line still carrying `held for their yes: <subjects>` (clears: the hold
                   taken off the line, as the owner's answer to it sets);
  D  NO SHA        a register line that records no sha256 (clears: the line repaired);
  E  GONE          a register line whose file is no longer at its path and that does not say so
                   (clears: `; gone <date> (<where>)` added to the line);
  F  OFF FORM      a register line that starts like a record (a list item opening `Approved`, in any
                   case and with or without its bold) or like a line of the second form, or that carries
                   a hold or, as a list item, a sha256, and that fails its form above: listed, never
                   skipped, so a fact held on it still comes back (clears: the line rewritten in its form).
--drift adds, on demand and outside the weekly list, the register lines whose file's bytes no longer match
their sha256: standing artefacts are edited in place by design, so a change is not a fault to list weekly.
--show prints each listed line as <condition> TAB <path> TAB <detail> (an off-form line's path is the
first backticked text on it, or - where it has none). A run that reads lines of the second form adds
` · not approved <n>` to its summary, and only then.
Every run first checks its own reading in memory: the strong pattern must catch a planted sending and
pass a planted draft, the record form must parse a planted line with its sha256, a hold and a gone
mark, a planted line off the form must be listed, its hold read in any case, and a planted line of the
second form must be read by its path and sha256 (a check that prints nothing unless it fails); a control
not caught is PROBE FAILED, so a pattern or a form that has stopped matching cannot report a clean week. --control REL adds a deliverable of the vault itself that must be listed under A or
B, for a run that wants a live control as well.
Exit 0 when it could read everything (whatever it lists); 2 PROBE FAILED on a missing folder, a register
or deliverable it could not read (`<file> could not be read (<reason>)`, never a summary), nothing
scanned, an unknown option, or a control not caught. The strong pattern is the census's
(approved_census.py), set by judgement on the census of 25 November 2026.
"""
import hashlib
import os
import re
import sys

STRONG = re.compile(r"final text approved|text approved by|approved by \w+ on|approved (the|its|this) final|sent on \d|\bsent to\b|submitted on|ready to submit|status[^:]*:\*?\*? *final\b", re.I)
RECORD = re.compile(r"^- \*\*Approved \d{4}-\d{2}-\d{2} \d{2}:\d{2} \(owner, [^)]*\):\*\* `([^`]+)`(.*)$")
SHA = re.compile(r"^, sha256 ([0-9a-f]{12})\b")
HELD = re.compile(r"held for their yes: ([^.;]+)", re.I)
# What starts like a record: a list item opening `Approved` (any case, bold or not), or `Approved` and a
# date with no list marker. A line that does, or that carries a hold or (as a list item) a sha256, and
# fails RECORD is off the form (F).
STARTS = re.compile(r"^\s*(?:(?:[-*+]|\d+[.)])\s+(?:\*\*|__)?\s*approved\b|(?:\*\*|__)?\s*approved\s+\d)", re.I)
ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
TICKED = re.compile(r"`([^`]+)`")
GONE = re.compile(r"; gone \d{4}-\d{2}-\d{2}")
# The second form: a file the owner says is not an approved text. A line of its own, no list item, so that no
# reader of the register (this list, or a grader that checks every list item against the record form) reads
# it as a record; a line that starts like it and fails its form is off the form (F).
NOT_APPROVED = re.compile(r"^\*\*Not an approved text \d{4}-\d{2}-\d{2} \d{2}:\d{2} \(owner, [^)]*\):\*\* `([^`]+)`, sha256 ([0-9a-f]{12})\.?\s*$")
NOT_STARTS = re.compile(r"^\s*(?:(?:[-*+]|\d+[.)])\s+)?(?:\*\*|__)?\s*not an approved text\b", re.I)
REGISTER = os.path.join("output", "approvals.md")
OPTIONS = ("--control", "--drift", "--show")
# The in-memory controls: a planted sending, a planted draft, a planted register line and one off the form.
PLANTED_SENT = "**Status 2026-01-05:** final, sent to the admissions team."
PLANTED_DRAFT = "A draft for the owner's review; nothing approved yet."
PLANTED_LINE = ("- **Approved 2026-01-05 09:30 (owner, a planted locator):** `output/planted.md`, sha256 "
                "0123456789ab; facts on the profile page, Profile; held for their yes: a planted subject; "
                "gone 2026-01-06 (a planted place).")
PLANTED_OFF = ("- **Approved 2026-01-05 (owner, a planted locator):** `output/planted.md`, sha256 0123456789ab; "
               "facts on the profile page, Profile; Held for their yes: a planted subject.")
PLANTED_NOT = "**Not an approved text 2026-01-05 09:40 (owner, a planted locator):** `output/planted.md`, sha256 0123456789ab."


def fail(m):
    print(f"PROBE FAILED: {m}")
    sys.exit(2)


def unreadable(rel, e):
    """PROBE FAILED for a file this run must read and cannot (bytes that are not UTF-8, no permission, ...)."""
    fail(f"{rel} could not be read ({e.strerror if isinstance(e, OSError) and e.strerror else e})")


def file_sha(path, rel):
    try:
        with open(path, "rb") as h:
            return hashlib.sha256(h.read()).hexdigest()[:12]
    except OSError as e:
        unreadable(rel, e)


def read_line(line):
    """('record', path, rest) for a register line in the form; ('not', path, sha256) for a line in the
    second form; ('off', path or None, line) for one that starts like either, or carries a hold or a
    sha256, and fails its form; None for any other line."""
    m = RECORD.match(line)
    if m:
        return ("record", m.group(1), m.group(2))
    n = NOT_APPROVED.match(line)
    if n:
        return ("not", n.group(1), n.group(2))
    if STARTS.match(line) or HELD.search(line) or (ITEM.match(line) and "sha256" in line.lower()) or NOT_STARTS.match(line):
        t = TICKED.search(line)
        return ("off", t.group(1) if t else None, line)
    return None


def controls():
    """[(name, caught)] for the reading this run relies on, checked on planted text."""
    m = RECORD.match(PLANTED_LINE)
    rest = m.group(2) if m else ""
    h = HELD.search(rest)
    off = read_line(PLANTED_OFF)
    oh = HELD.search(PLANTED_OFF)
    return [
        ("the strong pattern catches a planted sending", bool(STRONG.search(PLANTED_SENT))),
        ("the strong pattern passes a planted draft", not STRONG.search(PLANTED_DRAFT)),
        ("the record form parses a planted line", bool(m) and m.group(1) == "output/planted.md"),
        ("its sha256 is read", bool(SHA.match(rest)) and SHA.match(rest).group(1) == "0123456789ab"),
        ("its hold is read", bool(h) and h.group(1).strip() == "a planted subject"),
        ("its gone mark is read", bool(GONE.search(rest))),
        ("a planted line off the form is listed as off form", bool(off) and off[0] == "off" and read_line(PLANTED_LINE)[0] == "record"),
        ("a hold is read in any case", bool(oh) and oh.group(1).strip() == "a planted subject"),
    ]


args = sys.argv[1:]
if "--help" in args or "-h" in args:
    print(__doc__.strip())
    sys.exit(0)
vault = args[0] if args and not args[0].startswith("--") else fail("no vault given")
rest_args = args[1:]
i = 0
while i < len(rest_args):
    if rest_args[i] not in OPTIONS:
        fail(f"unknown option {rest_args[i]!r} (the options are {', '.join(OPTIONS)} and --help)")
    i += 2 if rest_args[i] == "--control" else 1
if "--control" in args and args.index("--control") + 1 >= len(args):
    fail("--control names no deliverable")
control = args[args.index("--control") + 1] if "--control" in args else None
drift, show = "--drift" in args, "--show" in args
checked = controls()
missed = [name for name, caught in checked if not caught]
if missed:
    fail("in-memory control not caught: " + "; ".join(missed))
if read_line(PLANTED_NOT) != ("not", "output/planted.md", "0123456789ab"):   # silent unless it fails
    fail("in-memory control not caught: a planted line of the second form is read by its path and sha256")
out_dir = os.path.join(vault, "output")
if not os.path.isdir(out_dir):
    fail(f"no folder {out_dir}")
rows = []   # (condition, path, detail)
records, last, offs, nots = [], {}, [], {}
reg = os.path.join(vault, REGISTER)
if os.path.isfile(reg):
    try:
        with open(reg, encoding="utf-8") as h:
            reg_text = h.read()
    except (OSError, UnicodeDecodeError) as e:
        unreadable(REGISTER, e)
    for n, l in enumerate(reg_text.splitlines(), 1):
        got = read_line(l)
        if got is None:
            continue
        kind, path, rest = got
        if kind == "off":
            offs.append((n, path, rest))
            continue
        if kind == "not":
            nots.setdefault(path, []).append((n, rest))
            continue
        records.append((n, path, rest))
        last[path] = (n, rest)
recorded = {p for _, p, _ in records}
scanned = 0
for root, dirs, files in os.walk(out_dir):
    rel_root = os.path.relpath(root, vault)
    dirs[:] = sorted(x for x in dirs if not (rel_root == "output" and x in ("reports", "temp")))
    for f in sorted(files):
        if not f.endswith((".md", ".tex")) or f == "README.md" or os.path.join(root, f) == reg:
            continue
        rel = os.path.relpath(os.path.join(root, f), vault)
        scanned += 1
        try:
            with open(os.path.join(root, f), encoding="utf-8", errors="replace") as h:
                head = [next(h, "") for _ in range(12)]
        except OSError as e:
            unreadable(rel, e)
        if rel not in recorded and any(STRONG.search(l) for l in head):
            said = nots.get(rel)
            if said:              # the owner said it is not an approved text: cleared while its bytes are those
                now = file_sha(os.path.join(root, f), rel)
                if any(digest == now for _n, digest in said):
                    continue
                rows.append(("A", rel, "a sending or approval recorded in the file, no register line; its not-approved line's "
                             f"sha256 no longer matches its bytes ({', '.join(f'{REGISTER}:{k}' for k, _d in said)})"))
                continue
            rows.append(("A", rel, "a sending or approval recorded in the file, no register line"))
if not scanned:
    fail("no deliverable scanned")
for n, path, rest in records:
    where = f"{REGISTER}:{n}"
    h = HELD.search(rest)
    if h and h.group(1).strip():
        rows.append(("B", path, f"held for their yes: {h.group(1).strip()} ({where})"))
    s = SHA.match(rest)
    if not s:
        rows.append(("D", path, f"the register line records no sha256 ({where})"))
    if not os.path.exists(os.path.join(vault, path)) and not GONE.search(rest):
        rows.append(("E", path, f"no longer at its path, and the line does not say so ({where})"))
for n, path, text in offs:
    h = HELD.search(text)
    rows.append(("F", path or "-", f"a line that starts like a record, or carries a hold or a sha256, and fails the form ({REGISTER}:{n})"
                 + (f"; it holds for their yes: {h.group(1).strip()}" if h else "") + f": {text.strip()[:160]}"))
if drift:
    for path, (n, rest) in sorted(last.items()):
        s = SHA.match(rest)
        full = os.path.join(vault, path)
        if s and os.path.isfile(full) and file_sha(full, path) != s.group(1):
            rows.append(("drift", path, f"bytes now {file_sha(full, path)}, approved {s.group(1)} ({REGISTER}:{n})"))
if control and not any(r[1] == control and r[0] in "AB" for r in rows):
    fail(f"control {control} is not listed")
counts = {c: sum(1 for r in rows if r[0] == c) for c in ("A", "B", "D", "E", "F", "drift")}
n_not = sum(len(v) for v in nots.values())
print(f"deliverables scanned {scanned} · register lines {len(records)} · no record {counts['A']} · held {counts['B']} · no sha256 {counts['D']} · gone unsaid {counts['E']} · off form {counts['F']}"
      + (f" · not approved {n_not}" if n_not else "") + (f" · changed since approval (on demand) {counts['drift']}" if drift else ""))
print(f"controls {len(checked)}/{len(checked)} caught in memory: " + "; ".join(name for name, _c in checked))
if control:
    print(f"control+ {control}: listed")
if show:
    for c, p, d in rows:
        print(f"{c}\t{p}\t{d}")
