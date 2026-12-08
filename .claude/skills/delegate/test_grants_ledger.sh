#!/bin/sh
# test_grants_ledger.sh — regression suite for grants-ledger.py (delegate skill, the grants ledger).
#
# Every fixture is a throwaway run store under one `mktemp -d` (records and kept brief copies laid out
# as lane.py lays them out), removed at exit; the script reads it through LLM_WIKI_STORE. The script is
# stdout only, so the last leg checks that the store, and the script's own folder, is byte-identical
# after all the runs, with a control that changes one byte of a brief copy under the same permissions.
#
# Controls: every leg that asserts a clean result sits beside a leg that plants the fault and proves
# the same probe fires. Expected rows and statuses are hand-derived from the fixtures below.
#
# One real record can be read too, read-only, where it is named: LEDGER_RUN=<run id> (the store is
# $LLM_WIKI_STORE, else ~/.llm-wiki); its rows are checked against the record's lane-open lines counted
# by a grep of their own.
#
# Run:  sh test_grants_ledger.sh      (last line: PASS n/n or FAIL k/n; exit 0 only when clean)
set -u

HERE=$(cd "$(dirname "$0")" && pwd)
S="$HERE/grants-ledger.py"
PY="${PYTHON:-python3}"
PASS=0
FAIL=0
ok() { PASS=$((PASS + 1)); echo "  ok   — $1"; }
no() { FAIL=$((FAIL + 1)); echo "FAIL   — $1"; }
eq() { if [ "$2" = "$3" ]; then ok "$1"; else no "$1 (got '$2', want '$3')"; fi; }

REAL_STORE=${LLM_WIKI_STORE:-}
# The script reads the store through realpath (as lane.py does), so the fixture paths are real paths
# too: on a system where the temporary folder sits behind a link, the printed paths still match.
W=$(cd "$(mktemp -d "${TMPDIR:-/tmp}/suite.XXXXXX")" && pwd -P)
[ -n "$W" ] && [ -d "$W" ] || { echo "PROBE FAILED: no temporary folder"; echo "FAIL 1/1"; exit 2; }
OUT="$W/out.txt"
cleanup() { chmod -R u+rw "$W" >/dev/null 2>&1; rm -rf "$W"; }
trap cleanup EXIT
[ -f "$S" ] || { echo "PROBE FAILED: no grants-ledger.py at $S"; echo "FAIL 1/1"; exit 2; }

run() { "$@" >"$OUT" 2>&1; RC=$?; }
has() { if grep -qF -- "$2" "$OUT"; then ok "$1"; else no "$1 (stdout lacks '$2')"; fi; }
hasnot() { if grep -qF -- "$2" "$OUT"; then no "$1 (stdout still holds '$2')"; else ok "$1"; fi; }
summary() { grep '^LEDGER SUMMARY' "$OUT" | sed 's/^LEDGER SUMMARY //'; }
field() { summary | tr ' ' '\n' | grep "^$1=" | cut -d= -f2; }
row() { grep -F "| $1 |" "$OUT" | head -1; }

manifest() {
  "$PY" -I -B -c '
import hashlib, os, sys
root = sys.argv[1]
for d, dirs, files in sorted(os.walk(root)):
    dirs.sort()
    for f in sorted(files):
        p = os.path.join(d, f)
        st = os.lstat(p)
        try:
            with open(p, "rb") as fh:
                h = hashlib.sha256(fh.read()).hexdigest()
        except OSError:
            h = "unreadable"
        print(os.path.relpath(p, root), oct(st.st_mode), st.st_size, h)
' "$1"
}

ST="$W/store/spawn-records"
for l in A B C D E F I K L N P Q R T U V W; do mkdir -p "$ST/fx-run-in-$l"; done
copy() { printf '%s' "$ST/fx-run-in-$1/fx-run-brief-$1.md"; }

cat >"$(copy A)" <<'FXEND'
You are a builder.

TASK
Build the thing.

