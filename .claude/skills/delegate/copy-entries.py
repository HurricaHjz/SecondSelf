#!/usr/bin/env python3
"""copy-entries.py — copy a lessons page's entries into a brief, whole or by address (delegate
section 3, "Experience pages").

Stdout-only by construction: reads one page, prints, writes nothing.

An entry is a line inside `## Rules` that opens with its label (`E1. `). It is copied whole, so it
keeps its label and its source bracket. With no address the output is every entry, byte for byte
what the one-line awk this program replaces printed. An address narrows the copy:

  --id E1,E6          the named entries
  --group "Step 3c"   the entries of one group: a `### ` heading inside `## Rules`, named by its
                      whole name or by its opening words up to a word end ("Step 3" does not name
                      "Step 3c")
  --kind procedure    the entries of one kind: fact, procedure, rule or standing description

Each flag may be given again. Addresses of one sort add up; addresses of different sorts narrow
each other (`--kind rule --group "Step 3c"`: the rules of that group).

An entry's kind comes from the page's kind lines (CLAUDE.md section 4, Kinds). A kind line is the
first line with text after a heading and has one form: `Kinds: rule`, or with entries of another
kind named by their labels, `Kinds: rule; E8 procedure; E11 procedure`. An entry takes the kind a
heading above it gives its label, the nearest such heading first; else the kind on the line of the
heading it stands under; else, where that heading has no line, rule, the first guess for a lessons
page. Kind lines are read only when `--kind` is given. Then any line inside `## Rules` that starts
like a kind line and is not one (`kinds:`, `**Kinds:**`, a kind in capitals, a list number or a
label with its full stop as an id, a `Kinds:` line below other text) is read as no kind and stops
the copy, as does a line naming a label that is no entry under its heading: a hand-over by kind is
only as right as the lines it rests on, and lint lists the same lines.

A wrong address never passes as a short hand-over. An id or a group the page does not hold, opening
words that fit more than one group, a word that is no kind, a kind no entry has, addresses that meet
in no entry, a page with no entry and a page that cannot be read each print nothing on stdout, name
the fault on stderr and exit 2. Exit 0 always comes with at least one entry.

Usage:
  python3 .claude/skills/delegate/copy-entries.py [--id IDS] [--group WORDS] [--kind KIND] PAGE
  exit 0 = entries printed · 2 = nothing printed (the fault is named on stderr)
"""
import argparse
import re
import sys

# --- the kind line reader: kept byte-identical in lint's check-kinds.py and the delegate skill's
# --- copy-entries.py (lint's test_check_kinds.sh compares the two blocks)
KINDS = ("fact", "procedure", "rule", "standing description")
_KIND = "(?:%s)" % "|".join(KINDS)
KIND_LINE_RE = re.compile(r"^Kinds: (%s)((?:; [A-Z]+[0-9]+ %s)*)$" % (_KIND, _KIND))
KIND_PART_RE = re.compile(r"; ([A-Z]+[0-9]+) (%s)" % _KIND)
NEAR_MISS_RE = re.compile(r"^[ \t]*(?:(?:[-*+>]|[0-9]+[.)])[ \t]*)?[*_`]*kinds?[*_`]*[ \t]*:", re.I)


def read_kind_line(line):
    """(the section's kind, [(id, kind)]) for a line in the one form, `Kinds: <kind>` then any
    `; <id> <kind>`; None for every other line."""
    m = KIND_LINE_RE.match(line)
    return (m.group(1), KIND_PART_RE.findall(m.group(2))) if m else None


def near_miss(line):
    """True for a line that starts like a kind line and is not in the one form."""
    return read_kind_line(line) is None and bool(NEAR_MISS_RE.match(line))
# --- end of the kind line reader

FIRST_GUESS = "rule"        # CLAUDE.md section 4: a lessons page's section with no kind line
ENTRY = re.compile(rb"^([A-Z][0-9]+)\. ")
RULES = re.compile(rb"^## Rules *$")
HEADING = re.compile(rb"^(#{1,6}) ")


def stop(message):
    print("copy-entries: " + message, file=sys.stderr)
    raise SystemExit(2)


