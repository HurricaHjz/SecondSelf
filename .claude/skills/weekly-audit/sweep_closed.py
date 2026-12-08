#!/usr/bin/env python3
"""sweep_closed.py: move the closed entries of the fault list to its append-only closed page.

  sweep_closed.py FAULT_LIST CLOSED_PAGE [--apply] [--keep-from YYYY-MM-DD]

Every entry under the fault list's `## Closed` heading is appended, its bytes unchanged and in
its order, to the closed page beside the list; then the section is emptied, and its heading stays
where it is with one note line under it saying where closed entries go. The heading stays because
the write tool's `register close` writes each newly closed entry under it, and its `register`
verbs, the lint and the weekly tools all assert it: none of them changes, so none of them meets a
state it was not built for. A later sweep carries over what `register close` wrote since.

Default is a dry run: it prints what it would do and writes nothing. `--apply` writes.

What an entry is here. The section's lines are cut at each line opening `### ` (an entry
heading); every line from one such heading to the next, the note line or the end of the section
belongs to it, blank lines and any one-line entries below it included. Outside a heading's span
(above the first heading, or below the note line) a line opening `- ` and a date, bare or bold
or bracketed, starts a one-line entry, which runs the same way (one written there by hand, as the
list's rules allow, moves as its own entry). On the closed page such an entry follows another, so
the page is read back cut at each moved one-line entry's first line too; a one-line entry whose
line also stands inside another entry is refused, since that cut would split the other entry.
An entry's key is its first line, whole: its "heading". Blank lines outside any entry, and the note line, stay on the list; any
other line outside an entry belongs to no heading, so the sweep refuses rather than guess where
it goes. The section ends at the next line opening `# ` or `## `; a fence line (``` or ~~~)
inside it is refused, since a heading quoted inside a fence would cut the section wrongly.

The closed page. Created on the first run with frontmatter, a title, one opening paragraph, a
`## Sources Used` and a `## Related` section linking the fault list, and last its `## Closed
entries` heading, under which every sweep appends at the end of the file. It is append-only: the
bytes it held before a sweep are the first bytes it holds after one. Its `updated:` is left to the
vault's updated-stamp hook, as the write tool leaves the fault list's.

Order and checks (`--apply`):
  1. Take the write tool's own lock (flock on each target's folder, the lock vault-writes.py
     holds on the fault list's folder while it writes), so no `register` write interleaves.
  2. Read both files whole; plan both new texts in memory; check the plan there: the parse of
     the section joins back to its exact bytes; every moved entry is found once on the planned
     page by its full heading, byte-identical; the old page is the planned page's prefix;
     bytes and `### ` headings add up (fault list before + note bytes added - blank or note bytes
     dropped = fault list after + bytes moved; headings before = after + moved); outside the
     Closed section the list is byte-identical.
  3. Write the closed page FIRST (temp file in its folder, fsync, its mode kept, one rename; a
     new page by a hard link, or where the folder refuses links by an exclusive create then a
     rename over it, neither of which can overwrite), after checking that neither file changed since
     the read; read it back. A failure here leaves the fault list as it was.
  4. Then write the fault list the same way, after checking again that it has not changed since
     the read; read it back.
  Refusals: no `## Open` or `## Closed`, or either twice, or Closed above Open; a line under
  Closed that belongs to no entry; two entries with one heading; a fence in the section; the
  closed page holding an entry with the same heading and other bytes; either file changed between
  the read and its write; a target that is a symbolic link or has a second hard link; inside a
  helper (LLM_WIKI_LANE_WRITES, as vault-writes.py reads it), a target outside its write grants.

Interrupted between steps 3 and 4, or refused at step 4: the closed page holds the entries and the
fault list still holds them too, a duplicate and never a loss; exit 3 says so. Run it again: an
entry already on the page with the same heading and the same bytes is not appended twice, and the
list is emptied. Run after a complete sweep, it finds nothing to move and writes nothing.

`--keep-from YYYY-MM-DD` keeps on the list every entry whose text holds a date on or after that
day (below the note, in their order), and moves the rest; for a reader that counts recent entries
from the list alone (the weekly read's window of seven days).

Exit: 0 done, or nothing to move, or a dry run; 2 refused, nothing written; 3 the closed page was
written and the fault list was not (see above). Output: stdout only; no other file is touched.
"""

