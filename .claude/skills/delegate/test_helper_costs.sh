#!/bin/sh
# test_helper_costs.sh — the suite for helper-costs.py (delegate skill): fixture records only.
#
# Planted cases the reader must catch (a torn line, a line that parses to a list, a helper with no
# cost, a session whose total falls, a close past a malformed line, a close before the window, a
# side file and a file last written before the window), a clean set that must report zero with the
# planted set as its control, the broken premises that must print PROBE FAILED and exit 2, and a
# last leg proving the program leaves its input byte-identical, with its own control.
#
# Run: sh test_helper_costs.sh              (last line PASS n/n or FAIL k/n)
#      HELPER_COSTS=/path/to/copy sh test_helper_costs.sh   to test another copy (a mutant, say)
# Fixtures live under one mktemp -d (in $AIMYTH_TEST_ROOT where set) that the suite removes.
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
PROG="${HELPER_COSTS:-$HERE/helper-costs.py}"
PY="${PYTHON:-python3}"
export PYTHONDONTWRITEBYTECODE=1
F=$(mktemp -d "${AIMYTH_TEST_ROOT:-${TMPDIR:-/tmp}}/helper-costs-test.XXXXXX") || exit 2
trap 'rm -rf "$F"' EXIT INT TERM
PASS=0; FAIL=0
ok(){ PASS=$((PASS+1)); echo "  ok   — $1"; }
no(){ FAIL=$((FAIL+1)); echo "FAIL   — $1"; }
has(){ if grep -q -F -x -- "$3" "$2"; then ok "$1"; else no "$1  [no line: $3]"; fi; }
eq(){ if [ "$2" = "$3" ]; then ok "$1"; else no "$1  [want $3, got $2]"; fi; }

[ -f "$PROG" ] || { echo "PROBE FAILED: no program at $PROG"; echo "FAIL 1/1"; exit 1; }