GRANTS (the run's record of what this lane was given)
DECISIONS: none bear on this task.
- Bounds: the plan's row; the hard limits of the run.
- Pushed: lesson L3, because the seat cannot read the lessons page.
- Held by the reviewer: lesson L7.
- Left out on purpose: the drafts, so the work stays independent.
- Second seat: none.
- Read: the vault. Write: the package folder.

REPORT: short.
FXEND

cat >"$(copy B)" <<'FXEND'
TASK
Build the thing. Bounds are named in prose only.

REPORT: short.
FXEND

cat >"$(copy C)" <<'FXEND'
TASK
Build the thing.

GRANTS
Read: the vault and the stage folder. Write: the stage folder only.

VERIFICATION
- the tests pass.
FXEND

cp "$(copy A)" "$(copy D)"

cat >"$(copy E)" <<'FXEND'
TASK
Quote the template:
```
GRANTS
- Bounds: b
- Pushed: p
- Held by the reviewer: h
- Left out on purpose: l
- Second seat: s
```
REPORT: short.
FXEND

cat >"$(copy F)" <<'FXEND'
GRANTS
- Bounds: the plan's row.
- Pushed: none.
- Second seat:

REPORT: short.
FXEND

cat >"$(copy I)" <<'FXEND'
GRANTS
Read: the vault.

Later the full block:

GRANTS
- **Bounds:** the plan's row.
- **Pushed:** none.
- **Held by the reviewer:** none.
- **Left out on purpose:** the drafts,
  so the work stays independent.
- **Second seat:** one critic, by the contract ground.
FXEND
cp "$(copy A)" "$ST/fx-run-in-A/fx-run-brief-A-pass1.md"

# L16: a template's GRANTS block sent with three slots unfilled, in the two slot shapes the brief
# templates use; and a filled block whose text holds single braces and a heredoc marker, no slot.
cat >"$(copy K)" <<'FXEND'
TASK
Build the thing.

GRANTS
- Given: {{what this helper can use, each with what it is for}}
- Pushed: none.
- Held by the reviewer: none.
- Left out on purpose: {{what is not given, and why | none}}
- Second seat: <<GRANTS_SECOND_SEAT>>

DECISIONS
none.
Bounds: {{the job page's Bounds (path) and the hard limits that apply to this task}}

REPORT: short.
FXEND

cat >"$(copy L)" <<'FXEND'
TASK
Build the thing.

GRANTS
- Given: the stage folder, to read and write; paths written as {run}/pkg, never as a slot.
- Pushed: none.
- Held by the reviewer: none.
- Left out on purpose: the heredoc form cat <<'FX', which the fence refuses.
- Second seat: none.

DECISIONS
none.
Bounds: the plan's row {x}; no network from the shell (the lead's own choice: a script's fetch goes unseen).

REPORT: short.
FXEND

# G-D2, the given shape (option (a) of D3): N complete; P lacking Given; Q lacking its Bounds line; R with
# its Bounds line outside DECISIONS; T with `- Bounds:` left inside GRANTS and none under DECISIONS; U with
# the Bounds line only inside a fence; V complete in the two DECISIONS forms a template carries (inline,
# a `RUBRIC:` line before the Bounds line, and no blank line between GRANTS and DECISIONS).
cat >"$(copy N)" <<'FXEND'
TASK
Build the thing.

GRANTS
- Given: the stage folder, to read and write, and the suite, to run.
- Pushed: lesson L3, because the seat cannot read the lessons page.
- Held by the reviewer: lesson L7.
- Left out on purpose: the drafts, so the work stays independent.
- Second seat: none.
Beyond your class's own tools, what you are given is named here and in SCOPE.

DECISIONS
The run's decisions: none bear on this task.
Bounds: the plan's row; no network from the shell (the delegate skill's class N).
Owner's comments: none.

REPORT: short.
FXEND
"$PY" -I -B -c '
import sys
n = open(sys.argv[1], encoding="utf-8").read()
def put(path, text):
    open(path, "w", encoding="utf-8").write(text)
def cut(old, new=""):
    assert n.count(old) == 1, old
    return n.replace(old, new)
bounds = "Bounds: the plan\x27s row; no network from the shell (the delegate skill\x27s class N).\n"
put(sys.argv[2], cut("- Given: the stage folder, to read and write, and the suite, to run.\n"))
put(sys.argv[3], cut(bounds))
put(sys.argv[4], cut(bounds).replace("REPORT: short.\n", "VERIFICATION\n" + bounds + "\nREPORT: short.\n"))
put(sys.argv[5], cut(bounds).replace("- Second seat: none.\n", "- Second seat: none.\n- Bounds: the plan\x27s row.\n"))
put(sys.argv[6], cut(bounds, "```\n" + bounds + "```\n"))
put(sys.argv[7], cut("Beyond your class\x27s own tools, what you are given is named here and in SCOPE.\n\nDECISIONS\nThe run\x27s decisions: none bear on this task.\n",
                     "DECISIONS: none bear on this task.\nRUBRIC: lint\n"))
put(sys.argv[8], n.replace("- Second seat: none.\n", "- Second seat: none.\n- Bounds: hard limits.\n"))
' "$(copy N)" "$(copy P)" "$(copy Q)" "$(copy R)" "$(copy T)" "$(copy U)" "$(copy V)" "$(copy W)" || { echo "PROBE FAILED: the given-shape fixtures could not be cut"; echo "FAIL 1/1"; exit 2; }

{
  printf '{"event": "run-open", "run": "fx-run"}\n'
  for l in A B C D E F; do
    printf '{"event": "lane-open", "run": "fx-run", "lane": "%s", "brief": "/elsewhere/%s.md", "brief_copy": "%s"}\n' "$l" "$l" "$(copy $l)"
  done
  printf '{"event": "lane-open", "run": "fx-run", "lane": "G", "brief": "/elsewhere/G.md"}\n'
  printf '{"event": "lane-open", "run": "fx-run", "lane": "H", "brief_copy": "%s"}\n' "$ST/fx-run-in-H/fx-run-brief-H.md"
  printf '{"event": "lane-resumed", "run": "fx-run", "lane": "A", "brief_copy": "%s"}\n' "$ST/fx-run-in-A/fx-run-brief-A-pass1.md"
  printf '{"event": "lane-open", "run": "fx-run", "lane": "I", "brief_copy": "%s"}\n' "$(copy I)"
  printf '%s\n' '{"event": "lane-open", "lane": "J", "brief_copy": '
} >"$ST/fx-run.jsonl"

{
  printf '{"event": "run-open", "run": "fx-clean"}\n'
  printf '{"event": "lane-open", "run": "fx-clean", "lane": "A", "brief_copy": "%s"}\n' "$(copy A)"
  printf '{"event": "lane-open", "run": "fx-clean", "lane": "I", "brief_copy": "%s"}\n' "$(copy I)"
  printf '{"event": "lane-open", "run": "fx-clean", "lane": "N", "brief_copy": "%s"}\n' "$(copy N)"
} >"$ST/fx-clean.jsonl"

{
  printf '{"event": "run-open", "run": "fx-given"}\n'
  for l in A N P Q R T U V; do
    printf '{"event": "lane-open", "run": "fx-given", "lane": "%s", "brief_copy": "%s"}\n' "$l" "$(copy $l)"
  done
} >"$ST/fx-given.jsonl"

printf '{"event": "run-open", "run": "fx-none"}\n{"event": "run-close", "run": "fx-none"}\n' >"$ST/fx-none.jsonl"

chmod 000 "$(copy D)"
LOCKED_UNREADABLE=yes
if [ -r "$(copy D)" ]; then LOCKED_UNREADABLE=no; fi

manifest "$W/store" >"$W/before.txt"
ls -a "$HERE" >"$W/here-before.txt"

echo "grants-ledger.py suite"

# ---- L1-L9: the planted record, one lane per case ----
run env LLM_WIKI_STORE="$W/store" "$PY" -B "$S" --run fx-run
eq "L1 a record with warnings exits 1" "$RC" "1"
has "L1 the built-in control is printed and passes" "control: the planted briefs read complete, lacks the Bounds line, lacks Given, the 13 November shape (kept)"
hasnot "L1 no traceback" "Traceback"
SAVED="$W/l1.txt"
cp "$OUT" "$SAVED"
run "$PY" -B -c 'raise ValueError("planted")'
has "L1 control: the traceback probe fires on a planted traceback" "Traceback"
cp "$SAVED" "$OUT"
eq "L1 one row per lane-open; the resumed pass adds none (A B C D E F G H I)" "$(field rows)" "9"
case "$(row A)" in
  *"| 13 November shape |  | the plan's row; the hard limits of the run. | lesson L3, because the seat cannot read the lessons page. | lesson L7. | the drafts, so the work stays independent. | none. |"*)
    ok "L1 lane A, a kept copy of 13 November: read as that shape, its five fields each whole, in order" ;;
  *) no "L1 lane A's row: $(row A)" ;;
