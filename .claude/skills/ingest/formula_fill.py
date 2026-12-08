#!/usr/bin/env python3
"""formula_fill.py — fill Docling's formula placeholders from a `pdftotext -layout` copy (stdout only).

Usage: python3 -B formula_fill.py <docling.md> <layout.txt>

Docling with no formula model writes each display equation as the line
`<!-- formula-not-decoded -->`. The `-layout` copy of the same PDF keeps the equation's symbols in
their columns. For each placeholder this script takes the last words of the paragraph before it
and the first words of the paragraph after it, finds both runs in the layout copy, in order, and
puts the layout lines between them in a fenced block in the placeholder's place, under a comment
naming the line span. A placeholder is left unfilled, with its reason, where either run is not
found after the previous fill, where the lines between are empty, or where they exceed
MAX_BLOCK lines; a placeholder that does not stand alone on its line is counted and left unfilled.
Placeholders with no anchoring text between them (a line of fewer than MIN_ANCHOR words, such as
"where", does not anchor) share one block: the first carries it and the others point to it.

Prints the filled Markdown on stdout and one summary line on stderr. Exit 0: every placeholder
filled (or none present); 3: at least one left unfilled (stdout still printed, the summary names
each); 2: a premise failure (an unreadable or empty input), with nothing on stdout. Reads only its
two inputs and writes no file.
"""
import re
import sys

PLACEHOLDER = "<!-- formula-not-decoded -->"
ANCHOR_WORDS = 4   # words matched on each side; set by judgement, unmeasured beyond the two papers tried
MIN_ANCHOR = 2     # fewer distinct words than this cannot place a block
# A block longer than this is more likely a missed anchor than one equation: set by judgement,
# unmeasured (the longest GSPO and Attention blocks found when it was set are reported by the suite).
MAX_BLOCK = 60
WORD = re.compile(r"[A-Za-z]{3,}")
LETTERS = re.compile(r"[A-Za-z]+")


def words(text):
    return [w.lower() for w in WORD.findall(text)]


def layout_stream(lines):
    """(word, line index) for every word of the layout copy; a word hyphenated across a line end
    is joined and counted on its first line."""
    # Join on every letter run, then keep the words WORD keeps: a short fragment ("to-" + "ken")
    # must join before the length filter drops it.
    out, carry = [], None
    keep = lambda w: len(w) >= 3
    for i, line in enumerate(lines):
        toks = [(m.group(0).lower(), m.end()) for m in LETTERS.finditer(line)]
        if carry is not None:
            if toks and line.lstrip()[:1].isalpha():
                out.append((carry[0] + toks[0][0], carry[1]))
                toks = toks[1:]
            else:
                out.append(carry)
            carry = None
        hyphen = re.search(r"([A-Za-z]+)-\s*$", line)
        for j, (w, end) in enumerate(toks):
            if hyphen and j == len(toks) - 1 and end == hyphen.end(1):
                carry = (w, i)
            else:
                out.append((w, i))
    if carry is not None:
        out.append(carry)
    return [(w, i) for w, i in out if keep(w)]


def find_run(stream, run, start):
    """Index in `stream` of the first word of `run` at or after `start`, else None."""
    n = len(run)
    for k in range(start, len(stream) - n + 1):
        if all(stream[k + j][0] == run[j] for j in range(n)):
            return k
    return None


def anchors(line):
    """True for a text line with words enough to anchor a block; a shorter one ("where") lies
    inside the block it stands in."""
    s = line.strip()
    return bool(s) and s != PLACEHOLDER and s != "<!-- image -->" and len(words(s)) >= MIN_ANCHOR


def neighbour(md, i, step):
    """The nearest anchoring text line from index i in direction step; None at the edge."""
    j = i + step
    while 0 <= j < len(md):
        if anchors(md[j]):
            return md[j]
        j += step
    return None


def fence_for(block):
    return "~~~" if any(l.lstrip().startswith("```") for l in block) else "```"


def fill(md_text, layout_text):
    md = md_text.split("\n")
    lay = layout_text.split("\n")
    stream = layout_stream(lay)
    out, notes, filled, unfilled = [], [], 0, 0
    cursor = 0            # stream index after the last fill: fills keep the document's order
    group_line = None     # the comment line of the block a run of adjacent placeholders shares
    for i, line in enumerate(md):
        stray = line.count(PLACEHOLDER) if line.strip() != PLACEHOLDER else 0
        if stray:   # inside a line it has no neighbouring sentences to place it: count each, fill none
            unfilled += stray
            notes.append("line %d: %d placeholder(s) not alone on the line" % (i + 1, stray))
        if line.strip() != PLACEHOLDER:
            out.append(line)
            if anchors(line):
                group_line = None
            continue
        if group_line is not None:
            out.append("<!-- formula: in the block above (%s) -->" % group_line)
            filled += 1
            continue
        before, after = neighbour(md, i, -1), neighbour(md, i, 1)
        prev = words(before or "")[-ANCHOR_WORDS:]
        nxt = words(after or "")[:ANCHOR_WORDS]
        reason = None
        if before is None or after is None:
            reason = "no paragraph on one side of it"
        else:
            p = find_run(stream, prev, cursor)
            q = find_run(stream, nxt, p + len(prev)) if p is not None else None
            if p is None:
                reason = "the words before it are not in the layout copy"
            elif q is None:
                reason = "the words after it are not in the layout copy"
            else:
                first, last = stream[p + len(prev) - 1][1] + 1, stream[q][1] - 1
                block = lay[first:last + 1]
                while block and not block[0].strip():
                    block, first = block[1:], first + 1
                while block and not block[-1].strip():
                    block, last = block[:-1], last - 1
                if not block:
                    reason = "no layout lines between its neighbours"
                elif len(block) > MAX_BLOCK:
                    reason = "%d layout lines between its neighbours (over %d)" % (len(block), MAX_BLOCK)
        if reason:
            unfilled += 1
            notes.append("line %d: %s" % (i + 1, reason))
            out.append(line)
            continue
        indent = min(len(l) - len(l.lstrip()) for l in block if l.strip())
        span = "pdftotext -layout lines %d-%d" % (first + 1, last + 1)
        fence = fence_for(block)
        out.append("<!-- formula: %s; symbols as laid out on the page, not typeset -->" % span)
        out.append(fence)
        out.extend(l[indent:].rstrip() for l in block)
        out.append(fence)
        filled += 1
        group_line = span
        cursor = q
    return "\n".join(out), filled, unfilled, notes


def main():
    if len(sys.argv) != 3:
        sys.stderr.write("PROBE FAILED: usage formula_fill.py <docling.md> <layout.txt>\n")
        return 2
    texts = []
    for path in sys.argv[1:]:
        try:
            with open(path, encoding="utf-8") as fh:
                t = fh.read()
        except (OSError, ValueError) as exc:
            sys.stderr.write("PROBE FAILED: %s unreadable (%s)\n" % (path, exc))
            return 2
        if not t.strip():
            sys.stderr.write("PROBE FAILED: %s is empty\n" % path)
            return 2
        texts.append(t)
    text, filled, unfilled, notes = fill(texts[0], texts[1])
    sys.stdout.write(text)
    total = filled + unfilled
    if unfilled:
        sys.stderr.write("UNFILLED %d of %d formula placeholders: %s\n" % (unfilled, total, "; ".join(notes)))
        return 3
    sys.stderr.write("FILLED %d of %d formula placeholders\n" % (filled, total))
    return 0


if __name__ == "__main__":
    sys.exit(main())
