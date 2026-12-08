#!/usr/bin/env bash
# test_check_kinds.sh — regression fixtures for check-kinds.py (lint Step 2j) and for the two
# programs that must agree with it about kind lines: check-required-sections.py, which has to pass
# a page that carries them, and the delegate skill's copy-entries.py, which reads the same form.
#
# check-kinds.py warns and lists; it blocks nothing. So each leg is a case that must be listed and a
# case that must not, on a fixture vault under a fresh mktemp -d that is removed at exit:
#   1. a sound vault stays silent, with non-zero counts (its control);
#   2. kind lines, by the one form of CLAUDE.md section 4: a line directly under its heading, a line
#      after a blank line and a line with several ids are read; a line that starts like a kind line
#      and is not one is listed as a kind line no program reads; an id no entry of the section bears
#      is listed;
#   3. quotations: a quoted line that left its turn file is listed; an excerpt, an elision, a note
#      naming two chats, a run id between the occasion and the quotation, a callout opener and a
#      chat with no turn file are not;
#   4. premises: a wrong root, an unknown flag, no page, an unreadable page or turn file exit 2 and
#      never read as clean;
#   5. check-required-sections.py prints the same lines for a page with and without kind lines, and
#      still catches the twin that lacks its section;
#   6. one reader: its source is byte for byte the same here and in copy-entries.py, and both
#      programs take the same lines for kind lines and for near misses;
#   7. the check writes nothing: checksum manifests before and after, with a control byte, and a
#      source grep for write calls with its own control.
# No model is called and no vault file is changed.
# Run:  bash test_check_kinds.sh      (last line: PASS n/n or FAIL k/n; exit 0 only on PASS)
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
KINDS="$HERE/check-kinds.py"
SECTIONS="$HERE/check-required-sections.py"
COPY="$HERE/../delegate/copy-entries.py"
PY="python3 -B"
TMP="$(mktemp -d)" || exit 2
trap 'chmod -R u+rwX "$TMP"; rm -rf "$TMP"' EXIT
PASS=0; FAIL=0
ok(){ PASS=$((PASS+1)); printf '    ok   — %s\n' "$1"; }
no(){ FAIL=$((FAIL+1)); printf '  FAIL   — %s\n' "$1"; }
manifest(){ (cd "$1" && find . -type f ! -name '*.pyc' -print0 | sort -z | xargs -0 shasum -a 256 | shasum -a 256); }
# has <name> <expected exit> <pattern> <command...>: the exit and a line matching the pattern
has(){ local name="$1" want="$2" pat="$3"; shift 3; local out rc
  out="$("$@" 2>&1)"; rc=$?
  if [ "$rc" = "$want" ] && printf '%s\n' "$out" | grep -q -- "$pat"; then ok "$name"
  else no "$name (exit $rc, wanted $want; pattern: $pat)"; printf '%s\n' "$out" | tail -4 | sed 's/^/        /'; fi; }
# hasnt <name> <expected exit> <pattern> <command...>: the exit, and no line matching the pattern
hasnt(){ local name="$1" want="$2" pat="$3"; shift 3; local out rc
  out="$("$@" 2>&1)"; rc=$?
  if [ "$rc" = "$want" ] && ! printf '%s\n' "$out" | grep -q -- "$pat"; then ok "$name"
  else no "$name (exit $rc, wanted $want; must not show: $pat)"; printf '%s\n' "$out" | tail -4 | sed 's/^/        /'; fi; }
# warns <name> <n> <fixed text> <vault>: exit 1, exactly n WARN lines, one of them opening with the text
warns(){ local name="$1" n="$2" text="$3" vault="$4" out rc got
  out="$($PY "$KINDS" --vault "$vault" 2>&1)"; rc=$?
  got="$(printf '%s\n' "$out" | grep -c '^WARN ')"
  if [ "$rc" = 1 ] && [ "$got" = "$n" ] && printf '%s\n' "$out" | cut -c1-"$((5 + ${#text}))" | grep -qxF -- "WARN $text"; then ok "$name"
  else no "$name (exit $rc, wanted 1; $got WARN lines, wanted $n; wanted a line opening: WARN $text)"; printf '%s\n' "$out" | tail -4 | cut -c1-240 | sed 's/^/        /'; fi; }