esac
case "$(row A)" in
  *"DECISIONS: none bear on this task. / - Read: the vault. Write: the package folder."*) ok "L1 lane A: the block's other lines kept" ;;
  *) no "L1 lane A's other lines: $(row A)" ;;
esac
hasnot "L1 lane A carries no warning" "lane A,"
has "L2 a brief with no GRANTS line is warned, by name" "WARNING: no GRANTS line: lane B, $(copy B)"
has "L3 the old free form is listed as old form" "WARNING: old form, none of the five fields: lane C, $(copy C)"
case "$(row C)" in
  *"| old form |"*"Read: the vault and the stage folder. Write: the stage folder only."*) ok "L3 the old form's free text is kept in its row" ;;
  *) no "L3 lane C's row: $(row C)" ;;
esac
if [ "$LOCKED_UNREADABLE" = yes ]; then
  has "L4 an unreadable copy prints cannot read, never silence" "WARNING: cannot read the brief copy of lane D: $(copy D)"
  case "$(row D)" in *"| cannot read |"*) ok "L4 its row says cannot read" ;; *) no "L4 lane D's row: $(row D)" ;; esac
else
  echo "  skip — L4: chmod 000 leaves the copy readable here (running as root), so the leg proves nothing"
fi
has "L5 a GRANTS only inside a code fence counts as absent" "WARNING: no GRANTS line: lane E, $(copy E) (a GRANTS inside a code fence, line 4, counts as absent)"
has "L6 a block short of fields names them (an empty field counts as missing)" "WARNING: GRANTS lacks Held by the reviewer, Left out on purpose, Second seat (block at line 1; the shape of 13 November 2026, \`- Bounds:\` inside GRANTS): lane F"
has "L7 a lane-open with no brief copy is warned" "WARNING: no brief copy recorded: lane G"
has "L7 a brief copy that is gone prints cannot read" "WARNING: cannot read the brief copy of lane H"
has "L8 a record line that cannot be read is warned, by number" "WARNING: cannot read record line 12 of $ST/fx-run.jsonl"
case "$(row I)" in
  *"| 13 November shape |  | the plan's row. | none. | none. | the drafts, so the work stays independent. | one critic, by the contract ground. |"*)
    ok "L9 of two blocks the full one is read; bold names and a continuation line parse" ;;
  *) no "L9 lane I's row: $(row I)" ;;
