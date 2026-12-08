#!/usr/bin/env python3
"""grants-ledger.py: what each helper's brief granted, one row per helper, read from the kept brief copies
a run record names; and a warning line for every brief whose GRANTS block is missing, in the old free
form, short of a field or of its Bounds line, or unreadable. Stdout only: it opens every file read-only
and writes none.

usage:
  grants-ledger.py --run RUN [--run RUN ...]          the record <store>/spawn-records/RUN.jsonl
  grants-ledger.py --record FILE [--record FILE ...]   a record file by path
  grants-ledger.py --brief FILE [--brief FILE ...]     briefs by path, e.g. one about to be sent
The store is $LLM_WIKI_STORE, else ~/.llm-wiki, as lane.py reads it.

Rows. One per `lane-open` line of the record, read from its `brief_copy` (the copy lane.py keeps in the
lane's input folder). A resumed pass (`lane-resumed`) adds no row. Each row gives the block's fields,
each whole, the Bounds line, and the block's other lines (read and write grants, free text).
Helpers spawned in-session keep no brief copy and are not listed: the ledger covers the record's lanes only.

The block. A line that opens with GRANTS, outside fenced code, opens it; it runs to the first blank line
after its first non-blank line. A GRANTS inside a fence counts as absent. Where a brief holds several
blocks, the one with the most fields is read. The fields are list lines inside it, in two shapes:
  given shape (option (a) of D3, 1 December 2026), what a brief carries now:
    - Given: / - Pushed: / - Held by the reviewer: / - Left out on purpose: / - Second seat:
    and, under DECISIONS, the Bounds line `Bounds: ...` (the hard limits, each with its source)
  the shape of 13 November 2026, which a kept copy may carry:
    - Bounds: / - Pushed: / - Held by the reviewer: / - Left out on purpose: / - Second seat:
A block with `- Bounds:` and no `- Given:` is the 13 November shape. In a --run or --record listing such a
kept copy is read as that shape, complete with its own five fields; a brief named by --brief is one about
to be sent, so in that shape it lacks Given and the Bounds line. Every other block is read in the given
shape. The Bounds line is read inside DECISIONS: from a line opening with DECISIONS, outside fenced code,
to the next section heading (a line of capitals alone, or one followed by a parenthesis, such as
`VERIFICATION` or `SCOPE (read-only)`) or fence; an indented line continues it.
A field or Bounds line with no text after its colon, or still holding a template slot, counts as missing.

Warnings (one line each, never silence): "no GRANTS line"; "old form" (a block with none of the five fields);
"lacks <fields>"; "holds a `- Bounds:` line" (a given-shape GRANTS with its limits still inside, beside the
Bounds line: half converted); "cannot read" (the copy, or a record line); "no brief copy recorded".

Every run first reads the planted briefs built into this file and checks the result (the positive
control for a run that prints no warning); a mismatch is a broken premise.

Exit: 0 every row complete (a kept copy of 13 November complete in its own shape); 1 at least one warning;
2 PROBE FAILED (a missing or unreadable record, a record with no lane-open line, a bad argument, the
built-in control failing).
"""
import json
import os
import re
import sys

GIVEN_FIELDS = ("Given", "Pushed", "Held by the reviewer", "Left out on purpose", "Second seat")
NOV13_FIELDS = ("Bounds", "Pushed", "Held by the reviewer", "Left out on purpose", "Second seat")
LABELS = ("Given", "Bounds", "Pushed", "Held by the reviewer", "Left out on purpose", "Second seat")
BOUNDS_LINE = "Bounds line"
OPEN_RX = re.compile(r"^(?:#{1,6}\s+)?(?:\*\*)?GRANTS\b")
DECISIONS_RX = re.compile(r"^(?:#{1,6}\s+)?(?:\*\*)?DECISIONS\b")
# A section heading that ends DECISIONS: capitals alone on the line, or followed by a parenthesis.
# A `LABEL: text` line (RUBRIC:, CONTROL+:) is content, never a heading.
HEADING_RX = re.compile(r"^(?:#{1,6}\s+)?(?:\*\*)?[A-Z][A-Z0-9+]{2,}(?: [A-Z0-9+]+)*(?:\*\*)?\s*(?:\(.*)?$")
FENCE_RX = re.compile(r"^ {0,3}(`{3,}|~{3,})")
FIELD_RX = re.compile(r"^\s*[-*]\s+(?:\*\*)?(%s)(?:\*\*)?\s*:(?:\*\*)?\s*(.*)$" % "|".join(re.escape(f) for f in LABELS),
                      re.IGNORECASE)
