#!/bin/sh
# test_decided_fingerprint.sh — the suite for decided-fingerprint.py (delegate skill).
#
# A fixture snapshot with planted defects (a malformed id, a zero id, a bare sentence, a blank-looking
# line, open lines above To build and after Related, a non-ASCII line that tests the byte sort), its
# figures checked against the pre-flight template's own shell commands (grep -c, awk, LC_ALL=C sort,
# shasum -a 256) as an independent reading; its copy with one line changed (`changed`), its identical
# copy and a copy changed outside the range (`unchanged`); the broken premises (PROBE FAILED, exit 2);
# and a last leg proving the program leaves its inputs byte-identical, with its own control.
#
# Run: sh test_decided_fingerprint.sh        (last line PASS n/n or FAIL k/n)
#      DECIDED_FINGERPRINT=/path/to/copy sh test_decided_fingerprint.sh   to test another copy
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
PROG="${DECIDED_FINGERPRINT:-$HERE/decided-fingerprint.py}"
PY="${PYTHON:-python3}"
export PYTHONDONTWRITEBYTECODE=1
F=$(mktemp -d "${AIMYTH_TEST_ROOT:-${TMPDIR:-/tmp}}/decided-fp-test.XXXXXX") || exit 2
trap 'rm -rf "$F"' EXIT INT TERM
PASS=0; FAIL=0
ok(){ PASS=$((PASS+1)); echo "  ok   — $1"; }
no(){ FAIL=$((FAIL+1)); echo "FAIL   — $1"; }
eq(){ if [ "$2" = "$3" ]; then ok "$1"; else no "$1  [want $3, got $2]"; fi; }
line(){ grep -E "^$2( |$)" "$1" | head -1; }      # the program's figure line that opens with $2

[ -f "$PROG" ] || { echo "PROBE FAILED: no program at $PROG"; echo "FAIL 1/1"; exit 1; }

S="$F/snap"; mkdir "$S"
cat >"$S/snapshot.md" <<'SNAP_END'
---
title: "Decided work"
---

# Decided work

- [ ] **DW-20261101-1** · an open line above To build, misplaced · decided 1 November 2026
## To build

- [ ] **DW-20261127-2** · build b · decided 27 November 2026
- [ ] **DW-20261127-1** · build a · decided 27 November 2026
- [ ] DW-20261127-3 · an id that is not bold
an arbitrary sentence in the range
@@BLANK@@
- [ ] **DW-20261127-4** · Écrire la note · decided 27 November 2026

## Later on purpose

- [ ] **DW-20261120-1** · a later line · later: the v1.0 sort ("later", 20 November 2026)
- [ ] **DW-20261120-0** · a zero id

## How this page works

- **A line.** The box, a bold id, the work.

## Related