import argparse
import datetime
import hashlib
import os
import re
import stat
import sys
import tempfile
import time

try:
    import fcntl
except ImportError:                      # no flock: --apply refuses (take_locks)
    fcntl = None

OPEN_HEAD = b"## Open"
CLOSED_HEAD = b"## Closed"
PAGE_HEAD = b"## Closed entries"
SECTION_END_RE = re.compile(rb"^#{1,2} ")          # an H1 or H2 line ends the Closed section
ENTRY_HEAD_RE = re.compile(rb"^### ")
ONE_LINER_RE = re.compile(rb"^- (?:\*\*)?\[?\d{4}-\d{2}-\d{2}")   # `- [d`, `- **[d`, `- **d`, `- d`
FENCE_RE = re.compile(rb"^[ \t]*(?:```|~~~)")
PLAIN_RE = re.compile(rb"^[^\s#>|*-]")              # a line that is no heading, bullet, indent or quote
DATE_RE = re.compile(rb"(?<![0-9])(\d{4})-(\d{2})-(\d{2})(?![0-9])")
TIERS = (b"authoritative", b"high", b"medium", b"low", b"very-low")
LANE_WRITES_VAR = "LLM_WIKI_LANE_WRITES"                # as vault-writes.py reads it
LANE_MARKERS = ("LLM_WIKI_LANE", "LLM_WIKI_LANE_ID", "LLM_WIKI_LANE_GRANTS")
# The lock: vault-writes.py's own LOCK_WAIT and LOCK_POLL, so a sweep waits for a `register`
# write exactly as long as one such write waits for another.
LOCK_WAIT = 10.0
LOCK_POLL = 0.05
SHOW = 110                                              # a heading is printed at most this wide

_LOCKS = []
_STATE = {"page_written": False}            # set once the closed page is renamed into place


class Refused(Exception):
    """A reason to stop. `code` 2: nothing was written; 3: the closed page was written, the
    fault list was not."""
    def __init__(self, reason, code=2):
        Exception.__init__(self, reason)
        self.code = code


def checkpoint(name):
    """A named point in --apply: "planned" (both files read, nothing written) and "page-written"
    (the closed page renamed into place, the fault list not yet). Does nothing; a test replaces it
    to act at that point, as a concurrent writer would."""


def show(line):
    text = line.rstrip(b"\n").decode("utf-8", "replace")
    return text if len(text) <= SHOW else text[:SHOW - 1] + "…"


def split_lines(data):
    """Lines with their terminators; joined, they are `data` exactly."""
    return data.splitlines(True) if data else []


def content(line):
    return line[:-1] if line.endswith(b"\n") else line


# ------------------------------------------------------------------ the section and its entries

class Entry(object):
    __slots__ = ("key", "lines", "first")

    def __init__(self, key, line, first):
        self.key, self.lines, self.first = key, [line], first

    @property
    def data(self):
        return b"".join(self.lines)


def parse_section(lines, start, note_lead, where, cut_at=frozenset()):
    """Pieces of a section body, in order: ("entry", Entry), ("blank", line) or ("note", line).
    `start` is the 0-based index of the body's first line in its file, for messages. A line whose
    text is in `cut_at` starts an entry as a `### ` line does: the first lines of the one-line
    entries a sweep moves, so that reading the closed page back finds each as its own entry."""
    pieces, entry, notes = [], None, 0
    for offset, line in enumerate(lines):
        number = start + offset + 1
        text = content(line)
        if FENCE_RE.match(text):
            raise Refused("%s line %d is a fence line inside the section (%s); a heading quoted in a "
                          "fence would cut the section wrongly; nothing written" % (where, number, show(line)))
        if note_lead is not None and text.startswith(note_lead):
            notes += 1
            if notes > 1:
                raise Refused("%s holds the sweep's note line twice (line %d); nothing written"
                              % (where, number))
            entry = None
            pieces.append(("note", line))
        elif ENTRY_HEAD_RE.match(text) or text in cut_at:
            entry = Entry(text, line, number)
            pieces.append(("entry", entry))
        elif entry is not None:
            entry.lines.append(line)
        elif not text.strip():
            pieces.append(("blank", line))
        elif ONE_LINER_RE.match(text):
            entry = Entry(text, line, number)
            pieces.append(("entry", entry))
        else:
            raise Refused("%s line %d belongs to no entry: it stands above the first heading or below "
                          "the note, and is neither blank nor a dated one-line entry (%s); nothing written"
                          % (where, number, show(line)))
    return pieces


