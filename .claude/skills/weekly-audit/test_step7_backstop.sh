#!/bin/sh
# Suite for step7_backstop.py (the approvals list). Usage: sh test_backstop.sh <scratch parent> [<vault root> [<control>]]
# Builds a fixture vault in a fresh mktemp -d under <scratch parent>, removed at the end; with <vault root>,
# one live leg runs read-only, and <control> names a deliverable of that vault the list must name (A or B).
# Ends PASS n/n or FAIL k/n.
HERE=$(cd "$(dirname "$0")" && pwd)
T="$HERE/step7_backstop.py"
PARENT=${1:?scratch parent}
VAULT=${2:-}
LIVECTL=${3:-}
FX=$(mktemp -d "$PARENT/bk.XXXXXX") || { echo "PROBE FAILED: no scratch"; exit 2; }
n=0; k=0
ok(){ n=$((n+1)); echo "ok   $1"; }
no(){ n=$((n+1)); k=$((k+1)); echo "FAIL $1"; }
expect(){ lab=$1; want=$2; sub=$3; shift 3
  out=$("$@" 2>&1); rc=$?
  if [ "$rc" = "$want" ] && printf '%s' "$out" | grep -qF -- "$sub"; then ok "$lab"
  else no "$lab  [exit $rc, wanted $want; wanted text: $sub]"; printf '%s\n' "$out" | tail -3 | sed 's/^/      /'; fi; }
lacks(){ lab=$1; sub=$2; shift 2
  out=$("$@" 2>&1); rc=$?
  if [ "$rc" = 0 ] && ! printf '%s' "$out" | grep -qF -- "$sub"; then ok "$lab"
  else no "$lab  [exit $rc; text that must be absent: $sub]"; printf '%s\n' "$out" | tail -3 | sed 's/^/      /'; fi; }
SH=$(command -v shasum || command -v sha256sum)
sha12(){ python3 -B -c 'import hashlib,sys; print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest()[:12])' "$1"; }
V="$FX/vault"; R="$V/output/approvals.md"
CTL=output/email-final-sent.md
mkdir -p "$V/output/fundings/fund" "$V/output/reports" "$V/wiki/user"
printf '# Email\n\nSent on 3 January 2026 to the admissions team.\n' > "$V/$CTL"
printf '# Statement to the fund\n\n**Status 2026-11-20:** final, sent by the owner.\n\nI am a self-funded student.\n' > "$V/output/fundings/fund/statement.md"
printf '%% Sent on 3 January 2026 to the fund, the owner'\''s edit of 2 January.\n\\documentclass{article}\n\\begin{document}\nA. Student. Paper in preparation for an AAAI-27 workshop.\n\\end{document}\n' > "$V/output/cv.tex"
printf '%%PDF-1.4 a stand-in for a binary deliverable \001\002\003\n' > "$V/output/fundings/fund/form.pdf"
printf '# Profile\n\n- a fact\n' > "$V/wiki/user/About Me.md"
line(){ # line <path> <tail>: one register line for <path>, its sha256 taken from the file's bytes
  printf -- '- **Approved 2026-11-20 02:05 (owner, session ab12cd34 02:05:10):** `%s`, sha256 %s%s\n' "$1" "$(sha12 "$V/$1")" "$2"; }