- [ ] **DW-20261102-1** · an open line after Related, misplaced
SNAP_END
# The blank-looking line (a tab and three spaces) is planted here, since an editor may strip it.
TAB=$(printf '\t')
sed "s/^@@BLANK@@\$/${TAB}   /" "$S/snapshot.md" >"$S/snapshot.tmp" && mv "$S/snapshot.tmp" "$S/snapshot.md"
eq "DF00a the planted blank-looking line holds a tab and three spaces" "$(grep -c "^${TAB}   \$" "$S/snapshot.md")" "1"
# The same snapshot with one line in the range changed, and one changed outside it.
sed 's/build a · decided/build A · decided/' "$S/snapshot.md" >"$S/changed.md"
sed 's/The box, a bold id, the work\./The box and a bold id./' "$S/snapshot.md" >"$S/outside.md"
cp "$S/snapshot.md" "$S/same.md"
manifest(){ "$PY" -c 'import hashlib, os, sys
r = sys.argv[1]
for n in sorted(os.listdir(r)):
    p = os.path.join(r, n); s = os.stat(p)
    print(hashlib.sha256(open(p, "rb").read()).hexdigest(), oct(s.st_mode), int(s.st_mtime), n)' "$1"; }
manifest "$S" >"$F/before.txt"

echo "decided-fingerprint.py: the figures, against the template's own commands"
# The independent reading: the commands the template names, on the same snapshot.
REF_N=$(awk '/^## To build$/{s="To build";on=1;next} /^## Later on purpose$/{s="Later on purpose";next} /^## How this page works$/{on=0} on && /[^[:space:]]/{print s "\t" $0}' "$S/snapshot.md" | wc -l | tr -d ' ')
REF_I=$(awk '/^## To build$/{on=1;next} /^## How this page works$/{on=0} on && /[^[:space:]]/' "$S/snapshot.md" | grep -E -c '^- \[ \] \*\*DW-[0-9]{8}-[1-9][0-9]*\*\* · ')
REF_D=$(awk '/^## To build$/{s="To build";on=1;next} /^## Later on purpose$/{s="Later on purpose";next} /^## How this page works$/{on=0} on && /[^[:space:]]/{print s "\t" $0}' "$S/snapshot.md" | LC_ALL=C sort | shasum -a 256 | cut -d' ' -f1)
REF_W=$(grep -c '^- \[ \]' "$S/snapshot.md")
REF_C=$(awk '/^## To build$/{on=1;next} /^## How this page works$/{on=0} on' "$S/snapshot.md" | grep -c '^- \[ \]')
eq "DF00 the reference itself reads the planted snapshot as N 7, I 4, W:C 8:6 (the fixture's design)" "$REF_N $REF_I $REF_W:$REF_C" "7 4 8:6"

"$PY" "$PROG" "$S/snapshot.md" >"$F/out.txt" 2>"$F/err.txt"
eq "DF01 exit 0" "$?" "0"
eq "DF02 nothing on stderr" "$(wc -c <"$F/err.txt" | tr -d ' ')" "0"
eq "DF03 the headings: one of each" "$(line "$F/out.txt" headings:)" "headings: ## To build 1 · ## Later on purpose 1 · ## How this page works 1"
eq "DF04 N: the bare sentence and the malformed lines count, the blank-looking line does not" "$(line "$F/out.txt" N | cut -d' ' -f2)" "$REF_N"
eq "DF05 I: the unbolded and the zero id are not well-formed" "$(line "$F/out.txt" I | cut -d' ' -f2)" "$REF_I"
eq "DF06 D equals the template's awk | LC_ALL=C sort | shasum -a 256 (the É line sorts last bytewise)" "$(line "$F/out.txt" D)" "D $REF_D"
eq "DF07 W:C: the open lines above To build and after Related are outside the range" "$(line "$F/out.txt" W:C)" "W:C $REF_W:$REF_C"
eq "DF08 the differences" "$(line "$F/out.txt" N-I)" "N-I 3 · N-C 1 · W-C 2"

echo "decided-fingerprint.py: changed and unchanged against the last figures"
"$PY" "$PROG" "$S/same.md" --last "$F/out.txt" >"$F/same.txt" 2>&1
eq "DF09 the identical copy: unchanged, exit 0" "$?:$(tail -1 "$F/same.txt" | cut -d: -f1)" "0:unchanged"
"$PY" "$PROG" "$S/changed.md" --last "$F/out.txt" >"$F/chg.txt" 2>&1
eq "DF10 one line in the range changed: changed, exit 0" "$?:$(tail -1 "$F/chg.txt" | cut -d: -f1)" "0:changed"
eq "DF11 the changed copy keeps N and I (one word changed) but not D" "$(line "$F/chg.txt" N | cut -d' ' -f2) $(line "$F/chg.txt" I | cut -d' ' -f2) $([ "$(line "$F/chg.txt" D)" != "D $REF_D" ] && echo differs)" "7 4 differs"
"$PY" "$PROG" "$S/outside.md" --last "$F/out.txt" >"$F/out2.txt" 2>&1
eq "DF12 a line changed outside the range leaves D, so: unchanged" "$(tail -1 "$F/out2.txt" | cut -d: -f1)" "unchanged"
printf 'Decided-work read at 20:24: N = 7, I = 4, D = %s, W:C 8:6\n' "$REF_D" >"$F/last-prose.txt"
"$PY" "$PROG" "$S/snapshot.md" --last "$F/last-prose.txt" >"$F/prose.txt" 2>&1
eq "DF13 a last record written as prose (D = <hex>) is read too" "$(tail -1 "$F/prose.txt" | cut -d: -f1)" "unchanged"

echo "decided-fingerprint.py: an empty range hashes as empty input"
printf '%s\n' '# Decided work' '## To build' '' '## Later on purpose' '## How this page works' >"$F/empty.md"
"$PY" "$PROG" "$F/empty.md" >"$F/empty.txt" 2>&1
eq "DF14 N 0 and D the SHA-256 of no bytes" "$(line "$F/empty.txt" N | cut -d' ' -f2) $(line "$F/empty.txt" D)" \
  "0 D $(printf '' | shasum -a 256 | cut -d' ' -f1)"

echo "decided-fingerprint.py: broken premises print PROBE FAILED and exit 2"
probe(){  # name, expected text, args...
  name="$1"; want="$2"; shift 2
  "$PY" "$PROG" "$@" >"$F/p.txt" 2>&1; rc=$?
  if [ "$rc" = 2 ] && grep -q '^PROBE FAILED: ' "$F/p.txt" && grep -q -F -- "$want" "$F/p.txt"; then ok "$name"; else no "$name  [exit $rc: $(head -c 300 "$F/p.txt")]"; fi
}
grep -v '^## Later on purpose$' "$S/snapshot.md" >"$F/nolater.md"
probe "DF15 a heading missing" "exactly once (counts 1, 0, 1)" "$F/nolater.md"
{ cat "$S/snapshot.md"; echo '## To build'; } >"$F/twice.md"
probe "DF16 a heading repeated" "exactly once (counts 2, 1, 1)" "$F/twice.md"
printf '%s\n' '## Later on purpose' 'x' '## To build' 'y' '## How this page works' >"$F/order.md"
probe "DF17 headings out of order" "not in the order" "$F/order.md"
sed 's/^an arbitrary sentence in the range$/### A stray heading/' "$S/snapshot.md" >"$F/between.md"
probe "DF18 another heading between them, named by its line" "line 13 '### A stray heading'" "$F/between.md"
"$PY" -c 'import sys; d = open(sys.argv[1], "rb").read(); open(sys.argv[2], "wb").write(d.replace(b"\n", b"\r\n"))' "$S/snapshot.md" "$F/crlf.md"
probe "DF19 CRLF lines: an anchored heading count reads none, as grep's would" "counts 0, 0, 0" "$F/crlf.md"
printf '## To build\n\377\n## Later on purpose\n## How this page works\n' >"$F/latin.md"
probe "DF20 not UTF-8" "is not UTF-8" "$F/latin.md"
probe "DF21 no snapshot" "cannot read the snapshot" "$F/absent.md"
printf 'no figures here\n' >"$F/nod.txt"
probe "DF22 a --last file holding no D" "holds no D" "$S/snapshot.md" --last "$F/nod.txt"
{ cat "$F/out.txt"; line "$F/chg.txt" D; } >"$F/twod.txt"
probe "DF23 a --last file holding two different D values" "holds 2 different D values" "$S/snapshot.md" --last "$F/twod.txt"

echo "decided-fingerprint.py: the source holds no write call (with its control)"
WRITE_RE='open\([^)]*["'"'"'](w|a|x|r\+|wb|ab)|\.write\(|os\.(remove|unlink|rename|replace|makedirs|mkdir|rmdir|chmod|utime|truncate)|shutil\.|\.write_text\(|\.write_bytes\('
printf '%s\n' 'with open(p, "w") as h:' '    h.write("x")' >"$F/control-src.py"
eq "DF24 the write-call grep hits its planted control (2 lines)" "$(grep -c -E "$WRITE_RE" "$F/control-src.py")" "2"
eq "DF25 the program's source holds no write call" "$(grep -c -E "$WRITE_RE" "$PROG")" "0"

echo "decided-fingerprint.py: the inputs are left byte-identical (last leg)"
manifest "$S" >"$F/after.txt"
cmp -s "$F/before.txt" "$F/after.txt"; rc=$?
eq "DF26 after every run above, the snapshot folder's manifest (content, mode, mtime, names) is unchanged" "$rc" "0"
cp -p "$S/same.md" "$S/zz-control.md"
manifest "$S" >"$F/ctl-before.txt"
"$PY" -c 'import os, sys
p = sys.argv[1]; st = os.stat(p); b = bytearray(open(p, "rb").read()); b[0] ^= 1
open(p, "wb").write(bytes(b)); os.utime(p, (st.st_atime, st.st_mtime))' "$S/zz-control.md"
manifest "$S" >"$F/ctl-after.txt"
cmp -s "$F/ctl-before.txt" "$F/ctl-after.txt"; rc=$?
eq "DF27 control: one byte changed (mtime and mode kept) in the same folder is caught by the same check" "$rc" "1"

TOTAL=$((PASS + FAIL))
if [ "$FAIL" -eq 0 ]; then echo "PASS $PASS/$TOTAL"; else echo "FAIL $FAIL/$TOTAL"; exit 1; fi