def read_page(data):
    """(entries, groups, headings, unread lines) of a page's `## Rules`. An entry is (label, line,
    group index or None, the headings above it from `## Rules` inward); a heading is [level, its
    kind line as read_kind_line gives it or None, that line's number]; an unread line is (line
    number, why). `waiting` is the heading whose first line with text has not come yet."""
    entries, groups, headings, unread = [], [], [], []
    rules, group, above, waiting = False, None, [], None
    for number, line in enumerate(data.split(b"\n"), 1):
        if line.startswith(b"## "):
            rules, group, above, waiting = bool(RULES.match(line)), None, [], None
            if rules:
                headings.append([2, None, None])
                above, waiting = [len(headings) - 1], len(headings) - 1
            continue
        if not rules:
            continue
        m = HEADING.match(line)
        if m:
            level = len(m.group(1))
            if level == 3:
                groups.append(line[4:].decode("utf-8", "replace").strip())
                group = len(groups) - 1
            headings.append([level, None, None])
            above = [h for h in above if headings[h][0] < level] + [len(headings) - 1]
            waiting = len(headings) - 1
            continue
        if not line.strip():
            continue
        text = line.decode("utf-8", "replace")
        if waiting is not None:
            headings[waiting][1:] = [read_kind_line(text), number]
            if near_miss(text):
                unread.append((number, "it is not in the form `Kinds: rule; E8 procedure`"))
        elif text.startswith("Kinds:"):
            unread.append((number, "it does not stand directly under a heading"))
        waiting = None
        m = ENTRY.match(line)
        if m:
            entries.append((m.group(1).decode("ascii"), line, group, above))
    return entries, groups, headings, unread


def pick_groups(groups, wanted):
    """The index of the one group each address names; a miss or a double fit stops the copy."""
    picked = set()
    for words in wanted:
        words = words.strip()
        fits = [i for i, name in enumerate(groups) if name == words]
        if len(fits) != 1:
            fits = [i for i, name in enumerate(groups)
                    if words and name.startswith(words) and not name[len(words):len(words) + 1].isalnum()]
        if len(fits) != 1:
            names = "; ".join('"%s"' % groups[i] for i in (fits or range(len(groups)))) or "none"
            stop('group "%s" names %s on this page (%s: %s)'
                 % (words, "more than one group" if fits else "no group",
                    "it fits" if fits else "its groups", names))
        picked.add(fits[0])
    return picked


def kinds_of(entries, headings, unread):
    """{label: its kind} from the kind lines inside `## Rules`. A line that starts like a kind line
    and is read as none, or one naming a label that is no entry under its heading, stops the copy."""
    for number, why in unread:
        stop("line %d is a kind line no program reads: %s" % (number, why))
    for index, (_level, kind_line, number) in enumerate(headings):
        under = {label for label, _line, _group, above in entries if index in above}
        for label, _kind in kind_line[1] if kind_line else ():
            if label not in under:
                stop("line %d: the kind line names %s, which is no entry under its heading" % (number, label))
    kinds = {}
    for label, _line, _group, above in entries:
        own = headings[above[-1]][1]
        kinds[label] = own[0] if own else FIRST_GUESS
        for index in above:                   # the nearest heading that names the label wins
            named = dict(headings[index][1][1]) if headings[index][1] else {}
            kinds[label] = named.get(label, kinds[label])
    return kinds


def main(argv):
    ap = argparse.ArgumentParser(prog="copy-entries.py", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--id", action="append", default=[], metavar="IDS")
    ap.add_argument("--group", action="append", default=[], metavar="WORDS")
    ap.add_argument("--kind", action="append", default=[], metavar="KIND")
    ap.add_argument("page")
    a = ap.parse_args(argv)
    try:
        with open(a.page, "rb") as fh:
            data = fh.read()
    except OSError as exc:
        stop("cannot read %s (%s)" % (a.page, exc.__class__.__name__))
    entries, groups, headings, unread = read_page(data)
    if not entries:
        stop("%s holds no entry in the label form (E1. ) inside ## Rules" % a.page)

    ids = [x.strip() for value in a.id for x in value.split(",") if x.strip()]
    labels = {entry[0] for entry in entries}
    missing = [x for x in ids if x not in labels]
    if missing or (a.id and not ids):
        stop("not on this page: %s" % (", ".join(missing) or "an empty --id"))
    wanted_groups = pick_groups(groups, a.group)
    wanted_kinds = [" ".join(k.split()).casefold() for k in a.kind]
    for kind in wanted_kinds:
        if kind not in KINDS:
            stop('"%s" is no kind (the kinds: %s)' % (kind, ", ".join(KINDS)))
    kinds = kinds_of(entries, headings, unread) if wanted_kinds else {}
    for kind in wanted_kinds:
        if kind not in kinds.values():
            stop("no entry of kind %s on this page" % kind)

    out = [line for label, line, group, _above in entries
           if (not ids or label in ids)
           and (not a.group or group in wanted_groups)
           and (not wanted_kinds or kinds[label] in wanted_kinds)]
    if not out:
        stop("the addresses given meet in no entry of this page")
    sys.stdout.buffer.write(b"".join(line + b"\n" for line in out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