def entries_of(pieces):
    return [p[1] for p in pieces if p[0] == "entry"]


def heading_index(lines, heading, name):
    hits = [i for i, line in enumerate(lines) if content(line) == heading]
    if len(hits) != 1:
        raise Refused("%s holds the line '%s' %d times, not once; nothing written"
                      % (name, heading.decode(), len(hits)))
    return hits[0]


def section_end(lines, after):
    for i in range(after + 1, len(lines)):
        if SECTION_END_RE.match(lines[i]):
            return i
    return len(lines)


def count_heads(data):
    return sum(1 for line in split_lines(data) if ENTRY_HEAD_RE.match(line))


def latest_date(data):
    best = None
    for y, m, d in DATE_RE.findall(data):
        try:
            day = datetime.date(int(y), int(m), int(d))
        except ValueError:
            continue
        best = day if best is None or day > best else best
    return best


# ---------------------------------------------------------------------------------- the page

def frontmatter_value(lines, key):
    """The raw value of a top-level frontmatter key, or None."""
    if not lines or content(lines[0]) != b"---":
        return None
    for line in lines[1:]:
        text = content(line)
        if text == b"---":
            return None
        if text.startswith(key + b":"):
            return text[len(key) + 1:].strip()
    return None


def frontmatter_block(lines, key):
    """The lines of a top-level frontmatter key and its indented continuation, or None."""
    if not lines or content(lines[0]) != b"---":
        return None
    for i in range(1, len(lines)):
        text = content(lines[i])
        if text == b"---":
            return None
        if text.startswith(key + b":"):
            block = [lines[i]]
            for more in lines[i + 1:]:
                if content(more) == b"---" or not more[:1].isspace():
                    break
                block.append(more)
            return b"".join(block)
    return None


def vault_relative(path):
    """`wiki/...` from the last `wiki` folder in the path, else the file name."""
    parts = os.path.abspath(path).split(os.sep)
    if "wiki" in parts:
        at = len(parts) - 1 - parts[::-1].index("wiki")
        return "/".join(parts[at:])
    return parts[-1]


def note_lead(page_stem):
    return ("Closed entries move from here to [[%s]]" % page_stem).encode("utf-8")


def note_line(page_stem):
    return note_lead(page_stem) + (
        ", an append-only page, each time the sweep (`sweep_closed.py`) runs on the owner's word; "
        "`register close` still puts each newly closed entry here first, and an entry is found by "
        "the stamp in its heading on either page.\n").encode("utf-8")


def new_page_head(list_lines, list_path, page_stem, today):
    """The closed page as created: frontmatter, title, opening paragraph, Sources Used, Related,
    and its entries heading, the last heading of the page."""
    list_stem = os.path.splitext(os.path.basename(list_path))[0]
    title = frontmatter_value(list_lines, b"title") or list_stem.encode("utf-8")
    title = title.strip(b"\"'")
    tier = frontmatter_value(list_lines, b"confidence")
    tier = tier.split(b"#")[0].strip() if tier else b""
    tier = tier if tier in TIERS else b"medium"
    tags = frontmatter_block(list_lines, b"tags") or b"tags: [register]\n"
    day = today.isoformat().encode()
    name = title + b": closed entries"
    link = ("[[%s]]" % list_stem).encode("utf-8")
    opening = (
        "This page holds the entries closed on %s, moved here from its `## Closed` section by the "
        "sweep (`sweep_closed.py`), each byte for byte as it stood there. It is append-only: a sweep "
        "adds entries at its end, and nothing on it is ever edited or removed. An entry is found by "
        "the stamp in its heading (`### [YYYY-MM-DD HH:MM]`, or the date that opens a one-line "
        "entry): search this page and %s for the stamp, since an entry closed after the last sweep "
        "is still under that page's `## Closed`." % (link.decode(), link.decode())).encode("utf-8")
    return b"".join([
        b"---\n",
        b"title: \"" + name.replace(b"\"", b"'") + b"\"\n",
        b"type: development\n",
        b"confidence: " + tier + b"\n",
        tags if tags.endswith(b"\n") else tags + b"\n",
        b"sources: [" + vault_relative(list_path).encode("utf-8") + b"]\n",
        b"created: " + day + b"\n",
        b"updated: " + day + b"\n",
        b"---\n",
        b"\n",
        b"# " + name + b"\n",
        b"\n",
        opening + b"\n",
        b"\n",
        b"## Sources Used\n",
        b"\n",
        b"- " + link + b": every entry below was moved from its `## Closed` section, byte for byte.\n",
        b"\n",
        b"## Related\n",
        b"\n",
        b"- " + link + b": the live fault list, with the open entries and those closed since the last sweep.\n",
        b"\n",
        PAGE_HEAD + b"\n",
    ])


