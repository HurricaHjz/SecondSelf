#!/usr/bin/env python3
"""check-kinds.py — kind lines no program reads or that name no entry, and quotations that left their
home (lint Step 2j).

Stdout-only by construction: reads pages and turn files, prints, writes nothing.

Why: a kind line (CLAUDE.md section 4, Kinds) is written with no check at the moment of writing, and
a hand-over by kind is only as right as the line it rests on; a quotation of the owner stays whole on
a page while its record stands in another file. Both drift without a symptom. This check lists what
drifted. It warns and lists; it blocks nothing and rewrites nothing.

Kind lines. A kind line belongs to the section whose heading (`#` to `######`) it follows: it is the
first line with text after that heading, a blank line between them or not. It has one form:
`Kinds: <kind>` then any number of `; <id> <kind>`, with a capital K, one space after the colon, the
kinds fact, procedure, rule and standing description in lower case, and an id that is an entry's
label, capitals then digits, with no full stop: `Kinds: rule; E8 procedure; E11 procedure`. Every
program that reads kind lines reads this form and no other. Listed:
  a kind line no program reads   a line in a kind line's place that starts like one and is not in
                                 the form (`kinds:`, `Kind:`, `**Kinds:**`, `- Kinds:`, a kind in
                                 capitals, a second kind with no id, a list number as an id, an id
                                 with its full stop), and a line that opens `Kinds:` anywhere else:
                                 below other text, or above the page's first heading. Each is listed
                                 as it stands; what was meant is never guessed
  unknown id                     an id a kind line names that opens no line of its section (the
                                 section runs from the line's heading to the next heading of the
                                 same or a higher level; a list mark, a table bar, heading marks and
                                 emphasis before the id are skipped)
A section with no kind line takes its page's first guess and is never listed. A wrong kind that is
one of the four is beyond a program; it is put right by editing the line.

Quotations. A quotation is a line that opens `>`, the form CLAUDE.md section 4.7 gives the owner's
words. Its home is the record its own note names. The note is the text between the nearest heading
above the quotation and the quotation; the record is a turn file in `raw/owner-turns/` or its `cold/`
folder, named there by its path or by the 8-character id of its chat, which a turn file's name
carries. Where a note names more than one chat, the nearest line above the quotation that names one
decides whether the quotation is compared: a chat with no turn file on disk leaves it uncompared. Not
every 8-character token is a chat: one shaped like a date (the `20261201` of a run's name) names a
chat only where a turn file bears it, and one that follows the word `commit` never does. A quoted
line matches when it stands among the quoted lines of a turn file its note names up to there, spaces
aside; an excerpt is part of a line, and an elision (`[...]`, `…`) splits a line into parts that must
each stand there. Listed: a quoted line that stands in none of them. Counted and never listed: a
quotation whose note names no chat, or a chat with no turn file on disk, since the page is then the
only record the vault holds of those words.

Stated limits. Words quoted inside a sentence are not read: a program cannot tell their home from
prose (the lint skill's Step 2j gives the count that decided it). A block quotation of someone
else's words, in a note that names a chat of the owner's with a turn file, is listed, since the form
is the one kept for the owner's words. A quotation of a turn not yet filed, in a chat whose earlier
turns are, is listed until that turn is filed; the line names the turn files read, so a reader sees
it. An 8-character hash that is neither date-shaped nor after the word `commit` reads as a chat.
`wiki/log.md` is not scanned (append-only history).

Controls, in memory, before the scan: a page with a sound kind line and a quotation that stands in
its turn file must stay silent; the same page with a kind that is none of the four, an id its
section does not hold, a kind line below other text, and a quotation altered by one word must each
be listed. A control that does not behave is PROBE FAILED (exit 2).

Usage (from the vault root):
  python3 .claude/skills/lint/check-kinds.py [--vault ROOT]
  exit 0 = nothing listed · 1 = lines listed · 2 = broken premise (not a vault root, an unknown
  flag, no page, a page or turn file that cannot be read, a control that did not behave)
"""
import os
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