esac
eq "L9 the summary" "$(summary)" "records=1 record_lines=12 rows=9 complete=0 nov13_shape=2 lacks=1 bounds_in_grants=0 old_form=1 no_grants=2 cannot_read=2 no_copy=1 warnings=8"

# ---- L10: the must-not-fire record: kept copies complete in either shape, no warning ----
run env LLM_WIKI_STORE="$W/store" "$PY" -B "$S" --run fx-clean
eq "L10 a clean record exits 0" "$RC" "0"
eq "L10 three rows, two kept copies of 13 November and one in the given shape, no warning (control: L2's same probe fired)" "$(field rows)/$(field nov13_shape)/$(field complete)/$(field warnings)" "3/2/1/0"
hasnot "L10 no WARNING line" "WARNING"

# ---- L11: --brief, for a brief about to be sent ----
run "$PY" -B "$S" --brief "$(copy N)"
eq "L11 a brief in the given shape, complete: exit 0, no warning" "$RC/$(field complete)/$(field warnings)" "0/1/0"
run "$PY" -B "$S" --brief "$(copy A)"
eq "L11 a brief in the shape of 13 November, about to be sent: exit 1, one warning" "$RC/$(field lacks)/$(field warnings)" "1/1/1"
has "L11 and the warning names Given and the Bounds line, and the shape" "WARNING: GRANTS lacks Given, Bounds line (block at line 6; the shape of 13 November 2026, \`- Bounds:\` inside GRANTS): lane (brief), $(copy A)"
run "$PY" -B "$S" --brief "$(copy B)"
eq "L11 a brief without the block: exit 1" "$RC" "1"
has "L11 and the warning names it" "WARNING: no GRANTS line: lane (brief), $(copy B)"