expect "no register yet: the probe runs and lists the approvals with no record (the control among them)" 0 "register lines 0 · no record 3" python3 -B "$T" "$V" --control "$CTL"
expect "N4, .tex: a CV whose status sits in a % comment and has no record is listed" 0 "A	output/cv.tex" python3 -B "$T" "$V" --show
printf '# Approved texts\n\nOne line for each final text the owner approved (the output skill, Step 7).\n\n' > "$R"
line output/fundings/fund/statement.md "; facts on About Me, Profile." >> "$R"
TEXB=$(sha12 "$V/output/cv.tex")
line output/cv.tex "; facts on About Me, Publications; held for their yes: the paper's outward name." >> "$R"
line output/fundings/fund/form.pdf "; facts on About Me, Profile." >> "$R"
expect "N4, .tex: a hold on a .tex CV's record is listed as held" 0 "B	output/cv.tex	held for their yes: the paper's outward name" python3 -B "$T" "$V" --show
[ "$(sha12 "$V/output/cv.tex")" = "$TEXB" ] && ok "N4, .tex: the record sits beside the CV, which stays byte-identical (and so still builds)" || no "the CV changed"
lacks "N4, .tex: once recorded, the CV is no longer listed as having no record" "A	output/cv.tex" python3 -B "$T" "$V" --show
expect "any type: a binary deliverable's record checks against its bytes, nothing changed" 0 "changed since approval (on demand) 0" python3 -B "$T" "$V" --drift
printf 'x' >> "$V/output/fundings/fund/form.pdf"
expect "any type: a byte changed in the binary deliverable shows on demand (--drift)" 0 "drift	output/fundings/fund/form.pdf" python3 -B "$T" "$V" --drift --show
printf '\n**Status 2026-12-01:** a follow-up sent.\n' >> "$V/output/fundings/fund/statement.md"
expect "a status note added inside the file after approval changes its bytes, so --drift shows it" 0 "drift	output/fundings/fund/statement.md" python3 -B "$T" "$V" --drift --show
lacks "advice: the weekly list itself never lists a sanctioned edit (no repeating row without an action)" "statement.md" python3 -B "$T" "$V" --show
python3 -B - "$R" <<'PYEOF'
import sys
p = sys.argv[1]
s = open(p, encoding="utf-8").read().replace("; held for their yes: the paper's outward name.", " (the paper's outward name written on the owner's yes of 2026-11-22).")
open(p, "w", encoding="utf-8").write(s)
PYEOF
expect "N3 control: once the owner answers and the line is updated, nothing is held" 0 "held 0 ·" python3 -B "$T" "$V"
printf -- '- **Approved 2026-11-21 10:00 (owner, session ef56 10:00:00):** `output/fundings/fund/nosha.md`; facts on About Me, Profile.\n' >> "$R"
printf '# A text\n\nApproved.\n' > "$V/output/fundings/fund/nosha.md"
expect "the form: a register line with no sha256 is listed" 0 "D	output/fundings/fund/nosha.md" python3 -B "$T" "$V" --show
printf -- '- **Approved 2026-10-06 18:00 (owner, session 9a8b 18:00:00):** `output/meeting-notes/gone.md`, sha256 0123456789ab; facts on About Me, Research.\n' >> "$R"
expect "a register line whose file has gone, and that does not say so, is listed" 0 "E	output/meeting-notes/gone.md" python3 -B "$T" "$V" --show
python3 -B - "$R" <<'PYEOF'
import sys
p = sys.argv[1]
s = open(p, encoding="utf-8").read().replace("`output/meeting-notes/gone.md`, sha256 0123456789ab; facts on About Me, Research.", "`output/meeting-notes/gone.md`, sha256 0123456789ab; facts on About Me, Research; gone 2026-12-01 (the attic, on the owner's word).")
open(p, "w", encoding="utf-8").write(s)
PYEOF
expect "advice: once the line says the file has gone, it clears (no repeating row)" 0 "gone unsaid 0" python3 -B "$T" "$V"
# A line that starts like a record but fails the form is listed (F), never skipped, its hold with it.
expect "the form, well kept: nothing is off the form yet" 0 "off form 0" python3 -B "$T" "$V"
printf -- '- **Approved 2026-11-22 09:00 (owner, session 77aa (turn 3) at 09:00):** `output/fundings/fund/held.md`, sha256 0123456789ab; facts on About Me, Profile; held for their yes: the prize.\n' >> "$R"
printf '# A text\n\nThe prize.\n' > "$V/output/fundings/fund/held.md"
expect "the form: a bracket inside the locator fails the form, and the line is listed as off form, its hold with it" 0 "F	output/fundings/fund/held.md	a line that starts like a record, or carries a hold or a sha256, and fails the form (output/approvals.md:10); it holds for their yes: the prize" python3 -B "$T" "$V" --show
printf -- '- **Approved 2026-11-22 (owner, session 77aa 09:00):** `output/fundings/fund/notime.md`, sha256 0123456789ab; facts on About Me, Profile.\n' >> "$R"
printf -- '- **Approved 2026-11-22 09:00 (owner, session 77aa 09:00)**: `output/fundings/fund/colon.md`, sha256 0123456789ab; facts on About Me, Profile.\n' >> "$R"
printf -- '- Approved 2026-11-22 09:00 (owner, session 77aa 09:00): `output/fundings/fund/plain.md`, sha256 0123456789ab.\n' >> "$R"
expect "the form: a date with no time, the colon outside the bold, and no bold at all are each off the form (4 lines in all)" 0 "off form 4" python3 -B "$T" "$V"
printf -- '- **Approved 2026-11-22 09:30 (owner, session 77aa 09:30):** `output/fundings/fund/caps.md`, sha256 0123456789ab; facts on About Me, Profile; Held for their yes: the grant.\n' >> "$R"
printf '# A text\n\nThe grant.\n' > "$V/output/fundings/fund/caps.md"
expect "a hold is read in any case: a capitalised hold on a line in the form is listed as held" 0 "B	output/fundings/fund/caps.md	held for their yes: the grant" python3 -B "$T" "$V" --show
# The second form: a file the owner says is not an approved text clears its A row while its bytes are those it names.
printf '# Email\n\nSent on 5 January 2026 to the board.\n' > "$V/output/other-sent.md"
printf -- '**Not an approved text 2026-11-23 10:00 (owner, session 88bb 10:00):** `%s`, sha256 %s.\n' "$CTL" "$(sha12 "$V/$CTL")" >> "$R"
lacks "the second form: a not-approved line clears its file's A row" "A	$CTL" python3 -B "$T" "$V" --show
OUT=$(python3 -B "$T" "$V" --show 2>&1)
if printf '%s' "$OUT" | grep -qF "A	output/other-sent.md" && ! printf '%s' "$OUT" | grep -qF "A	$CTL"; then ok "the second form: it clears only the file it names (another file's A row stands)"; else no "the second form: the named file and the other file  [$(printf '%s' "$OUT" | grep -F 'sent.md' | tr '\n' ' ')]"; fi
expect "the second form: never counted as a register line nor as off form, and counted apart" 0 "register lines 6 · no record 1 · held 1 · no sha256 1 · gone unsaid 0 · off form 4 · not approved 1" python3 -B "$T" "$V"
printf 'x' >> "$V/$CTL"
expect "the second form: once the file's bytes change from its sha256, the A row returns, saying why" 0 "A	$CTL	a sending or approval recorded in the file, no register line; its not-approved line's sha256 no longer matches its bytes" python3 -B "$T" "$V" --show
expect "the second form: --help gives its form" 0 "**Not an approved text YYYY-MM-DD HH:MM (owner, <locator>):** \`<path>\`, sha256" python3 -B "$T" --help
OLDTXT=$(python3 -B -c 'import re; print(bool(re.match(r"^\*\*Approved \d{4}-\d{2}-\d{2} \d{2}:\d{2} \(owner, [^)]*\):\*\* final text\b", "% **Approved 2026-11-20 02:05 (owner, s):** final text")))')
[ "$OLDTXT" = False ] && ok "N4 as found: version 4's in-file pattern cannot match a .tex status comment (the register needs no comment form)" || no "version 4's pattern unexpectedly matched"
expect "premise: the control not listed is PROBE FAILED, exit 2" 2 "PROBE FAILED: control" python3 -B "$T" "$V" --control output/fundings/fund/statement.md
expect "premise: no output folder is PROBE FAILED, exit 2" 2 "PROBE FAILED: no folder" python3 -B "$T" "$FX/none"
mkdir -p "$FX/badreg/output"; printf '# A text\n' > "$FX/badreg/output/a.md"; printf '# Approved texts\n\n\377\376 not UTF-8\n' > "$FX/badreg/output/approvals.md"
expect "a register that is not UTF-8 is PROBE FAILED, exit 2, naming it, never a summary" 2 "PROBE FAILED: output/approvals.md could not be read ('utf-8' codec can't decode byte 0xff" python3 -B "$T" "$FX/badreg"
# Built for the weekly review; each of these fails on the prototype the list was built from.
expect "built: --help prints the usage and the five conditions, exit 0" 0 "F  OFF FORM" python3 -B "$T" --help
expect "built: every run checks its own reading in memory, all eight controls caught, with no --control given" 0 "controls 8/8 caught in memory" python3 -B "$T" "$V"
python3 -B - "$T" "$FX/broken_pattern.py" <<'BREAK_EOF'
import sys
src, dst = sys.argv[1], sys.argv[2]
lines = open(src, encoding="utf-8").read().split("\n")
hits = [i for i, l in enumerate(lines) if l.startswith("STRONG = re.compile(")]
if len(hits) == 1:   # a pattern that matches nothing: the case of a pattern that has stopped matching
    lines[hits[0]] = 'STRONG = re.compile(r"(?!)")'