USAGE = "usage: check-kinds.py [--vault ROOT]   (exit 0 nothing listed · 1 lines listed · 2 broken premise)"
TURNS = ("raw/owner-turns", "raw/owner-turns/cold")
FORM = "`Kinds: <kind>` then any `; <id> <kind>`: the kinds %s, an id capitals then digits" % ", ".join(KINDS)
FM_RE = re.compile(r"\A---[ \t]*\n(?:.*?\n)?---[ \t]*(?:\n|\Z)", re.S)
COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
FENCE_RE = re.compile(r"^[ \t]*(```|~~~)")
HEADING_RE = re.compile(r"^(#{1,6})[ \t]+\S")
# A chat's 8-character id; never the hash that follows the word `commit`.
CHAT_RE = re.compile(r"(?<![0-9A-Za-z])(?<!commit )(?<!commit `)[0-9a-f]{8}(?![0-9A-Za-z])")
DATE_RE = re.compile(r"20[0-9]{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12][0-9]|3[01])")
TURN_PATH_RE = re.compile(r"raw/owner-turns/(?:cold/)?([^\s`/]+\.md)")
ELISION_RE = re.compile(r"\[\s*(?:\.{3}|…)\s*\]|…|\.{3,}")
# What may stand before an id at the start of its line: a list mark, a quote mark, a table bar or
# heading marks, then emphasis.
LEAD = r"^[ \t]*(?:(?:[-*+]|\d+[.)])[ \t]+|>[ \t]*|\|[ \t]*|#{1,6}[ \t]+)?(?:\*\*|__|\*|_|`)?"


def squeeze(text):
    return " ".join(text.split())


def visible(text):
    """The page's lines with its frontmatter, HTML comments and fenced blocks blanked, line numbers kept."""
    fm = FM_RE.match(text)
    if fm:
        text = "\n" * text[:fm.end()].count("\n") + text[fm.end():]
    text = COMMENT_RE.sub(lambda m: "\n" * m.group().count("\n"), text)
    lines, fence = [], False
    for line in text.split("\n"):
        if FENCE_RE.match(line):
            fence = not fence
            lines.append("")
        else:
            lines.append("" if fence else line)
    return lines


def turn_words(text):
    """The quoted lines of a turn file, joined and squeezed: the owner's words and nothing else."""
    return squeeze(" ".join(line[1:] for line in text.split("\n") if line.startswith(">")))