def page_entries(page_lines, where, cut_at=frozenset()):
    """The entries under the page's `## Closed entries`, its last H1/H2 heading, cut also at each
    line in `cut_at` (parse_section)."""
    at = heading_index(page_lines, PAGE_HEAD, where)
    end = section_end(page_lines, at)
    if end != len(page_lines):
        raise Refused("%s has a heading below '%s' (line %d: %s); its entries heading must be its last; "
                      "nothing written" % (where, PAGE_HEAD.decode(), end + 1, show(page_lines[end])))
    return entries_of(parse_section(page_lines[at + 1:], at + 1, None, where, cut_at))


# ---------------------------------------------------------------------------------- the plan

class Plan(object):
    pass


def plan_sweep(list_path, list_data, page_path, page_data, today, keep_from=None):
    """Both new texts, every count, and the checks on them, all in memory; refuses as it goes."""
    plan = Plan()
    lines = split_lines(list_data)
    open_at = heading_index(lines, OPEN_HEAD, "the fault list")
    closed_at = heading_index(lines, CLOSED_HEAD, "the fault list")
    if closed_at < open_at:
        raise Refused("the fault list's '## Closed' (line %d) sits above its '## Open' (line %d); "
                      "nothing written" % (closed_at + 1, open_at + 1))
    end = section_end(lines, closed_at)
    page_stem = os.path.splitext(os.path.basename(page_path))[0]
    lead = note_lead(page_stem)
    body_lines = lines[closed_at + 1:end]
    pieces = parse_section(body_lines, closed_at + 1, lead, "the fault list")
    entries = entries_of(pieces)
    old_body = b"".join(body_lines)
    if b"".join(p[1].data if p[0] == "entry" else p[1] for p in pieces) != old_body:
        raise Refused("internal: the parse of the Closed section does not join back to its bytes; "
                      "nothing written")
    if entries and not entries[-1].data.endswith(b"\n"):
        raise Refused("the fault list ends inside its Closed section without a final line break; "
                      "add one first, so the closed page's next entry does not join its last line; "
                      "nothing written")
    seen = {}
    for e in entries:
        if e.key in seen:
            raise Refused("two closed entries share the heading at lines %d and %d (%s); give one a "
                          "suffix by hand; nothing written" % (seen[e.key], e.first, show(e.key)))
        seen[e.key] = e.first
        for offset, line in enumerate(e.lines[1:], 1):
            if PLAIN_RE.match(line) and ("[[%s]]" % page_stem).encode() in line:
                raise Refused("line %d, inside the entry at line %d, names the closed page in a plain "
                              "line: if it is the sweep's note, restore its opening words '%s'; "
                              "nothing written" % (e.first + offset, e.first, lead.decode()))
    # A dated one-line entry outside every heading's span (one written by hand below the note, or
    # above the first heading) is an entry of its own here, but on the closed page it follows
    # another entry, whose span would take it in when the page is read back: so the page, and the
    # planned Closed section, are read cut at these lines too. A line that also stands inside
    # another entry would cut that entry there as well, so it is refused, named.
    own_lines = frozenset(e.key for e in entries if not ENTRY_HEAD_RE.match(e.key))
    for e in entries:
        for offset, line in enumerate(e.lines[1:], 1):
            if content(line) in own_lines:
                raise Refused("line %d, inside the entry at line %d, repeats the one-line entry %s word "
                              "for word, so the closed page could not tell the two apart; change a word "
                              "of one, or give the one-line entry a '### ' heading; nothing written"
                              % (e.first + offset, e.first, show(line)))
    if keep_from is not None:
        kept = [e for e in entries if (latest_date(e.data) or datetime.date.min) >= keep_from]
    else:
        kept = []
    kept_ids = set(id(e) for e in kept)
    moving = [e for e in entries if id(e) not in kept_ids]

    plan.list_lines = len(lines)
    plan.open_line, plan.closed_line, plan.section_end_line = open_at + 1, closed_at + 1, end
    plan.entries, plan.moving, plan.kept = entries, moving, kept
    plan.note_present = any(p[0] == "note" for p in pieces)
    plan.moved_bytes = sum(len(e.data) for e in moving)
    plan.moved_heads = sum(count_heads(e.data) for e in moving)
    plan.moved_one_liners = sum(1 for e in moving for line in e.lines if ONE_LINER_RE.match(line))
    plan.page_exists = page_data is not None
    plan.list_before, plan.page_before = list_data, page_data
    if not moving:
        plan.nothing = True
        return plan
    plan.nothing = False

    # The page: what it holds now, and what it will hold.
    if page_data is None:
        head = new_page_head(lines, list_path, page_stem, today)
        on_page = []
        base = head
    else:
        if page_data and not page_data.endswith(b"\n"):
            raise Refused("the closed page does not end with a line break; the next entry would join "
                          "its last line; nothing written")
        on_page = page_entries(split_lines(page_data), "the closed page", own_lines)
        base = page_data
    by_key = {}
    for e in on_page:
        by_key.setdefault(e.key, []).append(e)
    append, already = [], []
    for e in moving:
        held = by_key.get(e.key, [])
        if not held:
            append.append(e)
        elif len(held) == 1 and held[0].data == e.data:
            already.append(e)
        else:
            differ = [h.first for h in held if h.data != e.data]
            raise Refused("the closed page already holds an entry headed like the one at fault-list line "
                          "%d (%s), at page line %s, with other bytes%s; nothing written"
                          % (e.first, show(e.key), ", ".join(str(n) for n in (differ or [h.first for h in held])),
                             "" if len(held) == 1 else " (it holds that heading %d times)" % len(held)))
    plan.append, plan.already = append, already
    plan.kept_on_page = [e for e in kept if e.key in by_key]
    page_after = base + b"".join(e.data for e in append)
    plan.page_after = page_after

    # The list: the Closed section becomes the note, then any kept entries.
    note = note_line(page_stem)
    kept_data = b"".join(e.data for e in kept)
    new_body = note + b"\n" + kept_data         # the note, a blank line, the kept entries as they were
    prefix = b"".join(lines[:closed_at + 1])
    suffix = b"".join(lines[end:])
    list_after = prefix + new_body + suffix
    plan.list_after = list_after
    old_kept = b"".join(p[1] for p in pieces if p[0] != "entry")
    plan.added_bytes = len(new_body) - len(kept_data)        # the note line and blank lines written
    plan.dropped_bytes = len(old_kept)                       # blank lines and any old note removed

    # Checks on the plan, before anything is written.
    problems = []
    if not page_after.startswith(base) or (page_data is not None and not page_after.startswith(page_data)):
        problems.append("the planned page does not keep the old page as its first bytes")
    planned = page_entries(split_lines(page_after), "the planned closed page", own_lines)
    planned_by_key = {}
    for e in planned:
        planned_by_key.setdefault(e.key, []).append(e)
    for e in moving:
        found = planned_by_key.get(e.key, [])
        if len(found) != 1 or found[0].data != e.data:
            problems.append("entry at fault-list line %d is on the planned page %d times%s"
                            % (e.first, len(found), "" if len(found) != 1 else ", with other bytes"))
    if len(list_data) + plan.added_bytes - plan.dropped_bytes != len(list_after) + plan.moved_bytes:
        problems.append("bytes do not add up: %d + %d - %d != %d + %d" % (
            len(list_data), plan.added_bytes, plan.dropped_bytes, len(list_after), plan.moved_bytes))
    if count_heads(list_data) != count_heads(list_after) + plan.moved_heads:
        problems.append("headings do not add up: %d != %d + %d" % (
            count_heads(list_data), count_heads(list_after), plan.moved_heads))
    if count_heads(page_after) != count_heads(base) + sum(count_heads(e.data) for e in append):
        problems.append("the page's headings do not add up")
    if not (list_after.startswith(prefix) and list_after.endswith(suffix)
            and list_data.startswith(prefix) and list_data.endswith(suffix)):
        problems.append("the fault list outside its Closed section is not byte-identical")
    after_lines = split_lines(list_after)
    try:
        o2 = heading_index(after_lines, OPEN_HEAD, "the planned fault list")
        c2 = heading_index(after_lines, CLOSED_HEAD, "the planned fault list")
        if c2 < o2:
            problems.append("the planned fault list has Closed above Open")
        after_pieces = parse_section(after_lines[c2 + 1:section_end(after_lines, c2)], c2 + 1, lead,
                                     "the planned fault list", own_lines)
        if [e.data for e in entries_of(after_pieces)] != [e.data for e in kept]:
            problems.append("the planned Closed section holds other entries than those kept")
    except Refused as exc:
        problems.append(str(exc))
    if problems:
        raise Refused("internal check failed, nothing written: " + "; ".join(problems))
    return plan


