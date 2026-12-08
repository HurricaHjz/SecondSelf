#!/usr/bin/env bash
# test_copy_entries.sh — regression fixtures for copy-entries.py, the command that copies a lessons
# page's entries into a brief (delegate section 3, "Experience pages").
#
# What it proves, each on a fixture under a fresh mktemp -d that is removed at exit:
#   1. with no address the output is byte for byte what the one-line awk it replaces printed, on the
#      fixture and on every lessons page that stands beside this copy of the skill (read, never
#      written; a copy with no such page says so and runs the fixture alone);
#   2. an id, a group and a kind each copy the entries they name, whole, in the page's order;
#   3. a wrong address prints nothing on stdout, names the fault on stderr and exits 2;
#   4. the one kind-line form (CLAUDE.md section 4, Kinds): a line directly under its heading, a line
#      after a blank line and a line with two ids are read; a section with no line takes the first
#      guess; every line that starts like a kind line and is not one is read as no kind and stops a
#      copy by kind, and only a copy by kind;
#   5. the program writes nothing: a checksum manifest of the fixture and of this folder before and
#      after every run, with a control byte the manifest must catch, and a source grep for write
#      calls with its own control.
# No model is called and no vault file is changed.
# Run:  bash test_copy_entries.sh      (last line: PASS n/n or FAIL k/n; exit 0 only on PASS)
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
COPY="$HERE/copy-entries.py"
PY="python3 -B"
# The line the program replaces, kept here as the reference for leg 1.
old_awk(){ awk '/^## /{r=($0 ~ /^## Rules *$/); next} r && /^[A-Z][0-9]+\. /' "$1"; }

TMP="$(mktemp -d)" || exit 2
trap 'rm -rf "$TMP"' EXIT
PASS=0; FAIL=0
ok(){ PASS=$((PASS+1)); printf '    ok   — %s\n' "$1"; }
no(){ FAIL=$((FAIL+1)); printf '  FAIL   — %s\n' "$1"; }
manifest(){ (cd "$1" && find . -type f ! -name '*.pyc' -print0 | sort -z | xargs -0 shasum -a 256 | shasum -a 256); }

# labels <name> <expected labels, space-separated> <args..., the page last>: exit 0, exactly those
# entries in that order, and every printed line equal to the page's own line (label and source
# bracket kept).
labels(){ local name="$1" want="$2"; shift 2; local out rc got whole page="${*: -1}"
  out="$($PY "$COPY" "$@" 2>"$TMP/err")"; rc=$?
  got="$(printf '%s\n' "$out" | sed -n 's/^\([A-Z][0-9]*\)\. .*/\1/p' | tr '\n' ' ' | sed 's/ $//')"
  whole=yes
  while IFS= read -r line; do
    [ -z "$line" ] && continue
    grep -qxF -- "$line" "$page" || whole=no
  done <<< "$out"
  if [ "$rc" = 0 ] && [ "$got" = "$want" ] && [ "$whole" = yes ]; then ok "$name"
  else no "$name (exit $rc; got '$got', want '$want'; lines whole: $whole)"; sed 's/^/        /' "$TMP/err"; fi; }
# stops <name> <stderr pattern> <args...>: exit 2, not one byte on stdout, the fault named on stderr.
stops(){ local name="$1" pat="$2"; shift 2; local rc bytes
  $PY "$COPY" "$@" >"$TMP/out" 2>"$TMP/err"; rc=$?
  bytes="$(wc -c < "$TMP/out" | tr -d ' ')"
  if [ "$rc" = 2 ] && [ "$bytes" = 0 ] && grep -q -- "$pat" "$TMP/err"; then ok "$name"
  else no "$name (exit $rc, wanted 2; stdout $bytes bytes, wanted 0; stderr pattern: $pat)"; sed 's/^/        /' "$TMP/err"; fi; }
