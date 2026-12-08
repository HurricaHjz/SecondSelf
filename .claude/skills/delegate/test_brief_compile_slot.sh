#!/bin/sh
# Test leg for fix 4 (fault entry [2026-11-28 03:32 c]): the compile brief's Assigned sources slot
# names each source in the form `<inbox raw> -> <page> (sources: raw/<category>/<file>)`,
# so a compile helper writes the raw file's final path into the page's `sources:`.
# Usage: test_brief_compile_slot.sh <path to brief-compile.md>
# Exit 0: the slot carries the form. Exit 1: it does not. Exit 2: the file cannot be checked.
if [ "$#" -ne 1 ] || [ ! -r "$1" ]; then
  echo "usage: test_brief_compile_slot.sh <path to brief-compile.md>" >&2
  exit 2
fi
exec python3 - "$1" <<'PYEOF_SLOT'
import re, sys
text = open(sys.argv[1], encoding='utf-8').read()
FORM = '<inbox raw> -> <page> (sources: raw/<category>/<file>)'
slots = [m.start() for m in re.finditer(r'Assigned sources', text)]
if not slots:
    print('FAIL: the template has no "Assigned sources" slot'); sys.exit(1)
a = slots[0]
b = text.find('{{list}}', a)
if b < 0:
    print('FAIL: the Assigned sources slot has no {{list}} placeholder'); sys.exit(1)
between = ' '.join(text[a:b].split())
if FORM not in between:
    print('FAIL: the Assigned sources slot names no post-sort path form (%r between the slot name and {{list}})' % between[:120]); sys.exit(1)
if 'post-sort' not in between and 'after the sort' not in between:
    print('FAIL: the slot gives the form but does not say the bracket holds the path after the sort'); sys.exit(1)
print('PASS: the Assigned sources slot carries the form %s' % FORM); sys.exit(0)
PYEOF_SLOT