def analyse(page, text, turn_files):
    """(warnings, counts) for one page. `turn_files` maps a turn file's vault path to its quoted
    lines as turn_words gives them."""
    raw, lines = text.split("\n"), visible(text)
    heads = [(i, len(HEADING_RE.match(l).group(1))) for i, l in enumerate(lines) if HEADING_RE.match(l)]
    warnings = []
    counts = {"kind_lines": 0, "ids": 0, "quoted": 0, "compared": 0}

    def warn(kind, index, what):
        warnings.append("%s: %s line %d: %s" % (kind, page, index + 1, what))

    by_chat = {}
    for path in sorted(turn_files):
        for chat in CHAT_RE.findall(os.path.basename(path)):
            by_chat.setdefault(chat, []).append(path)
    by_name = {os.path.basename(path): path for path in sorted(turn_files)}

    def chats_of(line):
        """The chats a line names: a date-shaped token counts only where a turn file bears it."""
        return [c for c in CHAT_RE.findall(line) if c in by_chat or not DATE_RE.fullmatch(c)]

    def homes_of(line):
        found = [p for chat in chats_of(line) for p in by_chat.get(chat, [])]
        return found + [by_name[n] for n in TURN_PATH_RE.findall(line) if n in by_name]

    head, note = None, []          # the nearest heading above, and the unquoted lines since it
    for i, line in enumerate(lines):
        if HEADING_RE.match(line):
            head, note = next(h for h in heads if h[0] == i), [line]
            continue
        if not line.strip():
            continue
        # a kind line's place: the first line with text after a heading, read on the page as written
        in_place = head is not None and not any(l.strip() for l in raw[head[0] + 1:i])
        if in_place and read_kind_line(line):
            counts["kind_lines"] += 1
            end = next((h[0] for h in heads if h[0] > head[0] and h[1] <= head[1]), len(lines))
            for ident, _kind in read_kind_line(line)[1]:
                counts["ids"] += 1
                opens = re.compile(LEAD + re.escape(ident) + r"(?![0-9A-Za-z_-])")
                if not any(opens.match(l) for l in lines[i + 1:end]):
                    warn("unknown id", i, "%s opens no line of its section" % ident)
        elif in_place and near_miss(line):
            shown = line if len(line) <= 60 else line[:60] + "…"
            warn("a kind line no program reads", i, '"%s" is not in the form (%s)' % (shown, FORM))
        elif not in_place and line.startswith("Kinds:"):
            warn("a kind line no program reads", i, "it does not stand directly under a heading "
                 "(a kind line is the first line with text after its heading)")
        if not line.startswith(">"):
            note.append(line)
            continue
        words = squeeze(line.lstrip("> \t"))
        if not words or words.startswith("[!"):
            continue
        counts["quoted"] += 1
        # The record is named by the nearest text above the quotation, inside its note, that names
        # a chat or a turn file; a chat with no turn file on disk leaves the quotation uncompared.
        named = [homes_of(l) for l in note if chats_of(l) or TURN_PATH_RE.search(l)]
        if not named or not named[-1]:
            continue
        counts["compared"] += 1
        homes = list(dict.fromkeys(h for found in reversed(named) for h in found))
        parts = [squeeze(p) for p in ELISION_RE.split(words) if squeeze(p)]
        if not any(all(p in turn_files[h] for p in parts) for h in homes):
            shown = words if len(words) <= 60 else words[:60] + "…"
            warn("quotation not in its home", i, '"%s" stands in no turn file its note names (%s)'
                 % (shown, ", ".join(homes)))
    return warnings, counts


CONTROL_TURN = "# The owner's turns of one chat\n\n## Turn 3 · 2026-01-02T10:00:00.000Z\n\n> keep it short, and\n> show me the numbers first\n"
CONTROL_PAGE = ("---\ntitle: \"Control\"\ntype: development\n---\n\n## Rules\nKinds: rule; E2 procedure\n"
                "E1. Do it. (lesson · 2026-01-02)\nE2. Run the three steps. (lesson · 2026-01-02)\n\n"
                "## Dated owner notes\n\n### 2026-01-02 — numbers first\nChat 0a1b2c3d, turn 3.\n"
                "> show me the numbers first\n\n## Sources Used\n- a record\n")
CONTROL_CASES = (
    ("a kind line no program reads", ("Kinds: rule; E2 procedure", "Kinds: rules; E2 procedure")),
    ("unknown id", ("Kinds: rule; E2 procedure", "Kinds: rule; E7 procedure")),
    ("a kind line no program reads", ("## Rules\nKinds: rule; E2 procedure\nE1. Do it. (lesson · 2026-01-02)\n",
                                      "## Rules\nE1. Do it. (lesson · 2026-01-02)\nKinds: rule; E2 procedure\n")),
    ("quotation not in its home", ("> show me the numbers first", "> show me the totals first")),
)


def control():
    """The in-memory control: (ok, text)."""
    turns = {"raw/owner-turns/cold/2026-01-02-0a1b2c3d-t003.md": turn_words(CONTROL_TURN)}
    clean, counts = analyse("wiki/control.md", CONTROL_PAGE, turns)
    good = not clean and counts == {"kind_lines": 1, "ids": 1, "quoted": 1, "compared": 1}
    for kind, (old, new) in CONTROL_CASES:
        planted, _ = analyse("wiki/control.md", CONTROL_PAGE.replace(old, new), turns)
        good = good and CONTROL_PAGE.count(old) == 1 and len(planted) == 1 and planted[0].startswith(kind + ":")
    return good, ("control: a sound kind line and a quotation that stands in its turn file stayed silent; a kind "
                  "that is none of the four, an id its section does not hold, a kind line below other text and "
                  "a quotation altered by one word were each listed")