open(dst, "w", encoding="utf-8").write("\n".join(lines))
BREAK_EOF
grep -q '^STRONG = re.compile(r"(?!)")$' "$FX/broken_pattern.py" && ok "built: the copy's strong pattern now matches nothing (the next leg's premise)" || no "built: the copy's pattern was not broken (premise)"
expect "built: a copy whose strong pattern no longer catches a sending is PROBE FAILED, exit 2, with no --control given" 2 "PROBE FAILED: in-memory control not caught: the strong pattern catches a planted sending" python3 -B "$FX/broken_pattern.py" "$V"
expect "built: an unknown option is PROBE FAILED, exit 2, never ignored" 2 "PROBE FAILED: unknown option '--shwo'" python3 -B "$T" "$V" --shwo
if [ -n "$VAULT" ] && [ -d "$VAULT/output" ]; then
  LB=$(find "$VAULT/output" "$VAULT/wiki/user" -type f -newer "$HERE/step7_backstop.py" 2>&1 | wc -l | tr -d ' ')
  if [ -n "$LIVECTL" ]; then
    expect "live, read-only: the list reads the vault, its controls caught, and the named live control is listed" 0 "control+ $LIVECTL: listed" python3 -B "$T" "$VAULT" --control "$LIVECTL"
  else
    expect "live, read-only: the list reads the vault and its controls are caught (no live control named)" 0 "controls 8/8 caught in memory" python3 -B "$T" "$VAULT"
  fi
  LA=$(find "$VAULT/output" "$VAULT/wiki/user" -type f -newer "$HERE/step7_backstop.py" 2>&1 | wc -l | tr -d ' ')
  [ "$LB" = "$LA" ] && ok "live: no file under output/ or wiki/user changed during the live leg" || no "live: files changed during the leg"