# ---- L12: broken premises print PROBE FAILED and exit 2 ----
run env LLM_WIKI_STORE="$W/store" "$PY" -B "$S" --run fx-absent
eq "L12 a missing record exits 2" "$RC" "2"
has "L12 it prints PROBE FAILED, cannot read the record" "PROBE FAILED: cannot read the record $ST/fx-absent.jsonl"
run env LLM_WIKI_STORE="$W/store" "$PY" -B "$S" --run fx-none
eq "L12 a record with no lane-open exits 2" "$RC" "2"
has "L12 it says so" "holds no lane-open line (2 lines read)"
run env LLM_WIKI_STORE="$W/store" "$PY" -B "$S" --run ../fx-run
eq "L12 a run id with a path in it exits 2" "$RC" "2"
run "$PY" -B "$S"
eq "L12 no argument exits 2" "$RC" "2"
run "$PY" -B "$S" --run
eq "L12 --run with no value exits 2" "$RC" "2"

# ---- L13: the built-in control guards: a copy whose planted brief is altered refuses ----
mkdir "$W/broken"
"$PY" -I -B -c '
import sys
src = open(sys.argv[1], encoding="utf-8").read()
old = "\"TASK\", \"```\", \"GRANTS\""
if src.count(old) != 1:
    sys.exit("anchor count %d" % src.count(old))
open(sys.argv[2], "w", encoding="utf-8").write(src.replace(old, "\"TASK\", \"\", \"GRANTS\""))
' "$S" "$W/broken/grants-ledger.py"
eq "L13 the control's anchor occurs once in the script" "$?" "0"
run "$PY" -B "$W/broken/grants-ledger.py" --brief "$(copy A)"
eq "L13 a broken control exits 2" "$RC" "2"
has "L13 it prints PROBE FAILED" "PROBE FAILED: the built-in planted briefs read"

# ---- L14: one real record, read-only, where it is named ----
if [ -n "${LEDGER_RUN:-}" ]; then
  if [ -n "$REAL_STORE" ]; then RS="$REAL_STORE"; else RS="$HOME/.llm-wiki"; fi
  REC="$RS/spawn-records/$LEDGER_RUN.jsonl"
  OPENS=$(grep -c '"event": *"lane-open"' "$REC")
  if [ "${OPENS:-0}" -gt 0 ]; then ok "L14 control: the record's own grep counts $OPENS lane-open lines"; else no "L14 control: no lane-open line found by grep in $REC"; fi
  run env LLM_WIKI_STORE="$RS" "$PY" -B "$S" --run "$LEDGER_RUN"
  if [ "$RC" = 0 ] || [ "$RC" = 1 ]; then ok "L14 the real record reads (exit $RC)"; else no "L14 the real record reads (exit $RC)"; fi
  eq "L14 one row per lane-open line" "$(field rows)" "$OPENS"
  echo "       $(summary)"
else
  echo "  skip — L14: LEDGER_RUN not set (no real record named)"
fi

# ---- L16: a field still holding a template slot counts as missing ----
run "$PY" -B "$S" --brief "$(copy K)"
eq "L16 a block with unfilled slots exits 1, one warning" "$RC/$(field lacks)/$(field warnings)" "1/1/1"
has "L16 the warning names the three slotted fields and the slotted Bounds line" "WARNING: GRANTS lacks Given, Left out on purpose, Second seat, Bounds line (block at line 4): lane (brief), $(copy K)"
run "$PY" -B "$S" --brief "$(copy L)"
eq "L16 must not fire: a filled block and Bounds line with braces and a heredoc marker in their text" "$RC/$(field complete)/$(field warnings)" "0/1/0"

