#!/usr/bin/env python3
"""decided-fingerprint.py: the work-list figures of a decided-work snapshot, read the way the
pre-flight template's decided-work read (G32) and the paragraph after it define them.

Read only: it opens the snapshot (and the --last file) for reading and prints; it writes nothing.

    python3 decided-fingerprint.py SNAPSHOT [--last FILE]

Figures, on the snapshot's lines (split on newline, as grep reads them; a carriage return stays
part of its line, so a CRLF heading does not count, as it would not for an anchored grep):
- the counts of `## To build`, `## Later on purpose` and `## How this page works`, each line exactly
  that text; the premise is one of each, in that order, with no other heading between the first and
  the last;
- the range: the lines after `## To build` and before `## How this page works`;
- N: the non-blank lines of the range with the three structural headings removed;
- I: those lines matching `^- \\[ \\] \\*\\*DW-[0-9]{8}-[1-9][0-9]*\\*\\* · `;
- D: the SHA-256 of those N lines, each prefixed by its section's name (`To build` or `Later on
  purpose`) and a tab, sorted bytewise as `LC_ALL=C sort` sorts and ended by a newline each, as
  `shasum -a 256` reads sort's output; no content hashes as empty input;
- W:C: the lines matching `^- \\[ \\]` on the whole snapshot and on the range.

With --last FILE (the last recorded figures: this program's own output, or any text holding one
`D <hex>` or `D = <hex>`), it prints `unchanged` when D equals the last D and `changed` otherwise.

Exit 0 with the figures; exit 2 with `PROBE FAILED: <what>` when the premise fails (no snapshot,
not UTF-8, the headings missing, repeated, out of order or with another heading between them, or a
--last file holding no D or two different ones), printing what it could read first.
"""
import argparse
import hashlib
import re
import sys

TO_BUILD, LATER, HOW = "## To build", "## Later on purpose", "## How this page works"
WELL_FORMED = re.compile(r"^- \[ \] \*\*DW-[0-9]{8}-[1-9][0-9]*\*\* · ")
OPEN_BOX = re.compile(r"^- \[ \]")
HEADING = re.compile(r"^#{1,6}( |$)")
LAST_D = re.compile(r"(?<![A-Za-z0-9_])D\s*[=:]?\s*([0-9a-f]{64})(?![0-9a-f])")
BLANK = " \t\r\n\v\f"      # the ASCII spaces, as grep's [[:space:]] reads them under LC_ALL=C


def fail(what):
    print("PROBE FAILED: %s" % what)
    sys.exit(2)


def read_text(path, what):
    try:
        with open(path, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        fail("cannot read the %s %s: %s" % (what, path, exc))
    try:
        return data, data.decode("utf-8")
    except UnicodeDecodeError as exc:
        fail("the %s %s is not UTF-8 (%s)" % (what, path, exc))


def figures(text):
    """(heading counts, problem or None, figures dict or None)."""
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()               # the newline that ends the last line starts no line of its own
    counts = [sum(1 for line in lines if line == h) for h in (TO_BUILD, LATER, HOW)]
    if counts != [1, 1, 1]:
        return counts, "each of the three headings must appear exactly once (counts %d, %d, %d)" % tuple(counts), None
    a, b, c = (lines.index(h) for h in (TO_BUILD, LATER, HOW))
    if not a < b < c:
        return counts, "the three headings are not in the order To build, Later on purpose, How this page works", None
    between = [(n + 1, line) for n, line in enumerate(lines[a + 1:c], a + 1)
               if HEADING.match(line) and line != LATER]
    if between:
        return counts, "another heading lies between To build and How this page works: line %d %r" % between[0], None
    section, content = None, []
    for line in lines[a:c]:
        if line in (TO_BUILD, LATER):
            section = line[3:]
            continue
        if line.strip(BLANK):
            content.append((section, line))
    payload = b"".join(sorted(("%s\t%s" % pair).encode("utf-8") + b"\n" for pair in content))
    rng = lines[a:c]
    return counts, None, {
        "N": len(content),
        "I": sum(1 for _, line in content if WELL_FORMED.match(line)),
        "D": hashlib.sha256(payload).hexdigest(),
        "W": sum(1 for line in lines if OPEN_BOX.match(line)),
        "C": sum(1 for line in rng if OPEN_BOX.match(line)),
        "range": (a + 1, c + 1),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description="The decided-work figures of a snapshot (read only).")
    ap.add_argument("snapshot", help="a snapshot of wiki/developments/decided-work.md in the run's stage")
    ap.add_argument("--last", help="the last recorded figures (holding one D)")
    a = ap.parse_args(argv)
    data, text = read_text(a.snapshot, "snapshot")
    print("decided-fingerprint: %s · %d bytes · file sha256 %s" % (a.snapshot, len(data), hashlib.sha256(data).hexdigest()))
    counts, problem, f = figures(text)
    print("headings: %s %d · %s %d · %s %d" % (TO_BUILD, counts[0], LATER, counts[1], HOW, counts[2]))
    if problem:
        fail(problem)
    print("range: lines %d to %d (%s to %s)" % (f["range"][0], f["range"][1], TO_BUILD, HOW))
    print("N %d (non-blank lines in the range, the three headings removed)" % f["N"])
    print("I %d (lines with a well-formed id)" % f["I"])
    print("D %s" % f["D"])
    print("W:C %d:%d" % (f["W"], f["C"]))
    print("N-I %d · N-C %d · W-C %d" % (f["N"] - f["I"], f["N"] - f["C"], f["W"] - f["C"]))
    if a.last:
        _, last = read_text(a.last, "--last file")
        found = sorted(set(LAST_D.findall(last)))
        if not found:
            fail("the --last file %s holds no D (a line `D <64 hex>` or `D = <64 hex>`)" % a.last)
        if len(found) > 1:
            fail("the --last file %s holds %d different D values: %s" % (a.last, len(found), ", ".join(d[:12] for d in found)))
        if found[0] == f["D"]:
            print("unchanged: D equals the last recorded D %s, so the earlier account stands" % found[0][:12])
        else:
            print("changed: D %s differs from the last recorded D %s, so the list is read again" % (f["D"][:12], found[0][:12]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