# mkvault <dir>: a sound two-page vault. The lessons page carries a kind line directly under
# `## Rules` with two ids, and a group's own line after a blank line. The design page carries a line
# under each of three headings, one of them after a blank line with ids in three line forms, lines
# that only look like kind lines where none is read (a fence, a comment, a quotation, a list item
# below other text), and dated notes whose quotations stand in the turn files of the chats they name.
mkvault(){ local v="$1"; rm -rf "$v"
  mkdir -p "$v/raw/owner-turns/cold" "$v/wiki/experience" "$v/wiki/developments"
  cat > "$v/raw/owner-turns/cold/2026-01-02-0a1b2c3d-t001.md" <<'TURN_FILE_END'
# Decisions file of session 0a1b2c3d-0000-4000-8000-000000000001

## Turn 3 · 2026-01-02T10:00:00.000Z

> keep the page short, and show me the numbers first
>
> then ask before you send anything
TURN_FILE_END
  cat > "$v/raw/owner-turns/2026-01-05-9f8e7d6c-t004.md" <<'TURN_FILE_END'
# Decisions file of session 9f8e7d6c-0000-4000-8000-000000000002

## Turn 4 · 2026-01-05T09:00:00.000Z

> yes to the second option, but only for the long pages
TURN_FILE_END
  cat > "$v/raw/owner-turns/2026-01-07-20260107-t001.md" <<'TURN_FILE_END'
# Decisions file of session 20260107-0000-4000-8000-000000000003

## Turn 1 · 2026-01-07T09:00:00.000Z

> a chat whose id looks like a date still has its words
TURN_FILE_END
  cat > "$v/wiki/experience/alpha.md" <<'PAGE_END'
---
title: "Alpha"
type: synthesis
sources: [wiki/developments/design.md]
---

**Feature:** alpha · **Moment:** m · **Read by:** `x` (y) · **Multi-agent pattern:** one agent

## Rules
Kinds: rule; E8 procedure; E9 standing description
### Before anything
E1. Do the first thing. (owner · 2026-01-01 · his words · [[design]])
### Step 2: the look

Kinds: fact
E4. The look has four colours. (lesson · 2026-01-04 · taught · [[design]])
E8. Upload, then post the issue, then close it. (lesson · 2026-01-05 · taught · [[design]])
E9. The builder is one seat. (lesson · 2026-01-06 · taught · [[design]])
E80. A label that only begins like E8. (lesson · 2026-01-07 · taught · [[design]])

## Sources Used
- [[design]]

## Related
- [[design]]
PAGE_END
  cat > "$v/wiki/developments/design.md" <<'PAGE_END'
---
title: "Design"
type: development
---

## What it is
Kinds: standing description
The page describes one design.
- Kind: a word used in prose, below other text, is no kind line and no near miss.

## Decisions

Kinds: rule; D3 fact; A1 procedure; F12 fact
- **D3** The table has four rows.
| A1 | run the three steps |
### F12 — the fourth row
It was added later.

## How to run it
Kinds: procedure
1. Run the first step.

```
Kinds: nonsense inside a fence is not a kind line
```
<!-- a comment that runs over lines
Kinds: nonsense inside a comment is not a kind line
-->
> Kinds: nonsense inside a quotation is not a kind line

## A later section
G7. An entry that stands under the heading after.

## Dated owner notes

### 2026-01-02 — numbers first
Occasion: his talk with session 0a1b2c3d, turn 3.
> [!quote] His words
> keep the page short, and show me the numbers first
>
> then ask before you send anything
- A reading (job-20260103-b, work line W-20260103-2, commit 0123abcd): numbers lead.

Excerpts of the same turn:
> show me the numbers first
> keep the page short [...] ask before you send anything

### 2026-01-05 — the long pages
Occasion: the turn file `raw/owner-turns/2026-01-05-9f8e7d6c-t004.md`.
> yes to the second option, but only for the long pages

Later words, to session 5e5e5e5e, whose turns are not filed:
> a line no turn file on disk can settle

### 2026-01-06 — no record named
> words with no chat named above them

### 2026-01-07 — a chat whose id looks like a date
Occasion: session 20260107, turn 1.
> a chat whose id looks like a date still has its words

## Sources Used
- [[alpha]]
PAGE_END
}
# plant <vault> <page> <old line, whole> <new line>: one exact line replaced (asserted once)
plant(){ python3 -B -c '
import sys
path, old, new = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(path, encoding="utf-8").read()
lines = text.split("\n")
assert lines.count(old) == 1, "the line to replace stands %d times: %r" % (lines.count(old), old)
lines[lines.index(old)] = new
open(path, "w", encoding="utf-8").write("\n".join(lines))
' "$1/$2" "$3" "$4" || no "fixture: could not plant in $2"; }
# at <vault> <page> <line, whole>: the number of the one line that equals it
at(){ grep -nxF -- "$3" "$1/$2" | cut -d: -f1; }
DESIGN=wiki/developments/design.md; ALPHA=wiki/experience/alpha.md

V="$TMP/v"; mkvault "$V"
before_fixture="$(manifest "$V")"; before_home="$(manifest "$HERE")"

printf '\n--- 1. a sound vault stays silent, with its counts ---\n'
has "two sound pages: nothing listed, every count non-zero" 0 'pages 2 · kind lines 5 · ids named 5 · quoted lines 9 · compared with a turn file 6 · not compared 3 · turn files 3 · warnings 0' $PY "$KINDS" --vault "$V"
hasnt "a sound vault prints no WARN line" 0 '^WARN' $PY "$KINDS" --vault "$V"
has "the in-memory control prints on every run" 0 '^control: a sound kind line' $PY "$KINDS" --vault "$V"
[ "$before_fixture" = "$(manifest "$V")" ] && ok "the check leaves its fixture byte-identical" || no "the check wrote to its fixture"

printf '\n--- 2. kind lines: the one form ---\n'
# Read: each of the three places is shown read by an id planted there that no entry bears.
mkvault "$V"; plant "$V" $ALPHA 'Kinds: rule; E8 procedure; E9 standing description' 'Kinds: rule; E77 procedure; E9 standing description'
warns "a line directly under its heading is read: its first id is looked for" 1 "unknown id: $ALPHA line $(at "$V" $ALPHA 'Kinds: rule; E77 procedure; E9 standing description'): E77 opens no line of its section" "$V"
mkvault "$V"; plant "$V" $ALPHA 'Kinds: rule; E8 procedure; E9 standing description' 'Kinds: rule; E8 procedure; E78 standing description'
warns "the second id on a line is read too" 1 "unknown id: $ALPHA line $(at "$V" $ALPHA 'Kinds: rule; E8 procedure; E78 standing description'): E78 opens no line of its section" "$V"
mkvault "$V"; plant "$V" $DESIGN 'Kinds: rule; D3 fact; A1 procedure; F12 fact' 'Kinds: rule; D3 fact; A9 procedure; F12 fact'
warns "a line after a blank line is read, three ids and all" 1 "unknown id: $DESIGN line $(at "$V" $DESIGN 'Kinds: rule; D3 fact; A9 procedure; F12 fact'): A9 opens no line of its section" "$V"
mkvault "$V"; plant "$V" $ALPHA 'E8. Upload, then post the issue, then close it. (lesson · 2026-01-05 · taught · [[design]])' 'An entry that lost its label.'
warns "an id that only begins another label is unknown: E8 is not E80" 1 "unknown id: $ALPHA line 10: E8 opens no line of its section" "$V"
mkvault "$V"; plant "$V" $DESIGN 'Kinds: procedure' 'Kinds: procedure; D3 fact'
warns "an id that stands in the section before is unknown in this one" 1 "unknown id: $DESIGN line $(at "$V" $DESIGN 'Kinds: procedure; D3 fact'): D3 opens no line of its section" "$V"
mkvault "$V"; plant "$V" $DESIGN 'Kinds: procedure' 'Kinds: procedure; G7 fact'
warns "an id that stands under the next heading of the same level is unknown too: a section ends there" 1 "unknown id: $DESIGN line $(at "$V" $DESIGN 'Kinds: procedure; G7 fact'): G7 opens no line of its section" "$V"
# Near misses: each stands in the kind line's place under `## How to run it`. The first seven are
# the forms the kind-line grammar names; none is read, each is listed as it stands.
n=0
while IFS= read -r miss; do
  [ -z "$miss" ] && continue
  n=$((n+1))
  mkvault "$V"; plant "$V" $DESIGN 'Kinds: procedure' "$miss"
  warns "a near miss is listed as a kind line no program reads: $miss" 1 "a kind line no program reads: $DESIGN line $(at "$V" $DESIGN "$miss"): \"$miss\" is not in the form" "$V"
done <<'NEAR_MISSES_END'
kinds: procedure
Kind: procedure
**Kinds:** procedure
- Kinds: procedure
Kinds: Procedure
Kinds: procedure; 1 fact
Kinds: procedure; E8. fact
Kinds:procedure
Kinds: procedure; fact
Kinds: procedure;E8 fact
Kinds: procedure; E8 fact;
Kinds: procedures
Kinds:
NEAR_MISSES_END
[ "$n" = 13 ] && ok "thirteen near misses were tried" || no "the near-miss list ran $n times, not 13"
mkvault "$V"; plant "$V" $DESIGN 'Kinds: procedure' 'Kinds: procedures'
has "a near miss is not counted as a kind line" 1 'kind lines 4 · ids named 5' $PY "$KINDS" --vault "$V"
mkvault "$V"; plant "$V" $DESIGN '1. Run the first step.' 'Kinds: fact'
warns "a kind line below other text is listed as read by no program" 1 "a kind line no program reads: $DESIGN line $(at "$V" $DESIGN 'Kinds: fact'): it does not stand directly under a heading" "$V"
mkvault "$V"; plant "$V" $DESIGN 'Kinds: standing description' '<!-- a comment between the heading and the line -->
Kinds: standing description'
warns "a line after a comment is not the first line after its heading" 1 "a kind line no program reads: $DESIGN line $(at "$V" $DESIGN 'Kinds: standing description'): it does not stand directly under a heading" "$V"
mkvault "$V"; printf -- '---\ntitle: "One"\ntype: concept\n---\n\nKinds: procedure\nText above the first heading has no kind line.\n\n## Related\n- [[design]]\n' > "$V/wiki/developments/one.md"
warns "a kind line above a page's first heading is read by no program" 1 "a kind line no program reads: wiki/developments/one.md line 6: it does not stand directly under a heading" "$V"
mkvault "$V"; printf -- '## [2026-01-01] note | a log entry\nKinds: nonsense in the log\n' > "$V/wiki/log.md"
hasnt "wiki/log.md is not scanned" 0 '^WARN' $PY "$KINDS" --vault "$V"
mkvault "$V"; rm "$V/$DESIGN"; sed -i '' '/^Kinds:/d' "$V/$ALPHA"
has "no kind line at all prints the state" 0 'no page carries a kind line in the form (a state' $PY "$KINDS" --vault "$V"

printf '\n--- 3. quotations ---\n'
mkvault "$V"; plant "$V" $DESIGN '> keep the page short, and show me the numbers first' '> keep the page short, and show me the totals first'
warns "a quotation altered by one word is listed, with its turn file" 1 "quotation not in its home: $DESIGN line $(at "$V" $DESIGN '> keep the page short, and show me the totals first'): \"keep the page short, and show me the totals first\" stands in no turn file its note names (raw/owner-turns/cold/2026-01-02-0a1b2c3d-t001.md)" "$V"
mkvault "$V"; plant "$V" $DESIGN '> show me the numbers first' '> show me the totals first'
warns "a job id and a work-line id that hold a date, and a commit hash, above a quotation do not switch its comparison off" 1 "quotation not in its home: $DESIGN line $(at "$V" $DESIGN '> show me the totals first'): \"show me the totals first\" stands in no turn file its note names (raw/owner-turns/cold/2026-01-02-0a1b2c3d-t001.md)" "$V"
mkvault "$V"; plant "$V" $DESIGN '> keep the page short [...] ask before you send anything' '> keep the page short [...] ask after you send anything'
warns "an altered part after an elision is listed" 1 "quotation not in its home: $DESIGN line $(at "$V" $DESIGN '> keep the page short [...] ask after you send anything'):" "$V"
mkvault "$V"; plant "$V" $DESIGN '> yes to the second option, but only for the long pages' '> yes to the first option, but only for the long pages'
warns "a quotation whose turn file is named by path is compared" 1 "quotation not in its home: $DESIGN line $(at "$V" $DESIGN '> yes to the first option, but only for the long pages'): \"yes to the first option, but only for the long pages\" stands in no turn file its note names (raw/owner-turns/2026-01-05-9f8e7d6c-t004.md)" "$V"
mkvault "$V"; plant "$V" $DESIGN '> a chat whose id looks like a date still has its words' '> a chat whose id looks like a date still had its words'
warns "a date-shaped token names a chat where a turn file bears it" 1 "quotation not in its home: $DESIGN line $(at "$V" $DESIGN '> a chat whose id looks like a date still had its words'):" "$V"
mkvault "$V"; plant "$V" $DESIGN '> a line no turn file on disk can settle' '> any other line no turn file on disk can settle'
hasnt "a chat with no turn file leaves its quotation uncompared, whatever chats stand above" 0 '^WARN' $PY "$KINDS" --vault "$V"
mkvault "$V"; plant "$V" $DESIGN '> words with no chat named above them' '> other words with no chat named above them'
hasnt "a quotation whose note names no chat is not compared" 0 '^WARN' $PY "$KINDS" --vault "$V"
mkvault "$V"; plant "$V" $DESIGN '- A reading (job-20260103-b, work line W-20260103-2, commit 0123abcd): numbers lead.' '- A reading (session 9f8e7d6c, 2026-01-03): numbers lead.'
hasnt "a reading that names another chat does not hide the note's own" 0 '^WARN' $PY "$KINDS" --vault "$V"
mkvault "$V"; plant "$V" $DESIGN '> [!quote] His words' '> [!quote] His words, which stand in no turn file'
has "a callout opener is no quotation: not counted, not compared, not listed" 0 'quoted lines 9 · compared with a turn file 6 · not compared 3 · turn files 3 · warnings 0' $PY "$KINDS" --vault "$V"
mkvault "$V"; plant "$V" $DESIGN '> show me the numbers first' '> Decisions file of session 0a1b2c3d-0000-4000-8000-000000000001'
warns "only the quoted lines of a turn file are his words: its heading is no home" 1 "quotation not in its home: $DESIGN line $(at "$V" $DESIGN '> Decisions file of session 0a1b2c3d-0000-4000-8000-000000000001'):" "$V"
mkvault "$V"; rm "$V/raw/owner-turns/cold/2026-01-02-0a1b2c3d-t001.md"
has "with its turn file gone a quotation is counted, never listed" 0 'compared with a turn file 2 · not compared 7 · turn files 2 · warnings 0' $PY "$KINDS" --vault "$V"
mkvault "$V"; rm -rf "$V/raw/owner-turns"
has "no turn file at all prints the state" 0 'no quotation was compared with a turn file (a state)' $PY "$KINDS" --vault "$V"

printf '\n--- 4. premises: never clean when it could not finish ---\n'
mkdir -p "$TMP/notvault/wiki"
has "a root that is no vault exits 2" 2 'PROBE FAILED: .* is not a vault root' $PY "$KINDS" --vault "$TMP/notvault"
has "an unknown flag exits 2" 2 'usage:' $PY "$KINDS" --nonsense
has "--vault with no folder exits 2" 2 'usage:' $PY "$KINDS" --vault
mkdir -p "$TMP/empty/raw" "$TMP/empty/wiki"
has "a vault with no page exits 2" 2 'PROBE FAILED: .* holds no .md page' $PY "$KINDS" --vault "$TMP/empty"
mkvault "$V"; chmod 000 "$V/$ALPHA"
has "an unreadable page exits 2 and is named" 2 "PROBE FAILED: cannot read $ALPHA" $PY "$KINDS" --vault "$V"
chmod 644 "$V/$ALPHA"
mkvault "$V"; printf '## Rules\nKinds: rule\n\xff\xfe not UTF-8\n' > "$V/wiki/developments/bytes.md"
has "a page that is not UTF-8 exits 2 and is named" 2 'PROBE FAILED: cannot read wiki/developments/bytes.md' $PY "$KINDS" --vault "$V"
mkvault "$V"; chmod 000 "$V/raw/owner-turns/cold/2026-01-02-0a1b2c3d-t001.md"
has "an unreadable turn file exits 2 and is named" 2 'PROBE FAILED: cannot read raw/owner-turns/cold/2026-01-02-0a1b2c3d-t001.md' $PY "$KINDS" --vault "$V"
chmod 644 "$V/raw/owner-turns/cold/2026-01-02-0a1b2c3d-t001.md"

printf '\n--- 5. check-required-sections.py reads a page with kind lines as it reads one without ---\n'
mkvault "$V"
W="$TMP/w"; rm -rf "$W"; cp -R "$V" "$W"
for page in $ALPHA $DESIGN; do grep -v '^Kinds:' "$V/$page" > "$W/$page"; done
with="$($PY "$SECTIONS" --vault "$V" 2>&1)"; rc_with=$?
without="$($PY "$SECTIONS" --vault "$W" 2>&1)"; rc_without=$?
[ "$(grep -c '^Kinds:' "$V/$DESIGN")" = 5 ] && [ "$(grep -c '^Kinds:' "$W/$DESIGN")" = 0 ] \
  && ok "the two fixtures differ only by lines that open Kinds: (5 on the design page, one inside a fence and one inside a comment; 0 on its twin)" || no "the twin fixtures are not twins"
[ "$rc_with" = 0 ] && [ "$rc_without" = 0 ] && [ "$with" = "$without" ] && printf '%s\n' "$with" | grep -q '^MISSING REQUIRED SECTIONS: 0 page(s)' \
  && ok "pages with kind lines pass, and every line printed equals the twin's without them" \
  || { no "the section check differs with kind lines (exit $rc_with against $rc_without)"; diff <(printf '%s\n' "$with") <(printf '%s\n' "$without") | head -6 | sed 's/^/        /'; }
plant "$V" $DESIGN '## Sources Used' '## Sources'
has "control: a page with kind lines that lacks its section is still caught" 1 "$DESIGN · development · ## Sources Used" $PY "$SECTIONS" --vault "$V"
mkvault "$V"; plant "$V" $DESIGN '## Sources Used' 'Kinds: fact'
has "control: a kind line is no heading and stands in for none" 1 "$DESIGN · development · ## Sources Used" $PY "$SECTIONS" --vault "$V"

printf '\n--- 6. one reader in both programs ---\n'
if [ -f "$COPY" ]; then
  block(){ awk '/^# --- the kind line reader/{p=1} p; /^# --- end of the kind line reader/{p=0}' "$1"; }
  [ -n "$(block "$KINDS")" ] && [ "$(block "$KINDS")" = "$(block "$COPY")" ] && [ "$(block "$KINDS" | grep -c '^def ')" = 2 ] \
    && ok "the kind line reader is byte for byte the same in copy-entries.py (two functions, their patterns and the four kinds)" \
    || no "the kind line reader differs between check-kinds.py and copy-entries.py"
  agree="$(python3 -B -c '
import importlib.util, sys
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module
a, b = load("check_kinds", sys.argv[1]), load("copy_entries", sys.argv[2])
read = ["Kinds: rule", "Kinds: standing description", "Kinds: rule; E8 procedure", "Kinds: rule; E8 procedure; BW36 standing description"]
miss = ["kinds: rule", "Kind: rule", "**Kinds:** rule", "- Kinds: rule", "Kinds: Rule", "Kinds: rule; 4 fact", "Kinds: rule; E8. fact",
        "Kinds: rule ", " Kinds: rule", "Kinds:  rule", "Kinds: rule; fact", "Kinds: rule, E8 fact", "Kinds: rule; e8 fact", "Kinds: rule; E8 fact;"]
neither = ["Kinds of work: three", "The kinds: four", "E1. Kinds: rule", "## Kinds: rule", ""]
good = (all(m.read_kind_line(l) is not None and not m.near_miss(l) for m in (a, b) for l in read)
        and all(m.read_kind_line(l) is None and m.near_miss(l) for m in (a, b) for l in miss)
        and all(m.read_kind_line(l) is None and not m.near_miss(l) for m in (a, b) for l in neither)
        and a.read_kind_line(read[3]) == ("rule", [("E8", "procedure"), ("BW36", "standing description")]))
print("same" if good and a.KINDS == b.KINDS else "differ", len(read), len(miss), len(neither))
' "$KINDS" "$COPY" 2>&1)"
  [ "$agree" = "same 4 14 5" ] && ok "both programs read 4 sample lines as kind lines, 14 as near misses and 5 as neither" || no "the two programs read kind lines differently ($agree)"
  mkvault "$V"
  out="$($PY "$COPY" --kind procedure "$V/$ALPHA" 2>&1)"; rc=$?
  [ "$rc" = 0 ] && [ "$(printf '%s\n' "$out" | grep -c '^E8\. ')" = 1 ] && [ "$(printf '%s\n' "$out" | wc -l | tr -d ' ')" = 1 ] \
    && ok "the page this check passes hands over its one procedure by kind" || no "copy-entries.py did not copy the procedure of a page this check passes (exit $rc)"
  for miss in 'kinds: fact' '**Kinds:** fact' 'Kinds: fact; 4 procedure'; do
    mkvault "$V"; plant "$V" $ALPHA 'Kinds: fact' "$miss"; line="$(at "$V" $ALPHA "$miss")"
    listed="$($PY "$KINDS" --vault "$V" 2>&1 | grep -c "^WARN a kind line no program reads: $ALPHA line $line: ")"
    $PY "$COPY" --kind rule "$V/$ALPHA" > "$TMP/copy.out" 2> "$TMP/copy.err"; rc=$?
    [ "$listed" = 1 ] && [ "$rc" = 2 ] && [ ! -s "$TMP/copy.out" ] && grep -q "^copy-entries: line $line is a kind line no program reads" "$TMP/copy.err" \
      && ok "the same line is listed by lint and stops a copy by kind: $miss" || no "lint and the copy command disagree on: $miss (listed $listed, copy exit $rc)"
  done
else
  printf '    note — no copy-entries.py beside this copy of the lint skill: the agreement legs did not run\n'
  no "the agreement legs need ../delegate/copy-entries.py"
fi

printf '\n--- 7. the check writes nothing (must run last) ---\n'
mkvault "$V"; before_fixture="$(manifest "$V")"
$PY "$KINDS" --vault "$V" > /dev/null 2>&1
[ "$before_fixture" = "$(manifest "$V")" ] && ok "the fixture is byte-identical after a run" || no "a run changed the fixture"
[ "$before_home" = "$(manifest "$HERE")" ] && ok "this folder is byte-identical after every run" || no "a run changed this folder"
printf 'x' >> "$V/$DESIGN"
[ "$before_fixture" != "$(manifest "$V")" ] && ok "control: one byte added to a fixture page changes the manifest" || no "control: the manifest missed a changed byte"
WRITES='open([^)]*["'"'"'][wax+]\|\.write_text\|\.write_bytes\|os\.remove\|os\.unlink\|os\.rename\|os\.replace\|shutil\.\|subprocess\|os\.system\|mkdir\|rmtree'
hits="$(grep -c -- "$WRITES" "$KINDS")"
[ "$hits" = 0 ] && ok "the source holds no call that writes, moves, deletes or starts a program" || no "the source holds $hits such line(s)"
printf 'with open(p, "w") as fh:\n' > "$TMP/control.py"
[ "$(grep -c -- "$WRITES" "$TMP/control.py")" = 1 ] && ok "control: the same grep finds a planted write call" || no "control: the grep missed a planted write call"

N=$((PASS + FAIL))
printf '\n'
if [ "$FAIL" -eq 0 ]; then printf 'PASS %d/%d\n' "$PASS" "$N"; else printf 'FAIL %d/%d\n' "$FAIL" "$N"; fi
[ "$FAIL" -eq 0 ]