# swap <from page> <to page> <old line, whole> <new line>: one exact line replaced (asserted once);
# a new line of \n\n-joined text becomes several lines.
swap(){ python3 -B -c '
import sys
src, dst, old, new = sys.argv[1:5]
lines = open(src, encoding="utf-8").read().split("\n")
assert lines.count(old) == 1, "the line to replace stands %d times: %r" % (lines.count(old), old)
lines[lines.index(old)] = new
open(dst, "w", encoding="utf-8").write("\n".join(lines))
' "$1" "$2" "$3" "$4" || no "fixture: could not make $(basename "$2")"; }

F="$TMP/fixture"; mkdir -p "$F"
# The sound page. Its kind lines show the form's three cases: the line under `## Rules` stands
# directly under its heading and names two ids; the line under `### Step 3c` stands after a blank line.
cat > "$F/page.md" <<'FIXTURE_PAGE_END'
---
title: "Fixture"
type: synthesis
---

**Feature:** fixture · **Moment:** m · **Read by:** `x` (y) · **Multi-agent pattern:** one agent

## Rules
Kinds: rule; E8 procedure; E9 standing description
### Before anything: the order of work
E1. Do the first thing. (owner · 2026-01-01 · his words · [[a]])
E2. Do the second thing. (lesson · 2026-01-02 · taught · [[b]])

### Step 3: the plan
E3. Plan it. (lesson · 2026-01-03 · taught · [[c]])
### Step 3c: the look

Kinds: fact
E4. The look has four colours. (owner · 2026-01-04 provisional · his words · [[d]])
E8. Upload, then post the issue, then close it. (lesson · 2026-01-05 · taught · [[e]])
### Step 4: the build
E9. The builder is one seat. (lesson · 2026-01-06 · taught · [[f]])
E10. Build in order. (lesson · 2026-01-07 · taught · [[g]])
Not an entry: a plain line inside Rules.

## Measures
E99. Not an entry: it stands outside Rules. (lesson · 2026-01-08)

## Related
- [[a]]
FIXTURE_PAGE_END
grep -v '^Kinds:' "$F/page.md" > "$F/plain.md"
printf '## Notes\nE1. An entry under another heading. (lesson · 2026-01-01)\n' > "$F/norules.md"
# A page with no groups whose one kind line gives another kind than the first guess.
printf '## Rules\nKinds: procedure\nE1. Run step one. (lesson · 2026-01-01)\nE2. Run step two. (lesson · 2026-01-02)\n' > "$F/allprocedure.md"
# A page whose `## Rules` line gives a kind, with one entry under it and one under a group with no line.
printf '## Rules\nKinds: fact\nE1. A fact held by the page. (lesson · 2026-01-01)\n### A group with no line\nE2. A rule of that group. (lesson · 2026-01-02)\n' > "$F/nested.md"
# Two groups, the whole name of one opening the other's.
printf '## Rules\n### Checks\nE1. Check it. (lesson · 2026-01-01)\n### Checks before a build\nE2. Check the tools. (lesson · 2026-01-02)\n' > "$F/names.md"
before_fixture="$(manifest "$F")"; before_home="$(manifest "$HERE")"

printf '\n--- 1. no address: the awk it replaces, byte for byte ---\n'
$PY "$COPY" "$F/page.md" > "$TMP/new.out" 2>"$TMP/err"; rc=$?
old_awk "$F/page.md" > "$TMP/old.out"
if [ "$rc" = 0 ] && cmp -s "$TMP/new.out" "$TMP/old.out" && [ "$(wc -l < "$TMP/new.out" | tr -d ' ')" = 7 ]; then
  ok "the fixture: 7 entries, equal to the awk's output"
else no "the fixture differs from the awk's output (exit $rc)"; fi
PAGES_DIR="$HERE/../../../wiki/experience"
real=0
if [ -d "$PAGES_DIR" ]; then
  for page in "$PAGES_DIR"/*.md; do
    [ -f "$page" ] || continue
    old_awk "$page" > "$TMP/old.out"
    [ -s "$TMP/old.out" ] || continue
    real=$((real+1))
    $PY "$COPY" "$page" > "$TMP/new.out" 2>"$TMP/err"; rc=$?
    if [ "$rc" = 0 ] && cmp -s "$TMP/new.out" "$TMP/old.out"; then
      ok "$(basename "$page"): $(wc -l < "$TMP/new.out" | tr -d ' ') entries, $(wc -c < "$TMP/new.out" | tr -d ' ') bytes, equal to the awk's output"
    else no "$(basename "$page") differs from the awk's output (exit $rc)"; fi
  done
fi
printf '    note — lessons pages beside this copy compared: %d%s\n' "$real" "$([ "$real" = 0 ] && printf ' (none stands beside it: the fixture alone)')"

printf '\n--- 2. an id, a group, a kind ---\n'
labels "ids: the named entries, in the page's order" "E1 E8" --id E8,E1 "$F/page.md"
labels "ids: the flag given twice adds up" "E2 E10" --id E10 --id E2 "$F/page.md"
labels "a group by its opening words" "E4 E8" --group "Step 3c" "$F/page.md"
labels "opening words end at a word end: Step 3 is not Step 3c" "E3" --group "Step 3" "$F/page.md"
labels "two groups add up" "E1 E2 E9 E10" --group "Before anything" --group "Step 4" "$F/page.md"
labels "a group's whole name picks it, though it opens another group's name" "E1" --group "Checks" "$F/names.md"
labels "the longer group is still named by more of its words" "E2" --group "Checks before" "$F/names.md"
labels "the heading's kind, less the entries a line names" "E1 E2 E3 E10" --kind rule "$F/page.md"
labels "two kinds add up" "E1 E2 E3 E4 E10" --kind rule --kind fact "$F/page.md"
labels "a kind and a group narrow each other" "E10" --kind rule --group "Step 4" "$F/page.md"
labels "an id and a kind narrow each other" "E8" --kind procedure --id E1,E8 "$F/page.md"

printf '\n--- 3. a wrong address prints nothing and exits 2 ---\n'
stops "an id the page does not hold" 'not on this page: E77' --id E77 "$F/page.md"
stops "one good id beside one the page does not hold" 'not on this page: E77' --id E1,E77 "$F/page.md"
stops "a label that stands outside Rules is no entry" 'not on this page: E99' --id E99 "$F/page.md"
stops "a group the page does not hold" 'names no group' --group "Step 9" "$F/page.md"
stops "opening words that fit more than one group" 'names more than one group' --group "Step" "$F/page.md"
stops "a word that is no kind" 'is no kind' --kind rules "$F/page.md"
stops "a kind no entry has" 'no entry of kind procedure' --kind procedure "$F/plain.md"
stops "addresses that meet in no entry" 'meet in no entry' --id E1 --group "Step 4" "$F/page.md"
stops "a page with no entry inside Rules" 'holds no entry' "$F/norules.md"
stops "a page that is not there" 'cannot read' "$F/none.md"
stops "an unknown flag" 'usage:' --nonsense "$F/page.md"
stops "no page named" 'usage:' --id E1

printf '\n--- 4. the one kind-line form ---\n'
labels "a line directly under its heading is read, and the first of its two ids" "E8" --kind procedure "$F/page.md"
labels "the second id on that line, a kind of two words" "E9" --kind "standing description" "$F/page.md"
labels "a line after a blank line is read: the group's own kind" "E4" --kind fact "$F/page.md"
labels "no kind line at all: every entry is a rule, the first guess" "E1 E2 E3 E4 E8 E9 E10" --kind rule "$F/plain.md"
labels "a heading's line gives its kind in place of the first guess" "E1 E2" --kind procedure "$F/allprocedure.md"
stops "so no entry under that heading is still a rule" 'no entry of kind rule' --kind rule "$F/allprocedure.md"
labels "a group with no line takes the first guess, whatever the heading above it says" "E2" --kind rule "$F/nested.md"
labels "and the heading's own kind reaches the entry directly under it" "E1" --kind fact "$F/nested.md"
swap "$F/plain.md" "$F/groupline.md" '### Step 4: the build' '### Step 4: the build

Kinds: rule; E10 fact'
labels "a label named on its own group's line" "E10" --kind fact "$F/groupline.md"
printf '## Rules\nKinds: rule; E2 procedure\n### A group\nKinds: rule; E2 fact\nE2. Named on both lines. (lesson · 2026-01-02)\n' > "$F/twice.md"
labels "a label named on two lines takes the kind of the nearer heading" "E2" --kind fact "$F/twice.md"
swap "$F/page.md" "$F/elsewhere.md" 'Kinds: fact' 'Kinds: fact; E1 procedure'
stops "a label named under a heading that does not hold it" 'names E1, which is no entry under its heading' --kind rule "$F/elsewhere.md"
swap "$F/page.md" "$F/badlabel.md" 'Kinds: rule; E8 procedure; E9 standing description' 'Kinds: rule; E8 procedure; E77 standing description'
stops "a label that is no entry of the page" 'names E77, which is no entry under its heading' --kind rule "$F/badlabel.md"
# Near misses: each stands in the kind line's place under `### Step 3c`, is read as no kind, and
# stops a copy by kind. The first seven are the forms CLAUDE.md's kind-line grammar names.
n=0
while IFS= read -r miss; do
  [ -z "$miss" ] && continue
  n=$((n+1))
  swap "$F/page.md" "$F/miss$n.md" 'Kinds: fact' "$miss"
  stops "a near miss is read as no kind and stops a copy by kind: $miss" 'is a kind line no program reads: it is not in the form' --kind rule "$F/miss$n.md"
done <<'NEAR_MISSES_END'
kinds: fact
Kind: fact
**Kinds:** fact
- Kinds: fact
Kinds: Fact
Kinds: fact; 4 procedure
Kinds: fact; E8. procedure
Kinds:fact
Kinds: fact; rule
Kinds: fact;E8 procedure
Kinds: fact; E8 procedure;
Kinds: facts
Kinds:
NEAR_MISSES_END
[ "$n" = 13 ] && ok "thirteen near misses were tried" || no "the near-miss list ran $n times, not 13"
labels "a page with a near miss still copies by id: kind lines are read for a kind only" "E1" --id E1 "$F/miss1.md"
labels "and by group" "E4 E8" --group "Step 3c" "$F/miss5.md"
{ grep -v '^Kinds: fact$' "$F/page.md"; } | sed 's/^E3\. Plan it\.\(.*\)$/E3. Plan it.\1\
Kinds: fact/' > "$F/misplaced.md"
stops "a kind line below other text is read by no program" 'is a kind line no program reads: it does not stand directly under a heading' --kind rule "$F/misplaced.md"

printf '\n--- 5. the program writes nothing (must run last) ---\n'
rm -f "$F"/miss*.md "$F/groupline.md" "$F/elsewhere.md" "$F/badlabel.md" "$F/misplaced.md" "$F/twice.md"
[ "$before_fixture" = "$(manifest "$F")" ] && ok "the fixture pages are byte-identical after every run" || no "a run changed the fixture"
[ "$before_home" = "$(manifest "$HERE")" ] && ok "this folder is byte-identical after every run" || no "a run changed this folder"
printf 'x' >> "$F/plain.md"
[ "$before_fixture" != "$(manifest "$F")" ] && ok "control: one byte added to a fixture file changes the manifest" || no "control: the manifest missed a changed byte"
WRITES='open([^)]*["'"'"'][wax+]\|\.write_text\|\.write_bytes\|os\.remove\|os\.unlink\|os\.rename\|os\.replace\|shutil\.\|subprocess\|os\.system\|mkdir\|rmtree'
hits="$(grep -c -- "$WRITES" "$COPY")"
[ "$hits" = 0 ] && ok "the source holds no call that writes, moves, deletes or starts a program" || no "the source holds $hits such line(s)"
printf 'with open(p, "w") as fh:\n' > "$TMP/control.py"
[ "$(grep -c -- "$WRITES" "$TMP/control.py")" = 1 ] && ok "control: the same grep finds a planted write call" || no "control: the grep missed a planted write call"

N=$((PASS + FAIL))
printf '\n'
if [ "$FAIL" -eq 0 ]; then printf 'PASS %d/%d\n' "$PASS" "$N"; else printf 'FAIL %d/%d\n' "$FAIL" "$N"; fi
[ "$FAIL" -eq 0 ]