def parse_root(argv):
    root, rest = None, list(argv)
    while rest:
        arg = rest.pop(0)
        if arg in ("-h", "--help"):
            print(USAGE)
            raise SystemExit(0)
        if arg == "--vault" and rest:
            arg = rest.pop(0)
        elif arg.startswith("--vault="):
            arg = arg.split("=", 1)[1]
        elif arg.startswith("-"):
            print(USAGE, file=sys.stderr)
            raise SystemExit(2)
        if root is not None:
            print(USAGE, file=sys.stderr)
            raise SystemExit(2)
        root = arg
    return root if root else "."


def read_text(path):
    """UTF-8 with a BOM dropped and CRLF normalised; a byte that is no UTF-8 is a failed read."""
    with open(path, "rb") as fh:
        return fh.read().decode("utf-8-sig").replace("\r\n", "\n")


def main(argv):
    root = parse_root(argv)
    if not all(os.path.isdir(os.path.join(root, d)) for d in ("raw", "wiki")):
        print("PROBE FAILED: %s is not a vault root (no raw/ or wiki/)" % root, file=sys.stderr)
        return 2
    good, text = control()
    print(text if good else "PROBE FAILED: " + text)
    if not good:
        return 2

    failed, turn_files = [], {}
    for folder in TURNS:
        full = os.path.join(root, folder)
        try:
            names = sorted(os.listdir(full)) if os.path.isdir(full) else []
        except OSError as exc:
            names = []
            failed.append("cannot list %s (%s)" % (folder, exc.__class__.__name__))
        for name in names:
            if name.endswith(".md") and not name.startswith(".") and os.path.isfile(os.path.join(full, name)):
                try:
                    turn_files[folder + "/" + name] = turn_words(read_text(os.path.join(full, name)))
                except (OSError, UnicodeError) as exc:
                    failed.append("cannot read %s/%s (%s)" % (folder, name, exc.__class__.__name__))
    pages = []
    for dirpath, dirnames, filenames in os.walk(os.path.join(root, "wiki")):
        dirnames[:] = sorted(d for d in dirnames if not d.startswith("."))
        for name in sorted(filenames):
            if name.endswith(".md") and not name.startswith("."):
                pages.append(os.path.relpath(os.path.join(dirpath, name), root).replace(os.sep, "/"))
    pages = [p for p in pages if p != "wiki/log.md"]
    if not pages:
        print("PROBE FAILED: %s holds no .md page to read" % os.path.join(root, "wiki"), file=sys.stderr)
        return 2

    warnings, total, read = [], {"kind_lines": 0, "ids": 0, "quoted": 0, "compared": 0}, 0
    for page in pages:
        try:
            text = read_text(os.path.join(root, page))
        except (OSError, UnicodeError) as exc:
            failed.append("cannot read %s (%s)" % (page, exc.__class__.__name__))
            continue
        read += 1
        found, counts = analyse(page, text, turn_files)
        warnings += found
        for key in total:
            total[key] += counts[key]

    for w in warnings:
        print("WARN " + w)
    for f in failed:
        print("PROBE FAILED: " + f)
    print("kinds: pages %d · kind lines %d · ids named %d · quoted lines %d · compared with a turn file %d · "
          "not compared %d · turn files %d · warnings %d"
          % (read, total["kind_lines"], total["ids"], total["quoted"], total["compared"],
             total["quoted"] - total["compared"], len(turn_files), len(warnings)))
    if failed:
        return 2
    if not total["kind_lines"]:
        print("kinds: no page carries a kind line in the form (a state; no kind line was read)")
    if not total["compared"]:
        print("kinds: no quotation was compared with a turn file (a state)")
    return 1 if warnings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