# ------------------------------------------------------------------------- files and writing

def lane_roots():
    """None outside a helper, else the helper's write roots; refuses where they cannot be read
    (the rule vault-writes.py keeps)."""
    value = os.environ.get(LANE_WRITES_VAR)
    if value is None:
        marked = [m for m in LANE_MARKERS if m in os.environ]
        if marked:
            raise Refused("%s is set but %s is not: a helper whose write grants cannot be read writes "
                          "nothing; report the missing grant" % (marked[0], LANE_WRITES_VAR))
        return None
    roots = value.split(os.pathsep) if value else []
    if not roots or any(not os.path.isabs(r) for r in roots):
        raise Refused("%s is %r, not a list of absolute paths: nothing read or written"
                      % (LANE_WRITES_VAR, value))
    return [os.path.realpath(r) for r in roots]


def check_target(path, roots):
    if os.path.islink(path):
        raise Refused("%s is a symbolic link; a rename would replace the link, not its target; "
                      "nothing written" % path)
    if os.path.exists(path):
        if not os.path.isfile(path):
            raise Refused("%s is not a file; nothing written" % path)
        if os.stat(path).st_nlink > 1:
            raise Refused("%s has a second hard link, which a rename would leave behind; nothing "
                          "written" % path)
    if roots is not None:
        real = os.path.join(os.path.realpath(os.path.dirname(os.path.abspath(path))),
                            os.path.basename(path))
        if not any(real == r or real.startswith(r.rstrip(os.sep) + os.sep) for r in roots):
            raise Refused("%s is outside this helper's write grants (%s); report the missing grant "
                          "(`needs: <path> because <reason>`); nothing read or written"
                          % (path, os.pathsep.join(roots)))