BOUNDS_RX = re.compile(r"^\s*(?:[-*]\s+)?(?:\*\*)?Bounds(?:\*\*)?\s*:(?:\*\*)?\s*(.*)$", re.IGNORECASE)
RUN_RX = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
SLOT_RX = re.compile(r"\{\{|<<[A-Z_]+>>")
NOV13_NOTE = "; the shape of 13 November 2026, `- Bounds:` inside GRANTS"
STRAY_NOTE = "; a `- Bounds:` line stands inside GRANTS, where the given shape keeps no limits"


class ProbeFailed(Exception):
    pass


def unfenced(text):
    """[(line_no, line, fenced)] for every line; fence lines themselves are marked fenced."""
    out, fence = [], None
    for i, line in enumerate(text.split("\n")):
        f = FENCE_RX.match(line)
        if f:
            mark = f.group(1)
            if fence is None:
                fence = mark[0]
            elif mark[0] == fence:
                fence = None
            out.append((i, line, True))
            continue
        out.append((i, line, fence is not None))
    return out


def blocks(text):
    """[(line_no, [lines])] for each GRANTS block outside fenced code, and the line numbers of any
    GRANTS line found inside a fence."""
    lines = text.split("\n")
    out, fenced = [], []
    fence = None
    i = 0
    while i < len(lines):
        line = lines[i]
        f = FENCE_RX.match(line)
        if f:
            mark = f.group(1)
            if fence is None:
                fence = mark[0]
            elif mark[0] == fence:
                fence = None
            i += 1
            continue
        if not OPEN_RX.match(line):
            i += 1
            continue
        if fence is not None:
            fenced.append(i + 1)
            i += 1
            continue
        start, body, j = i + 1, [], i + 1
        while j < len(lines) and not lines[j].strip():
            j += 1
        while j < len(lines) and lines[j].strip() and not OPEN_RX.match(lines[j]) and not FENCE_RX.match(lines[j]):
            body.append(lines[j])
            j += 1
        out.append((start, body))
        i = j
    return out, fenced


def read_block(body):
    """({field: value}, [other lines]) for one block; a continuation line joins the field above it."""
    found, other, last = {}, [], None
    for line in body:
        m = FIELD_RX.match(line)
        if m:
            name = next(f for f in LABELS if f.lower() == m.group(1).lower())
            found[name] = m.group(2).strip()
            last = name
        elif last is not None and line[:1] in (" ", "\t") and not re.match(r"^\s*[-*]\s", line):
            found[last] = (found[last] + " " + line.strip()).strip()
        else:
            other.append(line.strip())
            last = None
    return {k: v for k, v in found.items() if v}, other


def bounds_line(text):
    """(value, line_no) of the first Bounds line inside a DECISIONS section outside fenced code, or
    (None, None). An indented line under it continues it."""
    inside, value, at = False, None, None
    for i, line, fenced in unfenced(text):
        if fenced:
            if value is not None:
                break
            inside = False
            continue
        if value is not None:
            if line[:1] in (" ", "\t") and line.strip() and not re.match(r"^\s*[-*]\s", line):
                value = (value + " " + line.strip()).strip()
                continue
            break
        if DECISIONS_RX.match(line):
            inside = True
        elif HEADING_RX.match(line):
            inside = False
        if inside:
            m = BOUNDS_RX.match(line)
            if m:
                value, at = m.group(1).strip(), i + 1
    return value, at


def assess(text, kept=False):
    """(status, fields, other, note) for one brief's text. `kept`: a copy a run record names, where the
    shape of 13 November is read as that shape; otherwise the brief is one about to be sent."""
    bs, fenced = blocks(text)
    if not bs:
        note = (" (a GRANTS inside a code fence, line %s, counts as absent)" % ", ".join(map(str, fenced))
                if fenced else "")
        return "no GRANTS", {}, [], note
    best = max(bs, key=lambda b: len(read_block(b[1])[0]))
    fields, other = read_block(best[1])
    if not fields:
        return "old form", {}, other, " (block at line %d holds none of the five fields)" % best[0]
    nov13 = "Bounds" in fields and "Given" not in fields
    if nov13 and kept:
        missing = [f for f in NOV13_FIELDS if f not in fields or SLOT_RX.search(fields[f])]
        if missing:
            return "lacks", fields, other, " %s (block at line %d%s)" % (", ".join(missing), best[0], NOV13_NOTE)
        return "13 November shape", fields, other, ""
    if not nov13:
        # The Bounds line is read under DECISIONS only: a `- Bounds:` left inside a given-shape block is
        # kept with the block's other lines, never taken for it.
        stray = fields.pop("Bounds", None)
        if stray is not None:
            other.append("- Bounds: " + stray)
        value, _ = bounds_line(text)
        if value:
            fields["Bounds"] = value
    else:
        stray = None
    missing = [f for f in GIVEN_FIELDS if f not in fields or SLOT_RX.search(fields[f])]
    if nov13 or not fields.get("Bounds") or SLOT_RX.search(fields["Bounds"]):
        missing.append(BOUNDS_LINE)
    # A half-converted brief: limits left inside a given-shape GRANTS are the pattern this shape moves out.
    note = NOV13_NOTE if nov13 else (STRAY_NOTE if stray is not None else "")
    if missing:
        return "lacks", fields, other, " %s (block at line %d%s)" % (", ".join(missing), best[0], note)
    if stray is not None:
        return "bounds in GRANTS", fields, other, " (block at line %d%s)" % (best[0], note)
    return "complete", fields, other, ""