else
  no "live leg: no vault root given (premise)"
fi
manifest(){ ( cd "$1" && find . -type f | LC_ALL=C sort | while IFS= read -r f; do $SH "$f"; done ); }
manifest "$V" > "$FX/m-run1"; python3 -B "$T" "$V" --drift --show > "$FX/run.out"; manifest "$V" > "$FX/m-run2"
cmp -s "$FX/m-run1" "$FX/m-run2" && ok "the probe writes nothing: the fixture vault is byte-identical across a run" || no "the fixture changed during a run"
cp -p "$V/$CTL" "$FX/ctl-copy.md"; C1=$($SH "$FX/ctl-copy.md")
python3 -B -c 'import sys; p=sys.argv[1]; b=bytearray(open(p,"rb").read()); b[2]=88; open(p,"wb").write(bytes(b))' "$FX/ctl-copy.md"; C2=$($SH "$FX/ctl-copy.md")
[ "$C1" != "$C2" ] && ok "control: a one-byte change, same folder and permissions, is caught by the same checksum" || no "control: a one-byte change went unseen"
rm -rf "$FX"
[ -e "$FX" ] && no "scratch removed" || ok "scratch removed"
if [ "$k" = 0 ]; then echo "PASS $n/$n"; exit 0; else echo "FAIL $k/$n"; exit 1; fi