# ---- G1-G9: the given shape (option (a) of D3), each fault planted alone beside its complete twin ----
run env LLM_WIKI_STORE="$W/store" "$PY" -B "$S" --run fx-given
eq "G1 a record of given-shape briefs with faults exits 1" "$RC" "1"
case "$(row N)" in
  *"| complete | the stage folder, to read and write, and the suite, to run. | the plan's row; no network from the shell (the delegate skill's class N). | lesson L3, because the seat cannot read the lessons page. | lesson L7. | the drafts, so the work stays independent. | none. | Beyond your class's own tools, what you are given is named here and in SCOPE. |"*)
    ok "G1 lane N: complete, Given from GRANTS and Bounds from DECISIONS, each whole, the sentence kept as an other line" ;;
  *) no "G1 lane N's row: $(row N)" ;;
esac
hasnot "G1 must not fire: the complete brief carries no warning" "lane N,"
has "G2 a given-shape block without its Given line is warned, by name" "WARNING: GRANTS lacks Given (block at line 4): lane P, $(copy P)"
has "G3 a given-shape brief without a Bounds line is warned" "WARNING: GRANTS lacks Bounds line (block at line 4): lane Q, $(copy Q)"
has "G4 a Bounds line outside DECISIONS (under VERIFICATION) is not read as one" "WARNING: GRANTS lacks Bounds line (block at line 4): lane R, $(copy R)"
has "G5 a \`- Bounds:\` left inside a given-shape GRANTS is not taken for the Bounds line" "WARNING: GRANTS lacks Bounds line (block at line 4; a \`- Bounds:\` line stands inside GRANTS, where the given shape keeps no limits): lane T, $(copy T)"
case "$(row T)" in *" / - Bounds: the plan's row. |"*) ok "G5 and the stray line is shown among the block's other lines" ;; *) no "G5 lane T's row: $(row T)" ;; esac
has "G6 a Bounds line inside a fence under DECISIONS counts as absent" "WARNING: GRANTS lacks Bounds line (block at line 4): lane U, $(copy U)"
case "$(row V)" in
  *"| complete |"*"| the plan's row; no network from the shell (the delegate skill's class N). |"*) ok "G7 must not fire: an inline DECISIONS: line straight after GRANTS, a RUBRIC: line, then the Bounds line" ;;
  *) no "G7 lane V's row: $(row V)" ;;
esac
eq "G8 the summary: N and V complete, A kept in its own shape, five lacking" "$(summary)" "records=1 record_lines=9 rows=8 complete=2 nov13_shape=1 lacks=5 bounds_in_grants=0 old_form=0 no_grants=0 cannot_read=0 no_copy=0 warnings=5"

# H1 (R-GIVEN look 1): a half-converted brief, its Given line and Bounds line in place but a `- Bounds:`
# line still inside GRANTS, is warned; control: the same brief without that line reads complete (G1, L11).
run "$PY" -B "$S" --brief "$(copy W)"
eq "H1 a half-converted brief exits 1, one warning, no complete" "$RC/$(field bounds_in_grants)/$(field complete)/$(field warnings)" "1/1/0/1"
has "H1 the warning names the stray line" "WARNING: GRANTS holds a \`- Bounds:\` line (block at line 4; a \`- Bounds:\` line stands inside GRANTS, where the given shape keeps no limits): lane (brief), $(copy W)"
case "$(row "(brief)")" in *" / - Bounds: hard limits. |"*) ok "H1 the stray line stays shown among the block's other lines" ;; *) no "H1 row: $(row "(brief)")" ;; esac