GIVEN_BRIEF = ["TASK", "x", "", "GRANTS", "- Given: g", "- Pushed: p", "- Held by the reviewer: none",
               "- Left out on purpose: l", "- Second seat: none", "", "DECISIONS", "d", "Bounds: b",
               "Owner's comments: none", "", "VERIFICATION", "v"]
PLANTED = {
    "given": "\n".join(GIVEN_BRIEF),
    "given-no-bounds": "\n".join(GIVEN_BRIEF[:12] + GIVEN_BRIEF[13:]),
    "given-no-given": "\n".join(GIVEN_BRIEF[:4] + GIVEN_BRIEF[5:]),
    "nov13": "\n".join(["TASK", "x", "", "GRANTS (planted)", "DECISIONS: none", "- Bounds: b", "- Pushed: p",
                        "- Held by the reviewer: none", "- Left out on purpose: l", "- Second seat: none",
                        "- Read: r. Write: w.", "", "REPORT"]),
    "old": "\n".join(["GRANTS", "Read: the vault. Write: none.", "", "REPORT"]),
    "fenced": "\n".join(["TASK", "```", "GRANTS", "- Given: g", "- Pushed: p", "- Held by the reviewer: h",
                         "- Left out on purpose: l", "- Second seat: s", "```", "REPORT"]),
    "none": "\n".join(["TASK", "No block here.", "Bounds are named in prose only."]),
    "short": "\n".join(["GRANTS", "- Given: g", "- Pushed: p", "- Second seat:", ""]),
    "stray": "\n".join(GIVEN_BRIEF[:9] + ["- Bounds: b"] + GIVEN_BRIEF[9:12] + GIVEN_BRIEF[13:]),
    "half": "\n".join(GIVEN_BRIEF[:9] + ["- Bounds: b"] + GIVEN_BRIEF[9:]),
}
# (planted brief, kept) -> (status, text the note must hold)
PLANTED_WANT = {
    ("given", False): ("complete", ""),
    ("given-no-bounds", False): ("lacks", " Bounds line (block"),
    ("given-no-given", False): ("lacks", " Given (block"),
    ("nov13", True): ("13 November shape", ""),
    ("nov13", False): ("lacks", " Given, Bounds line (block at line 4; the shape of 13 November 2026"),
    ("stray", False): ("lacks", " Bounds line (block at line 4; a `- Bounds:` line stands inside GRANTS"),
    ("half", False): ("bounds in GRANTS", " (block at line 4; a `- Bounds:` line stands inside GRANTS"),
    ("old", False): ("old form", ""),
    ("fenced", False): ("no GRANTS", ""),
    ("none", False): ("no GRANTS", ""),
    ("short", False): ("lacks", " Held by the reviewer, Left out on purpose, Second seat, Bounds line"),
}


def control():
    got = {}
    for (name, kept), (status, note) in PLANTED_WANT.items():
        st, _f, _o, n = assess(PLANTED[name], kept)
        got[(name, kept)] = (st, n[:len(note)] if note else "")
    want = {k: (s, n) for k, (s, n) in PLANTED_WANT.items()}
    if got != want:
        raise ProbeFailed("the built-in planted briefs read %r, not %r: the block reader no longer reads the "
                          "shape it was written for" % (sorted(got.items()), sorted(want.items())))
    return ("control: the planted briefs read complete, lacks the Bounds line, lacks Given, the 13 November "
            "shape (kept), lacks Given and the Bounds line (that shape sent now), lacks the Bounds line (a "
            "`- Bounds:` left in a given-shape GRANTS), a `- Bounds:` in GRANTS beside a Bounds line (half "
            "converted), old form, no GRANTS (inside a fence), no GRANTS, and "
            "lacks three fields and the Bounds line, as expected")


def store_root():
    given = os.environ.get("LLM_WIKI_STORE") or os.path.join(os.path.expanduser("~"), ".llm-wiki")
    return os.path.realpath(os.path.expanduser(given))


