#!/usr/bin/env python3
"""Suite for formula_fill.py: planted cases that must fill, cases that must stay unfilled, premise
failures, and a last leg showing the script leaves its inputs byte-identical (with a control that
the same check catches a changed byte). Fixtures live in a temporary folder removed at the end.
Run: python3 -B test_formula_fill.py   (ends PASS n/n or FAIL k/n)
"""
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "formula_fill.py")
PH = "<!-- formula-not-decoded -->"
results = []


def check(name, cond, detail=""):
    results.append(bool(cond))
    print("%s %s%s" % ("ok  " if cond else "FAIL", name, "" if cond else "  -- " + detail))


def run(tmp, name, md, lay, raw_args=None):
    a, b = os.path.join(tmp, name + ".md"), os.path.join(tmp, name + ".txt")
    for path, text in ((a, md), (b, lay)):
        if text is not None:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
    args = raw_args if raw_args is not None else [a, b]
    p = subprocess.run([sys.executable, "-B", SCRIPT] + args, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def main():
    tmp = tempfile.mkdtemp(prefix="formula-fill-test.")
    try:
        before = "We define the clipped objective for each token as follows."
        after = "Here the ratio compares the new policy with the old one."
        md = "\n".join([before, "", PH, "", after, ""])
        lay = "\n".join([before, "", "      J(theta) = E [ min(r A, clip(r) A) ]      (1)", "", after, ""])

        # 1 simple fill
        rc, out, err = run(tmp, "simple", md, lay)
        check("simple: exit 0", rc == 0, "rc=%d err=%s" % (rc, err))
        check("simple: placeholder replaced", PH not in out, out)
        check("simple: block holds the layout line, dedented",
              "J(theta) = E [ min(r A, clip(r) A) ]      (1)" in out.split("\n"), out)
        check("simple: comment names the span", "pdftotext -layout lines 3-3" in out, out)
        check("simple: fenced with ```", "```" in out and "~~~" not in out, out)
        check("simple: summary", err.strip() == "FILLED 1 of 1 formula placeholders", err)

        # 2 unanchored: placeholder before any paragraph (must stay, exit 3)
        rc, out, err = run(tmp, "edge", "\n".join([PH, "", after, ""]), lay)
        check("unanchored: exit 3", rc == 3, "rc=%d" % rc)
        check("unanchored: placeholder kept", PH in out, out)
        check("unanchored: reason named", "line 1: no paragraph on one side of it" in err, err)

        # 3 adjacent placeholders split by a one-word line share one block
        md3 = "\n".join([before, "", PH, "", "where", "", PH, "", after, ""])
        lay3 = "\n".join([before, "", "   y = f(x)   (1)", "where", "   f(x) = x^2   (2)", "", after, ""])
        rc, out, err = run(tmp, "adjacent", md3, lay3)
        check("adjacent: exit 0, 2 of 2", rc == 0 and "FILLED 2 of 2" in err, "rc=%d err=%s" % (rc, err))
        check("adjacent: one block", out.count("```") == 2, out)
        check("adjacent: second points to the first",
              "<!-- formula: in the block above (pdftotext -layout lines 3-5) -->" in out, out)

        # 4 hyphenated anchor word in the layout copy
        lay4 = "\n".join(["We define the clipped objective for each to-", "ken as follows.", "",
                          "   L = sum_t l_t   (4)", "", after, ""])
        rc, out, err = run(tmp, "hyphen", md, lay4)
        check("hyphen: filled across a hyphenated line end", rc == 0 and "L = sum_t l_t   (4)" in out,
              "rc=%d err=%s" % (rc, err))

        # 5 the cursor moves forward: a repeated sentence takes the later block for the later placeholder
        rep = "The update below is written as follows."
        md5 = "\n".join([rep, "", PH, "", "The first form holds for small steps.", "", rep, "", PH, "",
                         "The second form holds for large steps.", ""])
        lay5 = "\n".join([rep, "   A = first form   (5)", "The first form holds for small steps.", rep,
                          "   B = second form   (6)", "The second form holds for large steps.", ""])
        rc, out, err = run(tmp, "cursor", md5, lay5)
        blocks = out.split("```")
        check("cursor: exit 0", rc == 0, "rc=%d err=%s" % (rc, err))
        check("cursor: second block is the later equation, not the first again",
              len(blocks) == 5 and "B = second form" in blocks[3] and "A = first form" not in blocks[3], out)

        # 6 no placeholders: output identical to input
        plain = "# Title\n\nOnly prose here, with no equations at all.\n"
        rc, out, err = run(tmp, "none", plain, lay)
        check("none: exit 0 and output identical", rc == 0 and out == plain, repr(out))
        check("none: summary 0 of 0", "FILLED 0 of 0" in err, err)

        # 7 block length bound: 60 lines fills, 61 does not
        for n, want in ((60, 0), (61, 3)):
            layn = "\n".join([before] + ["   x_%d = %d" % (k, k) for k in range(n)] + [after, ""])
            rc, out, err = run(tmp, "long%d" % n, md, layn)
            check("bound: %d lines -> exit %d" % (n, want), rc == want, "rc=%d err=%s" % (rc, err))
        check("bound: 61 named in the reason", "61 layout lines between its neighbours (over 60)" in err, err)

        # 8 empty block: neighbours adjacent in the layout copy
        rc, out, err = run(tmp, "empty", md, "\n".join([before, "", after, ""]))
        check("empty: exit 3 with reason", rc == 3 and "no layout lines between its neighbours" in err, err)

        # 9 the words after it are missing from the layout copy
        rc, out, err = run(tmp, "nonext", md, "\n".join([before, "   z = 1", "Something else entirely.", ""]))
        check("missing next: exit 3 with reason",
              rc == 3 and "the words after it are not in the layout copy" in err and PH in out, err)

        # 10 the words before it are missing
        rc, out, err = run(tmp, "noprev", md, "\n".join(["Unrelated opening text here.", "   z = 1", after, ""]))
        check("missing prev: exit 3 with reason",
              rc == 3 and "the words before it are not in the layout copy" in err, err)

        # 11 a block holding ``` switches the fence to ~~~
        lay11 = "\n".join([before, "   ```odd = 1", after, ""])
        rc, out, err = run(tmp, "fence", md, lay11)
        check("fence: ~~~ when the block holds ```", rc == 0 and out.count("~~~") == 2, out)

        # 12 an image placeholder beside it does not anchor; the sentence before it does
        md12 = "\n".join([before, "", "<!-- image -->", "", PH, "", after, ""])
        rc, out, err = run(tmp, "image", md12, lay)
        check("image: filled past an image placeholder", rc == 0 and "J(theta)" in out, err)
        check("image: image placeholder kept", "<!-- image -->" in out, out)

        # 12b F2 (R-CODE review 1): a placeholder inside a line is counted and makes the run exit 3,
        # beside one alone on its line that still fills
        md12b = "\n".join([before, "", PH, "", after, "", "Inline %s here, and %s twice." % (PH, PH), ""])
        rc, out, err = run(tmp, "inline", md12b, lay)
        check("inline: exit 3, every occurrence counted", rc == 3 and "UNFILLED 2 of 3" in err, "rc=%d err=%s" % (rc, err))
        check("inline: the line named, kept as it was, the lone one still filled",
              "line 7: 2 placeholder(s) not alone on the line" in err and "Inline %s here" % PH in out
              and "J(theta)" in out, err + out)

        # 13 premise failures: exit 2 and nothing on stdout
        rc, out, err = run(tmp, "x", None, None, raw_args=[os.path.join(tmp, "absent.md"), os.path.join(tmp, "absent.txt")])
        check("premise: missing file exit 2, empty stdout", rc == 2 and out == "" and "PROBE FAILED" in err, err)
        rc, out, err = run(tmp, "blank", "  \n", lay)
        check("premise: empty input exit 2", rc == 2 and out == "" and "is empty" in err, err)
        rc, out, err = run(tmp, "x", None, None, raw_args=["only-one"])
        check("premise: wrong argument count exit 2", rc == 2 and out == "", err)

        # 14 inputs byte-identical after a run; control: a changed byte in the same folder is caught
        a, b = os.path.join(tmp, "simple.md"), os.path.join(tmp, "simple.txt")
        manifest = {p: sha(p) for p in (a, b)}
        rc, out, err = run(tmp, "x", None, None, raw_args=[a, b])
        after_sha = {p: sha(p) for p in (a, b)}
        check("protected: exit 0 and inputs byte-identical", rc == 0 and after_sha == manifest, err)
        ctl = os.path.join(tmp, "control.md")
        shutil.copyfile(a, ctl)
        ctl_before = sha(ctl)
        with open(ctl, "r+b") as fh:
            first = fh.read(1)
            fh.seek(0)
            fh.write(bytes([first[0] ^ 1]))
        check("protected control: a changed byte is caught by the same check", sha(ctl) != ctl_before)
        listing = sorted(os.listdir(tmp))
        check("protected: the script created no file", "control.md" in listing and not any(
            n.endswith((".out", ".tmp", ".bak")) for n in listing), listing)
    finally:
        shutil.rmtree(tmp)
    n, k = len(results), results.count(False)
    print("PASS %d/%d" % (n, n) if k == 0 else "FAIL %d/%d" % (k, n))
    return 0 if k == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