# G9: every shipped brief template in this skill, its fenced body filled with placeholder-free text, reads
# complete; the same fill with the template's GRANTS put back in the shape of 13 November reads lacking.
"$PY" -I -B -c '
import os, re, sys
here, out = sys.argv[1], sys.argv[2]
n = 0
for name in sorted(os.listdir(os.path.join(here, "templates"))):
    if not (name.startswith("brief-") and name.endswith(".md")):
        continue
    text = open(os.path.join(here, "templates", name), encoding="utf-8").read()
    lines = text.split("\n")
    fences = [i for i, line in enumerate(lines) if line == "\x60\x60\x60"]
    if len(fences) < 2:
        continue
    body = "\n".join(lines[fences[0] + 1:fences[1]]) + "\n"
    if not re.search(r"^GRANTS$", body, re.M):
        continue
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    body = re.sub(r"\{\{.*?\}\}", "filled", body, flags=re.S)
    body = re.sub(r"<<[A-Z_]+>>", "filled", body)
    open(os.path.join(out, "filled-" + name), "w", encoding="utf-8").write(body)
    old = body.replace("\n- Given: ", "\n- Bounds: ", 1)
    old = re.sub(r"^Bounds: .*\n", "", old, count=1, flags=re.M)
    open(os.path.join(out, "nov13-" + name), "w", encoding="utf-8").write(old)
    n += 1
print(n)
' "$HERE" "$W" >"$W/g9.txt"
G9N=$(cat "$W/g9.txt")
if [ "${G9N:-0}" -ge 10 ]; then ok "G9 control: $G9N delegate templates hold a fenced GRANTS block to fill (10 expected)"; else no "G9 control: only '${G9N:-0}' templates filled"; fi
G9OK=0; G9BAD=""
for f in "$W"/filled-brief-*.md; do
  run "$PY" -B "$S" --brief "$f"
  if [ "$RC/$(field complete)/$(field warnings)" = "0/1/0" ]; then G9OK=$((G9OK + 1)); else G9BAD="$G9BAD $(basename "$f")"; fi
done
eq "G9 every filled template reads complete in the given shape" "$G9OK${G9BAD:+ (not:$G9BAD)}" "$G9N"
G9OLD=0
for f in "$W"/nov13-brief-*.md; do
  run "$PY" -B "$S" --brief "$f"
  if [ "$RC/$(field lacks)" = "1/1" ] && grep -qF "lacks Given, Bounds line" "$OUT"; then G9OLD=$((G9OLD + 1)); fi
done
eq "G9 control: each, put back in the shape of 13 November, lacks Given and the Bounds line" "$G9OLD" "$G9N"

# ---- L17: the ledger says which helpers it cannot see ----
run env LLM_WIKI_STORE="$W/store" "$PY" -B "$S" --run fx-clean
has "L17 a record's ledger says in-session helpers are not listed" "Helpers spawned in-session keep no brief copy and are not listed: this ledger covers the record's lanes only."
eq "L17 the line is no warning: the clean record still exits 0 (L10)" "$RC/$(field warnings)" "0/0"
run "$PY" -B "$S" --brief "$(copy A)"
hasnot "L17 must not fire: --brief alone reads no record, so the line is not printed" "Helpers spawned in-session"

# ---- L15: the script wrote nothing: the store and its own folder byte-identical ----
manifest "$W/store" >"$W/after.txt"
ls -a "$HERE" >"$W/here-after.txt"
if cmp -s "$W/before.txt" "$W/after.txt"; then ok "L15 every record and brief copy byte-identical after all runs ($(wc -l <"$W/before.txt" | tr -d ' ') files, sha256 and mode)"; else no "L15 the store changed: $(diff "$W/before.txt" "$W/after.txt" | head -3)"; fi
if cmp -s "$W/here-before.txt" "$W/here-after.txt"; then ok "L15 no file appeared beside the script"; else no "L15 the script's folder changed: $(diff "$W/here-before.txt" "$W/here-after.txt" | head -3)"; fi
"$PY" -I -B -c '
import sys
p = sys.argv[1]
b = bytearray(open(p, "rb").read())
b[2] = ord("X") if b[2] != ord("X") else ord("Y")
open(p, "r+b").write(bytes(b))
' "$(copy A)"
manifest "$W/store" >"$W/control.txt"
if cmp -s "$W/before.txt" "$W/control.txt"; then no "L15 control: a one-byte change under the same permissions went unseen"; else ok "L15 control: a one-byte change to a brief copy under the same permissions is caught"; fi

TOTAL=$((PASS + FAIL))
echo
if [ "$FAIL" -eq 0 ]; then echo "PASS $PASS/$TOTAL"; exit 0; fi
echo "FAIL $FAIL/$TOTAL"
exit 1