R="$F/records"; mkdir "$R"
# The planted record: every line one JSON object as lane.py writes it, bar lines 15 and 20.
cat >"$R/run-20261125-fx.jsonl" <<'REC_A_END'
{"event": "run-open", "run": "run-20261125-fx", "ts": "2026-11-25T09:59:00+0000"}
{"event": "lane-open", "lane": "P1", "pass_id": "p1a", "session_id": "s-p1", "class": "builder", "model": "opus", "effort": "xhigh", "work_kind": "open", "ts": "2026-11-25T10:00:00+0000"}
{"event": "lane-open", "lane": "Q", "pass_id": "q1", "session_id": "s-q", "class": "verifier", "model": "opus", "effort": "high", "work_kind": "checkable", "ts": "2026-11-25T10:00:00+0000"}
{"event": "lane-closed", "lane": "P1", "pass_id": "p1a", "session_id": "s-p1", "class": "builder", "total_cost_usd": 10.0, "exit_class": "completed", "ts": "2026-11-25T10:30:00+0000"}
{"event": "lane-closed", "lane": "Q", "pass_id": "q1", "session_id": "s-q", "class": "verifier", "total_cost_usd": null, "exit_class": "killed", "ts": "2026-11-25T10:05:00+0000"}
{"event": "lane-resumed", "lane": "P1", "pass_id": "p1b", "session_id": "s-p1", "class": "builder", "effort": "max", "ts": "2026-11-25T10:40:00+0000"}
{"event": "lane-closed", "lane": "P1", "pass_id": "p1b", "session_id": "s-p1", "class": "builder", "total_cost_usd": 16.0, "exit_class": "completed", "ts": "2026-11-25T11:00:00+0000"}
{"event": "lane-open", "lane": "R", "pass_id": "r1", "session_id": "s-r", "class": "verifier", "model": "opus", "effort": "high", "work_kind": "checkable", "ts": "2026-11-25T11:00:00+0000"}
{"event": "lane-closed", "lane": "R", "pass_id": "r1", "session_id": "s-r", "class": "verifier", "total_cost_usd": 4.0, "exit_class": "completed", "ts": "2026-11-25T11:10:00+0000"}
{"event": "lane-open", "lane": "S", "pass_id": "s1", "session_id": "s-s", "class": "critic", "model": "opus", "effort": "xhigh", "work_kind": "open", "ts": "2026-11-25T11:00:00+0000"}
{"event": "lane-closed", "lane": "S", "pass_id": "s1", "session_id": "s-s", "class": "critic", "total_cost_usd": 5.0, "exit_class": "completed", "ts": "2026-11-25T11:05:00+0000"}
{"event": "lane-resumed", "lane": "S", "pass_id": "s2", "session_id": "s-s", "class": "critic", "ts": "2026-11-25T11:06:00+0000"}
{"event": "lane-closed", "lane": "S", "pass_id": "s2", "session_id": "s-s", "class": "critic", "total_cost_usd": 3.0, "exit_class": "completed", "ts": "2026-11-25T11:10:00+0000"}
{"event": "lane-open", "lane": "T", "pass_id": "t1", "session_id": "s-t", "class": "verifier", "model": "opus", "effort": "high", "work_kind": "checkable", "ts": "2026-11-25T12:00:00+0000"}
{"event": "lane-closed", "lane": "T", "pass_id": "t0", "total_cost_us
{"event": "lane-closed", "lane": "T", "pass_id": "t1", "session_id": "s-t", "class": "verifier", "total_cost_usd": 2.5, "exit_class": "completed", "ts": "2026-11-25T12:20:00+0000"}
{"event": "lane-open", "lane": "U", "pass_id": "u1", "session_id": "s-u", "class": "verifier", "model": "opus", "effort": "high", "work_kind": "checkable", "ts": "2026-11-20T10:00:00+0000"}
{"event": "lane-closed", "lane": "U", "pass_id": "u1", "session_id": "s-u", "class": "verifier", "total_cost_usd": 9.0, "exit_class": "completed", "ts": "2026-11-20T10:10:00+0000"}
{"event": "lane-open", "lane": "V", "pass_id": "v1", "session_id": "s-v", "class": "verifier", "model": "opus", "effort": "high", "work_kind": "checkable", "ts": "2026-11-25T13:00:00+0000"}
[1, 2]
REC_A_END
cat >"$R/run-20261126-fx.jsonl" <<'REC_B_END'
{"event": "lane-open", "lane": "W", "pass_id": "w1", "session_id": "s-w", "class": "verifier", "model": "opus", "effort": "high", "work_kind": "checkable", "ts": "2026-11-26T09:00:00+0000"}
{"event": "lane-closed", "lane": "W", "pass_id": "w1", "session_id": "s-w", "class": "verifier", "total_cost_usd": 2.0, "exit_class": "completed", "ts": "2026-11-26T09:06:00+0000"}
REC_B_END
# A side file matching run-*.jsonl: never read (its $100 would show in every total).
cat >"$R/run-20261126-fx-unplaced-reads.jsonl" <<'REC_SIDE_END'
{"event": "lane-closed", "lane": "W", "pass_id": "w9", "session_id": "s-w9", "total_cost_usd": 100.0, "ts": "2026-11-26T10:00:00+0000"}
REC_SIDE_END
# A file last written before the window: skipped unless --all-files (its $50 then counts).
cat >"$R/run-20261101-old.jsonl" <<'REC_OLD_END'
{"event": "lane-open", "lane": "Z", "pass_id": "z1", "session_id": "s-z", "class": "verifier", "model": "opus", "effort": "high", "work_kind": "checkable", "ts": "2026-11-25T08:00:00+0000"}
{"event": "lane-closed", "lane": "Z", "pass_id": "z1", "session_id": "s-z", "class": "verifier", "total_cost_usd": 50.0, "exit_class": "completed", "ts": "2026-11-25T08:10:00+0000"}
REC_OLD_END
touch -t 202611010000 "$R/run-20261101-old.jsonl"
# A file of another name: read only when a --glob names it.
cp "$R/run-20261126-fx.jsonl" "$R/s-abc-fx.jsonl"

echo "helper-costs.py: planted records"
# The protection manifest is taken before any run of the program.
"$PY" -c 'import hashlib, os, sys
r = sys.argv[1]
for n in sorted(os.listdir(r)):
    p = os.path.join(r, n); s = os.stat(p)
    print(hashlib.sha256(open(p, "rb").read()).hexdigest(), oct(s.st_mode), int(s.st_mtime), n)' "$R" >"$F/before.txt"

"$PY" "$PROG" --since 2026-11-24 --records "$R" >"$F/out.txt" 2>"$F/err.txt"
eq "HC01 planted records: exit 0" "$?" "0"
eq "HC02 nothing on stderr" "$(wc -c <"$F/err.txt" | tr -d ' ')" "0"
has "HC03 the verifier kind: R's \$4 and W's \$2 across two runs, median 3, minutes 10 and 6" "$F/out.txt" \
  "| verifier · opus · high · checkable | 2 | 2 | 3.00 [2.00–4.00] | 8 [6–10] | 6.00 |"
has "HC04 P1's first pass: its whole session total, \$10 over 30 min" "$F/out.txt" \
  "| builder · opus · xhigh · open | 1 | 1 | 10.00 [10.00–10.00] | 30 [30–30] | 10.00 |"
has "HC05 P1's resumed pass: the rise 16 − 10 = \$6 over 20 min, under the resume's own effort" "$F/out.txt" \
  "| builder · opus · max · open | 1 | 1 | 6.00 [6.00–6.00] | 20 [20–20] | 6.00 |"
has "HC06 the helper table: P1's two passes, \$16, 60 min from first open to last close" "$F/out.txt" \
  "| builder · opus · xhigh · open | 1 | 2 [2–2] | 16.00 [16.00–16.00] | 60 [60–60] | 16.00 |"
has "HC07 the helper with no cost is skipped and says why" "$F/out.txt" \
  "  run-20261125-fx:5 Q: no cost recorded (total_cost_usd null, exit killed)"
has "HC08 a falling session total skips the session's earlier pass too" "$F/out.txt" \
  "  run-20261125-fx:11 S: its session's total falls from \$5.00 to \$3.00 at line 13, so every pass of the session is skipped"
eq "HC09 and its later pass" "$(grep -c -F 'run-20261125-fx:13 S: its session' "$F/out.txt")" "1"
has "HC10 a close past a malformed line is skipped, not priced" "$F/out.txt" \
  "  run-20261125-fx:16 T: a malformed line lies between it and its session's line 14, and could have been one of the session's closes"
eq "HC11 the torn line is named by its line" "$(grep -c '^  run-20261125-fx:15 does not parse as JSON' "$F/out.txt")" "1"
has "HC12 a line that parses to a list is malformed" "$F/out.txt" "  run-20261125-fx:20 parses to a list, not an object"
has "HC13 the helper opened and never closed is listed" "$F/out.txt" "  run-20261125-fx:19 V"
eq "HC14 the close before the window is not counted (\$9 absent from every row)" "$(grep -c '9\.00' "$F/out.txt")" "0"
has "HC15 totals: 4 passes, 3 helpers, 2 runs, \$22, 66 helper-minutes; the side and old files unread" "$F/out.txt" \
  "total: 4 passes of 3 helpers in 2 runs · \$22.00 · 66 helper-minutes · 4 skipped · 2 malformed lines"
has "HC16 the files line counts what was and was not read" "$F/out.txt" \
  "files: 2 read, 1 last written before the window and not read, 1 side files (-unplaced-reads) not read · lane-closed lines read in all files: 9"
has "HC17 the runs read are listed with their counts" "$F/out.txt" "  run-20261125-fx · 3 · 4 · 2"

"$PY" "$PROG" --since 2026-11-24 --records "$R" --all-files >"$F/all.txt" 2>&1
has "HC18 --all-files reads the old file: Z's \$50 joins the total" "$F/all.txt" \
  "total: 5 passes of 4 helpers in 3 runs · \$72.00 · 76 helper-minutes · 4 skipped · 2 malformed lines"
"$PY" "$PROG" --since 2026-11-24 --until 2026-11-26 --records "$R" >"$F/until.txt" 2>&1
has "HC19 --until is exclusive: W's close on 26 November leaves the window" "$F/until.txt" \
  "total: 3 passes of 2 helpers in 1 runs · \$20.00 · 60 helper-minutes · 4 skipped · 2 malformed lines"
"$PY" "$PROG" --since 2026-11-24 --records "$R" --glob 'run-*.jsonl' --glob 's-*.jsonl' >"$F/glob.txt" 2>&1
has "HC20 a second --glob adds its files (s-abc-fx: W's twin)" "$F/glob.txt" \
  "total: 5 passes of 4 helpers in 3 runs · \$24.00 · 72 helper-minutes · 4 skipped · 2 malformed lines"

echo "helper-costs.py: the clean set, the planted set above its control"
C="$F/clean"; mkdir "$C"
cp "$R/run-20261126-fx.jsonl" "$C/"
"$PY" "$PROG" --since 2026-11-24 --records "$C" >"$F/clean.txt" 2>&1
eq "HC21 clean: exit 0" "$?" "0"
if grep -q -F -x 'Skipped passes (0):' "$F/clean.txt" && grep -q -F -x 'Malformed lines (0; they belong to no helper):' "$F/clean.txt" \
   && grep -q -F -x 'Skipped passes (4):' "$F/out.txt" && grep -q -F -x 'Malformed lines (2; they belong to no helper):' "$F/out.txt"; then
  ok "HC22 clean records report 0 skipped and 0 malformed; the planted set reports 4 and 2 on the same lines (control)"
else no "HC22 the clean zero or its control"; fi

echo "helper-costs.py: broken premises print PROBE FAILED and exit 2"
probe(){  # name, expected text, args...
  name="$1"; want="$2"; shift 2
  "$PY" "$PROG" "$@" >"$F/p.txt" 2>&1; rc=$?
  if [ "$rc" = 2 ] && grep -q '^PROBE FAILED: ' "$F/p.txt" && grep -q -F -- "$want" "$F/p.txt"; then ok "$name"; else no "$name  [exit $rc: $(head -c 200 "$F/p.txt")]"; fi
}
mkdir "$F/empty" "$F/nolanes"
printf '%s\n' '{"event": "run-open", "ts": "2026-11-25T10:00:00+0000"}' >"$F/nolanes/run-x.jsonl"
probe "HC23 no record directory" "no record directory at" --since 2026-11-24 --records "$F/absent"
probe "HC24 no file matches" "no record file matches run-*.jsonl" --since 2026-11-24 --records "$F/empty"
probe "HC25 files with no lane-closed line: every zero would be meaningless" "no lane-closed line in the 1 file(s)" --since 2026-11-24 --records "$F/nolanes"
probe "HC26 a window before running totals began is refused" "before 2026-09-19" --since 2026-09-01 --records "$R"
probe "HC27 an unparseable date" "is not a date" --since 24-11-2026 --records "$R"
probe "HC28 --until not after --since" "is not after" --since 2026-11-24 --until 2026-11-24 --records "$R"

echo "helper-costs.py: the source holds no write call (with its control)"
WRITE_RE='open\([^)]*["'"'"'](w|a|x|r\+|wb|ab)|\.write\(|os\.(remove|unlink|rename|replace|makedirs|mkdir|rmdir|chmod|utime|truncate)|shutil\.|\.write_text\(|\.write_bytes\('
printf '%s\n' 'with open(p, "w") as h:' '    h.write("x")' >"$F/control-src.py"
eq "HC29 the write-call grep hits its planted control (2 lines)" "$(grep -c -E "$WRITE_RE" "$F/control-src.py")" "2"
eq "HC30 the program's source holds no write call" "$(grep -c -E "$WRITE_RE" "$PROG")" "0"

echo "helper-costs.py: the input is left byte-identical (last leg)"
"$PY" -c 'import hashlib, os, sys
r = sys.argv[1]
for n in sorted(os.listdir(r)):
    p = os.path.join(r, n); s = os.stat(p)
    print(hashlib.sha256(open(p, "rb").read()).hexdigest(), oct(s.st_mode), int(s.st_mtime), n)' "$R" >"$F/after.txt"
cmp -s "$F/before.txt" "$F/after.txt"; rc=$?
eq "HC31 after every run above, the record folder's manifest (content, mode, mtime, names) is unchanged" "$rc" "0"
# Control: one byte changed in a file of the same folder, under the same permissions, must be caught.
cp -p "$R/run-20261126-fx.jsonl" "$R/zz-control.jsonl"
"$PY" -c 'import hashlib, os, sys
r = sys.argv[1]
for n in sorted(os.listdir(r)):
    p = os.path.join(r, n); s = os.stat(p)
    print(hashlib.sha256(open(p, "rb").read()).hexdigest(), oct(s.st_mode), int(s.st_mtime), n)' "$R" >"$F/ctl-before.txt"
"$PY" -c 'import os, sys
p = sys.argv[1]; st = os.stat(p); b = bytearray(open(p, "rb").read()); b[0] ^= 1
open(p, "wb").write(bytes(b)); os.utime(p, (st.st_atime, st.st_mtime))' "$R/zz-control.jsonl"
"$PY" -c 'import hashlib, os, sys
r = sys.argv[1]
for n in sorted(os.listdir(r)):
    p = os.path.join(r, n); s = os.stat(p)
    print(hashlib.sha256(open(p, "rb").read()).hexdigest(), oct(s.st_mode), int(s.st_mtime), n)' "$R" >"$F/ctl-after.txt"
cmp -s "$F/ctl-before.txt" "$F/ctl-after.txt"; rc=$?
eq "HC32 control: one byte changed (mtime and mode kept) in the same folder is caught by the same check" "$rc" "1"

TOTAL=$((PASS + FAIL))
if [ "$FAIL" -eq 0 ]; then echo "PASS $PASS/$TOTAL"; else echo "FAIL $FAIL/$TOTAL"; exit 1; fi