def read_text(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read(), None
    except (OSError, UnicodeDecodeError) as err:
        return None, "%s: %s" % (err.__class__.__name__, getattr(err, "strerror", None) or err)


def rows_from_record(path, warnings):
    text, err = read_text(path)
    if text is None:
        raise ProbeFailed("cannot read the record %s (%s)" % (path, err))
    rows, n_lines = [], 0
    for n, line in enumerate(text.split("\n"), 1):
        if not line.strip():
            continue
        n_lines += 1
        try:
            ev = json.loads(line)
        except ValueError:
            warnings.append("WARNING: cannot read record line %d of %s: a lane-open on it would be missed" % (n, path))
            continue
        if isinstance(ev, dict) and ev.get("event") == "lane-open":
            rows.append({"lane": str(ev.get("lane") or "(no lane id, line %d)" % n),
                         "copy": ev.get("brief_copy") if isinstance(ev.get("brief_copy"), str) else None,
                         "record": path})
    if not rows:
        raise ProbeFailed("%s holds no lane-open line (%d lines read): no helper to list" % (path, n_lines))
    return rows, n_lines


def cell(t):
    return t.replace("|", "/").replace("\n", " ")


def main(argv):
    runs, records, briefs = [], [], []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-h", "--help"):
            print(__doc__)
            return 0
        if a in ("--run", "--record", "--brief") and i + 1 < len(argv):
            {"--run": runs, "--record": records, "--brief": briefs}[a].append(argv[i + 1])
            i += 2
            continue
        print("PROBE FAILED: %s" % ("%s needs a value" % a if a in ("--run", "--record", "--brief")
                                    else "unknown argument %s" % a))
        print(__doc__.split("\n\n")[1])
        return 2
    if not (runs or records or briefs):
        print("PROBE FAILED: give --run, --record or --brief")
        print(__doc__.split("\n\n")[1])
        return 2
    print("## Grants ledger (grants-ledger.py)")
    warnings, rows = [], []
    try:
        print(control())
        for r in runs:
            if not RUN_RX.match(r):
                raise ProbeFailed("%r is not a run id" % r)
            records.append(os.path.join(store_root(), "spawn-records", "%s.jsonl" % r))
        n_lines = 0
        for rec in records:
            got, n = rows_from_record(rec, warnings)
            rows += got
            n_lines += n
        rows += [{"lane": "(brief)", "copy": b, "record": None} for b in briefs]
    except ProbeFailed as err:
        print("PROBE FAILED: %s" % err)
        return 2
    counts = {"complete": 0, "13 November shape": 0, "lacks": 0, "bounds in GRANTS": 0, "old form": 0, "no GRANTS": 0,
              "cannot read": 0, "no copy": 0}
    print("\n| lane | status | %s | other lines in the block | brief copy |" % " | ".join(LABELS))
    print("|---|---|%s---|---|" % ("---|" * len(LABELS)))
    for row in rows:
        fields, other = {}, []
        if row["copy"] is None:
            status = "no copy"
            warnings.append("WARNING: no brief copy recorded: lane %s in %s" % (row["lane"], row["record"]))
        else:
            text, err = read_text(row["copy"])
            if text is None:
                status = "cannot read"
                warnings.append("WARNING: cannot read the brief copy of lane %s: %s (%s)" % (row["lane"], row["copy"], err))
            else:
                status, fields, other, note = assess(text, kept=row["record"] is not None)
                if status == "no GRANTS":
                    warnings.append("WARNING: no GRANTS line: lane %s, %s%s" % (row["lane"], row["copy"], note))
                elif status == "old form":
                    warnings.append("WARNING: old form, none of the five fields: lane %s, %s%s" % (
                        row["lane"], row["copy"], note))
                elif status == "lacks":
                    warnings.append("WARNING: GRANTS lacks%s: lane %s, %s" % (note, row["lane"], row["copy"]))
                elif status == "bounds in GRANTS":
                    warnings.append("WARNING: GRANTS holds a `- Bounds:` line%s: lane %s, %s" % (note, row["lane"], row["copy"]))
        counts[status] += 1
        print("| %s | %s | %s | %s | %s |" % (cell(row["lane"]), status,
                                              " | ".join(cell(fields.get(f, "")) for f in LABELS),
                                              cell(" / ".join(other)), cell(row["copy"] or "")))
    if warnings:
        print("\n### Warnings")
        print("\n".join(warnings))
    if records:
        print("\nHelpers spawned in-session keep no brief copy and are not listed: this ledger covers the "
              "record's lanes only.")
    print("\nLEDGER SUMMARY records=%d record_lines=%d rows=%d complete=%d nov13_shape=%d lacks=%d bounds_in_grants=%d "
          "old_form=%d no_grants=%d cannot_read=%d no_copy=%d warnings=%d" % (
              len(records), n_lines, len(rows), counts["complete"], counts["13 November shape"], counts["lacks"],
              counts["bounds in GRANTS"],
              counts["old form"], counts["no GRANTS"], counts["cannot read"], counts["no copy"], len(warnings)))
    return 1 if warnings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