def take_locks(paths):
    """The write tool's lock on each target's folder, in a fixed order."""
    if fcntl is None:
        raise Refused("this platform has no flock, so the sweep cannot keep the write tool out "
                      "while it writes; nothing written")
    for directory in sorted(set(os.path.dirname(os.path.abspath(p)) for p in paths)):
        fd = os.open(directory, os.O_RDONLY)
        _LOCKS.append(fd)
        deadline = time.monotonic() + LOCK_WAIT
        while True:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() >= deadline:
                    raise Refused("another writer has held the lock on %s for %g s; nothing written"
                                  % (directory, LOCK_WAIT))
                time.sleep(LOCK_POLL)


def release_locks():
    while _LOCKS:
        try:
            os.close(_LOCKS.pop())
        except OSError:
            pass


class Snap(object):
    """One read of a file: its bytes, their hash and its stat at that read (None: absent)."""
    def __init__(self, path):
        self.path = path
        try:
            with open(path, "rb") as handle:
                self.stat = os.fstat(handle.fileno())
                self.data = handle.read()
        except FileNotFoundError:
            self.stat, self.data = None, None
        self.sha = None if self.data is None else hashlib.sha256(self.data).hexdigest()


def changed(snap):
    """None when the file still holds what this run read (or is still absent), else the reason."""
    now = Snap(snap.path)
    if snap.data is None:
        return None if now.data is None else "it appeared since this run looked"
    if now.data is None:
        return "it is gone since this run read it"
    if now.sha != snap.sha:
        return "it changed since this run read it (sha256 %s then, %s now)" % (snap.sha[:12], now.sha[:12])
    last = os.stat(snap.path)
    if ((last.st_ino, last.st_dev, last.st_size, last.st_mtime_ns)
            != (now.stat.st_ino, now.stat.st_dev, now.stat.st_size, now.stat.st_mtime_ns)):
        return "it changed while this run read it again"
    return None


def create_new(tmp, path, code):
    """Put the finished temp file at a path that must not exist: a hard link, which fails rather
    than overwrite. Where the folder refuses hard links (a cloud-synced folder may), claim the name
    with an exclusive create, which also fails rather than overwrite, then rename the temp file
    over that empty claim: a reader sees no file, an empty one, or the whole page."""
    try:
        os.link(tmp, path)
        os.unlink(tmp)
        return
    except FileExistsError:
        raise Refused("%s: it appeared since this run looked" % path, code)
    except OSError:
        pass
    try:
        os.close(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600))
    except FileExistsError:
        raise Refused("%s: it appeared since this run looked" % path, code)
    os.replace(tmp, path)


def write_checked(snap, data, mode, others, code):
    """Temp file beside the target, fsync, mode, check every snapshot, then one rename (a new
    file: a link, which never overwrites). Refuses with `code` if a snapshot changed."""
    path = snap.path
    directory = os.path.dirname(os.path.abspath(path))
    fd, tmp = tempfile.mkstemp(prefix=".sweep-closed-", suffix=".tmp", dir=directory)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp, mode)
        for s in [snap] + list(others):
            reason = changed(s)
            if reason is not None:
                raise Refused("%s: %s" % (s.path, reason), code)
        if snap.data is None:
            create_new(tmp, path, code)
        else:
            os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    try:
        dfd = os.open(directory, os.O_RDONLY)
        try:
            os.fsync(dfd)
        finally:
            os.close(dfd)
    except OSError:
        pass


def read_back(path, want, code, what):
    with open(path, "rb") as handle:
        got = handle.read()
    if got != want:
        raise Refused("%s: the read-back differs from what was written (%d bytes read, %d written); "
                      "another writer may have replaced it" % (what, len(got), len(want)), code)


# ---------------------------------------------------------------------------------- the run

def summary(plan, list_path, page_path):
    out = []
    out.append("fault list: %s: %d bytes, %d lines; '## Closed' at line %d, its section ends at line %d"
               % (list_path, len(plan.list_before), plan.list_lines, plan.closed_line, plan.section_end_line))
    out.append("closed entries: %d (%d under a '### ' heading, %d one-line entries outside one); "
               "note line present: %s" % (
                   len(plan.entries), sum(1 for e in plan.entries if ENTRY_HEAD_RE.match(e.key)),
                   sum(1 for e in plan.entries if not ENTRY_HEAD_RE.match(e.key)),
                   "yes" if plan.note_present else "no"))
    if plan.kept:
        out.append("kept on the list (--keep-from): %d entries, %d bytes" % (
            len(plan.kept), sum(len(e.data) for e in plan.kept)))
    if plan.nothing:
        out.append("nothing to move: no closed entry to sweep; nothing written")
        return out
    out.append("to move: %d entries, %d bytes; '### ' headings among them: %d; dated one-line bullets "
               "inside them: %d" % (len(plan.moving), plan.moved_bytes, plan.moved_heads, plan.moved_one_liners))
    out.append("first: line %d: %s" % (plan.moving[0].first, show(plan.moving[0].key)))
    out.append("last:  line %d: %s" % (plan.moving[-1].first, show(plan.moving[-1].key)))
    if plan.page_exists:
        out.append("closed page: %s: %d bytes now" % (page_path, len(plan.page_before)))
    else:
        out.append("closed page: %s: absent; created with its frontmatter and sections" % page_path)
    out.append("closed page gains %d entries (%d bytes); already on it, byte-identical, not appended "
               "again: %d" % (len(plan.append), sum(len(e.data) for e in plan.append), len(plan.already)))
    if plan.kept_on_page:
        out.append("kept entries already on the closed page too: %d (a later sweep takes them off the list)"
                   % len(plan.kept_on_page))
    out.append("after: fault list %d bytes; closed page %d bytes" % (len(plan.list_after), len(plan.page_after)))
    out.append("check bytes: %d before + %d note added - %d blank/note dropped = %d after + %d moved: ok" % (
        len(plan.list_before), plan.added_bytes, plan.dropped_bytes, len(plan.list_after), plan.moved_bytes))
    out.append("check headings: %d before = %d after + %d moved: ok" % (
        count_heads(plan.list_before), count_heads(plan.list_after), plan.moved_heads))
    out.append("check page: each moved entry found once by its full heading, byte-identical; the old "
               "page is the new page's first bytes: ok")
    return out


def run(argv):
    parser = argparse.ArgumentParser(
        prog="sweep_closed.py",
        description="Move the fault list's closed entries to its append-only closed page.")
    parser.add_argument("fault_list")
    parser.add_argument("closed_page")
    parser.add_argument("--apply", action="store_true", help="write; without it, a dry run")
    parser.add_argument("--keep-from", dest="keep_from", metavar="YYYY-MM-DD",
                        help="keep on the list every entry whose text holds a date on or after this day")
    args = parser.parse_args(argv)
    keep_from = None
    if args.keep_from is not None:
        try:
            keep_from = datetime.date.fromisoformat(args.keep_from)
        except ValueError:
            raise Refused("--keep-from %r is not a date YYYY-MM-DD" % args.keep_from)
    list_path, page_path = args.fault_list, args.closed_page
    if os.path.abspath(list_path) == os.path.abspath(page_path):
        raise Refused("the fault list and the closed page are one path")
    roots = lane_roots()
    for path in (list_path, page_path):
        check_target(path, roots)
    if not os.path.isfile(list_path):
        raise Refused("no fault list at %s" % list_path)
    if args.apply:
        take_locks([list_path, page_path])
    list_snap, page_snap = Snap(list_path), Snap(page_path)
    if list_snap.data is None:
        raise Refused("no fault list at %s" % list_path)
    try:
        list_snap.data.decode("utf-8")
        if page_snap.data is not None:
            page_snap.data.decode("utf-8")
    except UnicodeDecodeError:
        raise Refused("a target is not UTF-8; nothing written")
    plan = plan_sweep(list_path, list_snap.data, page_path, page_snap.data, datetime.date.today(), keep_from)
    for line in summary(plan, list_path, page_path):
        print(line)
    if plan.nothing:
        return 0
    if not args.apply:
        print("dry run: nothing written (add --apply to write)")
        return 0
    checkpoint("planned")
    list_mode = stat.S_IMODE(list_snap.stat.st_mode)
    page_mode = stat.S_IMODE(page_snap.stat.st_mode) if page_snap.stat is not None else list_mode
    if plan.page_after != page_snap.data:
        write_checked(page_snap, plan.page_after, page_mode, [list_snap], 2)
        _STATE["page_written"] = True
        read_back(page_path, plan.page_after, 3, "the closed page")
        print("wrote the closed page: %s (%d bytes)" % (page_path, len(plan.page_after)))
    checkpoint("page-written")
    write_checked(list_snap, plan.list_after, list_mode, [], 3)
    read_back(list_path, plan.list_after, 3, "the fault list")
    print("wrote the fault list: %s (%d bytes)" % (list_path, len(plan.list_after)))
    print("done: %d entries moved" % len(plan.moving))
    return 0


def main(argv=None):
    _STATE["page_written"] = False
    try:
        return run(sys.argv[1:] if argv is None else argv)
    except Refused as exc:
        if exc.code == 3:
            print("refused after the closed page was written: %s. The closed page holds the entries and "
                  "the fault list still holds them too (a duplicate, never a loss); run the sweep again "
                  "to finish." % exc)
        else:
            print("refused: %s" % exc)
        return exc.code
    except OSError as exc:                  # a full disk, a refused rename: one line, the state said
        if _STATE["page_written"]:
            print("refused after the closed page was written: %s. The closed page holds the entries and "
                  "the fault list still holds them too (a duplicate, never a loss); run the sweep again "
                  "to finish." % exc)
            return 3
        print("refused: %s; the fault list is unchanged and the closed page was not written" % exc)
        return 2
    finally:
        release_locks()


if __name__ == "__main__":
    sys.exit(main())
