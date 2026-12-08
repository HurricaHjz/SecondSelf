#!/usr/bin/env python3
"""capture_write.py — the sole write path for /gather captures (gather v3.1).

Mechanises the five write-time rules that were behavioural in v3: budget/ceiling
enforcement (via the run ledger), raw immutability (refuses any existing path),
sanitisation (ingest Step-0 rules, tested), complete provenance frontmatter, and
a capture QUALITY GATE — engines can "succeed" while emitting non-content (an
error stub served as a page, an HTML-dominant body from a crashed converter, a
near-empty fetch), so the write path refuses those bodies; retry with the next
engine, and a body you deliberately accept needs --allow-degraded '<why>' (the
acceptance is stamped into the frontmatter and ledger, and declared in the run
report; a body the gate passes but the capturer knows is damaged takes the same
flag and is stamped "declared"). PLATFORM LANE (tier-3 CLIs):
platform output (JSON/YAML/subtitles) is wrapped VERBATIM in closed fenced
blocks at capture — the gate and sanitiser honour that convention (fence-aware),
and bare unfenced whole-body JSON is refused so the convention is mechanical. Fetching stays with the engines (defuddle/curl/markitdown/Jina, and the attended chrome-burner tab); this
script only turns fetched Markdown into a raw/ file. If this script is missing
or broken the run STOPS and asks — never hand-write captures around it.
BROWSER RUNG (browser-capture-rung design, revision at the pre-start gate): the
engine stays a free string (no allow-list); an engine named chrome-burner (or
"chrome (burner)") is the attended burner Chrome tab, and its captures meet the
ABSTRACT-PAGE RULE on top of the gate: a publisher landing page answers the
burner with an abstract that clears the size floor, so such a body is refused
as abstract-only when the text after its abstract is too short to be an
article, or carries no section structure and no reference list (the measures
and their derivations sit beside ARTICLE_MIN_WORDS below), whatever
--allow-degraded says; the URL is printed for the hand-fetch list
(oa_resolve.py --hand-fetch). Verbs:
    write --url U --engine E --ledger-id ID [--title T] [--slug S] [--vault-root PATH]
          [--resolved-url R] [--probe-result P] [--allow-degraded REASON]
        reads Markdown on stdin; writes raw/<slug>.md; appends to the ledger.
        --resolved-url R records the open copy the body came from (oa_resolve.py)
        as `resolved_url:` beside `source_url:`, which stays the row's own URL.
        --probe-result P is capture_probe.py's result.json for the page. Every
        write records the capture check's stamp, in frontmatter (capture_check:)
        and in its ledger entry: with P, the body on stdin is checked against the
        page the probe fetched, whichever engine produced the body ("suspected
        loss — <findings>", "no loss found by the unit check (<counts>); not
        compared: <what the check does not compare>", or "not run — <why>");
        without P, "not run — no probe result given". The check only warns: no
        result, an unreadable, malformed or failed one, a missing capture_probe.py
        and a check that fails to run are stamped not run, never as no loss, and
        none of them, nor anything the check finds, refuses the write
        An arXiv HTML page (arxiv.org/html/<id>, ar5iv) is written with the paper's PDF
        captured beside it (ARXIV PAIR below): its write takes --pdf-capture N, the PDF
        capture's file name beside it, checked to be the same paper's PDF at the same
        version and recorded as `pdf_capture: N`, or --no-pdf REASON, recorded as
        `pdf_capture: "none — REASON"`; with neither it is refused. --pdf-file F keeps the
        PDF F beside its conversion as raw/<slug>.pdf (refused unless F is a PDF).
    plan --url U [--title T] [--slug S] [--ledger-id ID]
        prints the captures U is written as, in order, with each one's write command:
        an arXiv HTML page as its PDF (<slug>-pdf.md + <slug>-pdf.pdf) then the page;
        any other URL as one capture with no PDF beside it. Writes nothing
    check [--engine E] [--url U]
        reads Markdown on stdin; runs the quality gate only (no write, no
        ledger), the abstract-page rule included when E names the burner tab:
        prints PASS (exit 0) or REJECT + reason (exit 3)
    dedup --urls a,b,c | --urls a b c  [--titles 'T1' 'T2']  --control URL [--vault-root PATH]
          [--allow-no-control]
        greps candidate URLs against source_url/converted_from/resolved_url in raw/ + wiki/ (and
        source:, a Web Clipper page's address, inside the frontmatter), and matches
        the arXiv ids and DOIs in those URLs, and each normalised title, against the
        wiki/sources/ + raw/ frontmatter keys (key code loaded from
        ../ingest/dedup_probe.py, never copied — missing, or failing its self-test, exits 2).
        A match prints "ALREADY IN VAULT: <paths> (matched on: <keys>)"; the --control URL
        MUST hit (proof the scan ran — CLAUDE.md §11). A likely-duplicate key runs beside
        the definitive ones and never changes them: the same host (case-folded, a leading
        www. dropped) and the same final path segment (case-folded; a trailing slash,
        .html and .htm dropped; query and fragment ignored) as a raw capture's
        source_url, converted_from, resolved_url or frontmatter source: prints a second line,
        "<url> ~> likely duplicate of <paths> (same host and final slug ...)": advisory,
        shown at the gate for the owner, never an exclusion (versioned docs, generic
        index pages and query-selected items share such keys). A title naming a review site
        (`... | OpenReview`), on either side of a hit resting on a stripped key alone, prints
        'title "T" ~> paper or its review: <paths> (...)' in place of a match: the same
        kind of advisory line, since a review is never a duplicate and the site's name cannot
        say which the page is

--vault-root defaults to this script's OWN vault (three parents above
.claude/skills/gather/), never the cwd; default or explicit, the root must
contain raw/ + wiki/ or write/dedup refuse to run, so a scan never reads
whatever tree the caller stands in.
"""
import argparse, collections, datetime, json, os, re, sys
from urllib.parse import unquote, urlsplit
import run_ledger

CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
# Beyond those, in a frontmatter value only: C0 line ends and tabs, C1 controls (NEL among them), the
# Unicode line and paragraph separators, surrogates and non-characters. A YAML reader refuses or
# breaks a line at these, and the lookup's reader refuses a page carrying one.
FRONT_UNSAFE = re.compile("[\x00-\x1f\x7f-\x9f\u2028\u2029\ud800-\udfff\ufeff\ufffe\uffff]")
BARE_LINK = re.compile(r"\[([^\]\n]+)\]\(([^)\s]+)\)")
HTML_TAG = re.compile(r"<[A-Za-z][^>\n]*>")
# A CLOSED fenced block: column-0 opener, same-string closer alone on its line.
# Deliberate bounds: an unclosed opener never matches (no fence privilege on a
# broken premise); a longer/indented closer is not honoured — the platform
# capture path writes exact column-0 pairs, and anything else stays prose.
FENCED_BLOCK = re.compile(r"(?ms)^(?P<fence>`{3,}|~{3,})[^\n]*\n(?P<body>.*?)^(?P=fence)[ \t]*$\n?")


def sanitise(text):
    """Ingest Step-0 cleanup: strip control bytes; defang stray link syntax.

    Fence-aware (platform captures wrap CLI output verbatim in fenced blocks):
    content inside a CLOSED fence is kept byte-exact apart from the control-byte
    strip — Obsidian renders fences verbatim, so defanging there is needless and
    would corrupt platform JSON (nested arrays read as [[ wiki-link openers).
    An unclosed fence gets no privilege: its text is defanged as prose.
    """
    text = CONTROL_CHARS.sub("", text)  # first: no \x00 survives, so the fence
    stash = []                          # placeholders below cannot collide

    def _stash(m):
        stash.append(m.group(0))
        return f"\x00{len(stash) - 1}\x00"
    text = FENCED_BLOCK.sub(_stash, text)
    text = text.replace("[[", r"\[\[")  # stray wiki-link syntax from math/citations

    def _defang(m):
        target = m.group(2)
        if "://" in target or target.startswith(("#", "/", ".")) or "." in target:
            return m.group(0)  # real link — keep
        return f"{m.group(1)} ({target})"  # [text](bareword) — defang
    text = BARE_LINK.sub(_defang, text)
    for i, block in enumerate(stash):
        text = text.replace(f"\x00{i}\x00", block, 1)
    return text


def resolve_vault_root(given):
    """Return a validated vault root; default = this script's own vault.

    The script lives at <vault>/.claude/skills/gather/, so the vault is three
    parents above this file (realpath, so a symlinked install resolves too).
    Whatever the origin, a root missing raw/ or wiki/ raises (exit 2 in main)
    — a moved script or a wrong explicit path must fail loudly, never scan an
    empty tree (the 2026-08-26 known-issues entry: default "." from /tmp).
    """
    here = os.path.dirname(os.path.realpath(__file__))
    root = os.path.normpath(given or os.path.join(here, "..", "..", ".."))
    missing = [d for d in ("raw", "wiki") if not os.path.isdir(os.path.join(root, d))]
    if missing:
        raise ValueError(f"--vault-root {root} lacks {' + '.join(missing)}/ — not a vault root; "
                         "refusing to scan/write a wrong tree (pass --vault-root explicitly)")
    return root


def slug_from(url, title=None):
    base = title or re.sub(r"^[a-z]+://", "", url)
    s = re.sub(r"[^A-Za-z0-9]+", "-", base).strip("-").lower()[:80].strip("-")
    return s or "capture"


# ARXIV PAIR (known-issues 2026-11-09 00:12 c): an arXiv HTML (LaTeXML) page converted to Markdown can
# print a math-mode number twice and run a table's cells together, and no measure separates such a
# capture from a clean one, so the route never tries to detect the damage: every arXiv HTML capture is
# written with the paper's PDF captured beside it, from which the maths and tables are read. The PDF
# capture is written first, as <slug>-pdf.md with the PDF itself as <slug>-pdf.pdf (--pdf-file); the
# HTML capture is then written with --pdf-capture <slug>-pdf.md, which this script checks is a capture
# of the same paper's PDF, at the same version, beside it, and records as `pdf_capture:`. A paper whose
# PDF cannot be had is written with --no-pdf '<why>', recorded the same way. `plan` prints the pair.
ARXIV_ID = r"(?P<id>\d{4}\.\d{4,5}|[a-z][a-z\-]*(?:\.[A-Z]{2})?/\d{7})(?P<v>v\d+)?"   # 2606.32032v2, math.GT/0309136
ARXIV_HTML_PATH = re.compile(r"^/html/" + ARXIV_ID + r"(?:/.*)?$")
AR5IV_PATH = re.compile(r"^/(?:html|abs)/" + ARXIV_ID + r"(?:/.*)?$")
ARXIV_PDF_PATH = re.compile(r"^/pdf/" + ARXIV_ID + r"(?:\.pdf)?/?$")
PDF_MAGIC = b"%PDF-"
HTML_ENGINE = "curl+markitdown (arXiv HTML)"


def _host_path(url):
    parts = urlsplit(url or "")
    if parts.scheme not in ("http", "https"):
        return "", ""
    return (parts.hostname or "").lower(), parts.path


def arxiv_html(url):
    """(id, version or '') when the URL is an arXiv paper's HTML page — arxiv.org/html/<id>[v<k>] or an
    ar5iv page — else None."""
    host, path = _host_path(url)
    if host in ("arxiv.org", "www.arxiv.org"):
        m = ARXIV_HTML_PATH.match(path)
    elif host in ("ar5iv.org", "www.ar5iv.org", "ar5iv.labs.arxiv.org"):
        m = AR5IV_PATH.match(path)
    else:
        return None
    return (m.group("id"), m.group("v") or "") if m else None


def arxiv_pdf(url):
    """(id, version or '') when the URL is an arXiv paper's PDF (arxiv.org/pdf/<id>[v<k>][.pdf]), else None."""
    host, path = _host_path(url)
    m = ARXIV_PDF_PATH.match(path) if host in ("arxiv.org", "www.arxiv.org", "export.arxiv.org") else None
    return (m.group("id"), m.group("v") or "") if m else None


def capture_plan(url, slug):
    """The captures a URL is written as, in writing order: for an arXiv HTML page the PDF first, then the
    page; for anything else the one capture. Each row: role, url, md (the raw/ name), and for the PDF its
    pdf binary's name; the HTML row names the PDF capture it records."""
    found = arxiv_html(url)
    if not found:
        return [{"role": "page", "url": url, "md": f"{slug}.md"}]
    pid, ver = found
    pdf = {"role": "pdf", "url": f"https://arxiv.org/pdf/{pid}{ver}", "md": f"{slug}-pdf.md", "pdf": f"{slug}-pdf.pdf"}
    return [pdf, {"role": "html", "url": url, "md": f"{slug}.md", "pdf_capture": pdf["md"]}]


def plan_verb(a):
    """Print the capture plan for --url (stdout only; nothing written)."""
    slug = a.slug or slug_from(a.url, a.title)
    rows = capture_plan(a.url, slug)
    lid = a.ledger_id or "<id>"
    if len(rows) == 1:
        print(f"PLAN {a.url}: one capture, raw/{rows[0]['md']}; no PDF beside it (not an arXiv HTML page)")
        return
    pdf, html = rows
    pid, ver = arxiv_html(a.url)
    print(f"PLAN arXiv {pid}{ver} HTML: two captures, the PDF first (2 against the budget)")
    if not ver:
        print("  warning: the address carries no version, so neither does the PDF's; each serves the latest version "
              "when fetched, so fetch both now, or plan the versioned address /html/<id>v<k>")
    print(f"  1 pdf  {pdf['url']} -> raw/{pdf['md']} + raw/{pdf['pdf']}")
    print(f"         fetch: curl -sL '{pdf['url']}' -o <scratch>/paper.pdf; convert it with pdftotext -layout and with "
          "markitdown into the scratch folder, score both with ingest's conversion_score.py, keep the better "
          "(ingest Step 0, Local PDF)")
    print(f"         write: capture_write.py write --url '{pdf['url']}' --slug '{slug}-pdf' --engine '<the kept copy's engine>' "
          f"--pdf-file <scratch>/paper.pdf --ledger-id {lid}")
    print(f"  2 html {html['url']} -> raw/{html['md']}")
    print(f"         fetch: curl -sL '{html['url']}' -o <scratch>/page.html; python3 -m markitdown <scratch>/page.html")
    print(f"         write: capture_write.py write --url '{html['url']}' --slug '{slug}' --engine '{HTML_ENGINE}' "
          f"--pdf-capture '{html['pdf_capture']}' --ledger-id {lid}")
    print("  a PDF that cannot be had: write the HTML with --no-pdf '<why>' in place of --pdf-capture, and report it")


def _frontmatter_value(path, field):
    """The value of a top-level `field:` in the YAML frontmatter of the file at path, quotes stripped; ''
    when the file has no frontmatter or no such field."""
    with open(path, encoding="utf-8", errors="replace") as fh:
        head = fh.read(65536)
    if not head.startswith("---"):
        return ""
    end = head.find("\n---", 3)
    if end < 0:
        return ""
    m = re.search(rf"(?m)^{re.escape(field)}:[ \t]*(.+?)[ \t]*$", head[:end])
    return m.group(1).strip().strip("\"'") if m else ""


def pdf_pairing(a, dest):
    """The `pdf_capture:` value for this write, or None when the write takes none; raises ValueError for
    an arXiv HTML capture given neither flag, and for a --pdf-capture that is not the same paper's PDF
    capture beside dest."""
    page = a.url if arxiv_html(a.url) else a.resolved_url
    html = arxiv_html(page)
    if not html:
        if a.pdf_capture is not None or a.no_pdf is not None:
            raise ValueError("--pdf-capture and --no-pdf belong to an arXiv HTML capture only; "
                             f"{a.url} is not an arXiv HTML page")
        return None
    if a.pdf_capture is not None and a.no_pdf is not None:
        raise ValueError("--pdf-capture and --no-pdf exclude each other")
    if a.pdf_file is not None:
        raise ValueError("--pdf-file keeps a PDF beside its own conversion: pass it with the PDF capture "
                         "(<slug>-pdf.md), never with the HTML page's")
    if a.no_pdf is not None:
        return f'"none — {_one_line(a.no_pdf, limit=None)}"'
    if a.pdf_capture is None:
        raise ValueError(f"an arXiv HTML capture is written with the paper's PDF captured beside it: capture "
                         f"{capture_plan(page, 'x')[0]['url']} first and pass --pdf-capture <its raw/ file name>, "
                         f"or pass --no-pdf '<why>' when the PDF cannot be had (capture_write.py plan --url '{page}' "
                         "prints both steps); nothing written")
    name = a.pdf_capture
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._\-]*\.md", name):
        raise ValueError(f"--pdf-capture takes the file name of a capture beside this one (letters, digits, '.', '_', "
                         f"'-', ending .md), not {name!r}")
    path = os.path.join(os.path.dirname(dest), name)
    if not os.path.isfile(path):
        raise ValueError(f"--pdf-capture {name}: no such capture beside raw/{os.path.basename(dest)} "
                         "(write the PDF capture first); nothing written")
    addresses = [v for v in (_frontmatter_value(path, f) for f in ("source_url", "resolved_url")) if v]
    for src in addresses:                           # the row's own URL, or the open copy it was taken from
        got = arxiv_pdf(src)
        if got and got[0] == html[0] and (not html[1] or got[1] == html[1]):
            return name
    raise ValueError(f"--pdf-capture {name} records {' and '.join(addresses) or 'no source_url'}, which is not the "
                     f"PDF of arXiv {html[0]}{html[1]}; nothing written")


def read_pdf_file(path):
    """The bytes of --pdf-file, refused unless they are a PDF (the %PDF- signature in the first 1,024
    bytes, where readers look for it)."""
    try:
        with open(path, "rb") as fh:
            data = fh.read()
    except OSError as exc:
        raise ValueError(f"--pdf-file {path}: cannot read it ({exc})")
    if PDF_MAGIC not in data[:1024]:
        raise ValueError(f"--pdf-file {path} is not a PDF (no %PDF- signature); nothing written")
    return data


QUALITY_MIN_BYTES = 600
QUALITY_TAG_COUNT = 100     # both tag thresholds must trip before a body is
QUALITY_TAG_RATIO = 0.4     # called HTML-dominant (READMEs with badge HTML pass)
# Platform lane: a fence is inspected as the capture's own payload only when it
# DOMINATES the body — a minority fence is quoted material (a tutorial showing
# an API error example must not be refused). Both judgement-set, unmeasured:
# share 0.5 (a platform capture is a small header + the payload; a quoted
# example is a fraction of its article), tags 30 (hello-world HTML ~10 tags,
# a real served login/error page carries dozens).
QUALITY_FENCE_SHARE = 0.5
QUALITY_FENCE_TAGS = 30
HTML_PAGE_SIG = re.compile(r"(?i)<!DOCTYPE\s+html|<html[\s>]")
# Top-level JSON fields that never carry requested content — error envelopes
# plus response metadata; judgement-set, extend as the platforms teach us.
NONDATA_KEYS = {"error", "errors", "message", "msg", "code", "status", "name",
                "detail", "details", "title", "reason", "success",
                "meta", "metadata", "request_id", "timestamp"}


def _json_payload_reject(payload):
    """Inspect one JSON payload (a dominant fenced platform capture). Returns a
    reason or None. Top-level only — a nested null inside real data is the live
    probes' job, not the gate's; non-JSON (YAML/subtitles) passes through here
    (stdlib has no YAML) and is carried by the size floor + HTML-page signature.
    """
    try:
        obj = json.loads(payload)
    except ValueError:
        return None
    if isinstance(obj, list) and not obj:
        return "empty platform result (JSON [])"
    if isinstance(obj, dict):
        nonempty = {k.lower() for k, v in obj.items() if v not in (None, "", [], {})}
        if nonempty <= NONDATA_KEYS:  # includes the all-empty dict
            named = ", ".join(sorted(nonempty)) or "none"
            return f"platform payload carries no content (non-empty fields: {named})"
    return None


def quality_check(body):
    """Return a rejection reason, or None if the body looks like real content.

    Each check behaves sensibly when its own premise fails: an empty or
    whitespace body is caught by the size floor, a newline-free body gets
    lines >= 1 so the ratio cannot divide by zero, an unclosed fence is simply
    prose, and no pattern here can raise on arbitrary text. False positives
    (a legitimately tiny page, a tutorial dense with literal HTML) go through
    --allow-degraded, declared.

    Platform lane (fenced verbatim CLI output — JSON/YAML/subtitles): closed
    fenced payloads are excluded from the HTML-dominance scan (subtitle markup
    is data, not a crashed converter), and a DOMINANT fence is inspected
    directly — a JSON error/empty payload or a served HTML page (a login wall
    handed to the CLI) is refused.
    """
    text = body.strip()
    if len(text) < QUALITY_MIN_BYTES:
        return f"body too small ({len(text)} bytes < {QUALITY_MIN_BYTES}) — likely a failed fetch"
    head = text[:800]
    if re.search(r"Warning: Target URL returned error \d+", head):
        return "engine error stub ('Target URL returned error') — the page was not captured"
    if re.search(r"^Title: Page Not Found$", head, re.M):
        return "engine returned a Page Not Found shell, not the page"
    if text.startswith(("{", "[")):
        # An all-JSON body is either an engine's API error response served as
        # the page (an error stub can clear the size floor) or platform output missing its fence
        # wrap.
        # Markdown that merely opens with "{"/"[" fails json.loads and passes.
        try:
            json.loads(text)
            return ("body is a bare JSON document, not Markdown — an engine API "
                    "error stub, or unfenced platform output (platform captures "
                    "are fenced; adoption-design runbook step 5)")
        except ValueError:
            pass
    for m in FENCED_BLOCK.finditer(text):
        payload = m.group("body")
        if len(payload) / len(text) < QUALITY_FENCE_SHARE:
            continue  # minority fence — quoted material, not the payload
        reason = _json_payload_reject(payload)
        if reason:
            return reason + " — in the capture's fenced platform payload"
        fence_tags = len(HTML_TAG.findall(payload))
        if HTML_PAGE_SIG.search(payload) and fence_tags >= QUALITY_FENCE_TAGS:
            return (f"fenced payload is an HTML page ({fence_tags} tags, "
                    f"{len(payload) * 100 // len(text)}% of the body) — the "
                    "platform served a page (login wall / error), not data")
    prose = FENCED_BLOCK.sub("", text)
    tags = len(HTML_TAG.findall(prose))
    lines = max(1, prose.count("\n"))
    if tags >= QUALITY_TAG_COUNT and tags / lines >= QUALITY_TAG_RATIO:
        return (f"HTML-dominant body ({tags} tags over {lines} lines) — "
                "the converter emitted markup, not Markdown")
    return None


# ABSTRACT-PAGE RULE (browser-capture-rung design, revision at the pre-start
# gate; the owner's default, kept until the critic gate rules otherwise). The
# burner rung opens only for a row that failed headless and has no open copy
# (same design, "What the revised design solves"), so every burner-tab capture
# is taken to come from a domain that refused headless: the rule applies to an
# engine naming the burner tab, and an engine string that merely mentions it
# ("markitdown of a chrome-burner download") is caught too, the stricter reading.
#
# The rule tests what an article has and a landing page lacks, and names no
# heading. "After the abstract" starts past the paragraph an abstract marker
# opens; with no marker the whole body counts (the lenient reading), and a
# paragraph running past ABSTRACT_MAX_WORDS (a collapsed conversion) is taken
# as the abstract for that many words only. A body is refused as abstract-only
# when
#   1. it carries fewer than ARTICLE_MIN_WORDS words of prose after the
#      abstract, counting neither link text (navigation, related-article lists)
#      nor reference-entry lines (a landing page's reference list is not the
#      article), or
#   2. its text after the abstract carries fewer than ARTICLE_MIN_HEADINGS
#      heading lines and fewer than REFERENCE_MIN_ENTRIES reference-entry lines.
#      A heading is a line shape, never a name: a Markdown heading, a wholly
#      bold line, or a short numbered or all-capitals line. A collapsed
#      conversion (a line longer than COLLAPSED_LINE_CHARS) has no line
#      structure to count, so arm 2 abstains there (its premise fails) and
#      arm 1 decides alone.
# A closed fenced block is quoted material, not the page's own text, and is not
# measured.
# Review these compatibility thresholds on a local corpus containing known full and
# abstract-only captures. The derivation and controls belong with that local record.
BURNER_ENGINE = re.compile(r"(?i)\bchrome\s*[-_ (]\s*burner\b")
# Minimum body words: compatibility default; set by judgement, unmeasured for a new corpus.
ARTICLE_MIN_WORDS = 500
# Minimum headings: compatibility default; set by judgement, unmeasured for a new corpus.
ARTICLE_MIN_HEADINGS = 3
# Minimum reference entries: compatibility default; set by judgement, unmeasured for a new corpus.
REFERENCE_MIN_ENTRIES = 8
# Collapsed-line boundary: compatibility default; set by judgement, unmeasured for a new corpus.
COLLAPSED_LINE_CHARS = 2000
# Abstract word allowance: compatibility default; set by judgement, unmeasured for a new corpus.
ABSTRACT_MAX_WORDS = 400
# Line bounds for a heading and a reference entry: set by judgement, unmeasured.
HEADING_MAX_WORDS = 10
HEADING_MAX_CHARS = 100
REFERENCE_LINE_CHARS = 600
ABSTRACT_MARKER = re.compile(r"(?im)^[ \t>#*_]*abstract\b")
LINK_OR_IMAGE = re.compile(r"!?\[[^\]\n]*\]\([^)\n]*\)")
BARE_URL = re.compile(r"\bhttps?://\S+")
PROSE_WORD = re.compile(r"[^\W\d_][^\W\d_'’-]*")
HEADING_ATX = re.compile(r"^[ \t]{0,3}#{1,6}[ \t]+\S")
HEADING_EMPHASIS = re.compile(r"^(\*\*|__)(?:(?!\1).){1,100}\1[ \t]*:?$")
HEADING_NUMBERED = re.compile(r"^(?:\d{1,2}(?:\.\d{1,2})*\.?|[A-Z](?:\.\d{1,2})+\.?|[IVX]{1,4}\.)[ \t]*[A-Z]")
YEAR_TOKEN = re.compile(r"\b(?:1[89]|20)\d{2}[a-z]?\b")
NAME_INITIAL = re.compile(r"\b[A-Z]\.")
PARAGRAPH_BREAK = re.compile(r"\n[ \t\r]*\n")


def is_burner_engine(engine):
    return bool(engine and BURNER_ENGINE.search(engine))


def _is_heading_line(line):
    t = line.strip()
    if not t or len(t) > HEADING_MAX_CHARS:
        return False
    if HEADING_ATX.match(t) or HEADING_EMPHASIS.match(t):
        return True
    words = len(PROSE_WORD.findall(t))
    if HEADING_NUMBERED.match(t) and words <= HEADING_MAX_WORDS and not t.endswith((".", ",", ";")):
        return True
    return re.search(r"[A-Z]{3}", t) is not None and re.search(r"[a-z]", t) is None and 1 <= words <= HEADING_MAX_WORDS


def _is_reference_entry(line):
    t = line.strip()
    return (0 < len(t) <= REFERENCE_LINE_CHARS and YEAR_TOKEN.search(t) is not None
            and ("et al" in t or NAME_INITIAL.search(t) is not None or t.count(",") >= 2))


def article_measures(body):
    """Measure the text after a capture's abstract: the words of prose (link text and
    reference-entry lines not counted), the heading lines, the reference-entry lines and
    the longest line. Keys: words, headings, references, longest_line, abstract_words, marker.

    Premise failures: an empty or all-fenced body measures zeros; a body with no abstract
    marker is measured whole; a marker with nothing after it leaves nothing to measure.
    """
    prose = FENCED_BLOCK.sub("", (body or "").strip() + "\n")
    after, abstract_words = prose, 0
    m = ABSTRACT_MARKER.search(prose)
    if m:
        rest = prose[m.end():]
        first, _nl, tail = rest.partition("\n")
        if not PROSE_WORD.search(first):  # a bare marker line: the abstract is the next paragraph
            rest = re.sub(r"\A(?:[ \t\r]*\n)+", "", tail)
        parts = PARAGRAPH_BREAK.split(rest, maxsplit=1)
        para, after = parts[0], (parts[1] if len(parts) > 1 else "")
        found = list(PROSE_WORD.finditer(para))
        abstract_words = len(found)
        if abstract_words > ABSTRACT_MAX_WORDS:  # a run-on paragraph: only the cap is the abstract
            after = para[found[ABSTRACT_MAX_WORDS - 1].end():] + "\n\n" + after
            abstract_words = ABSTRACT_MAX_WORDS
    lines = after.splitlines()
    refs = [_is_reference_entry(line) for line in lines]
    return {"words": sum(len(PROSE_WORD.findall(_strip_links(line))) for line, ref in zip(lines, refs) if not ref),
            "headings": sum(1 for line in lines if _is_heading_line(line)),
            "references": sum(refs),
            "longest_line": max((len(line) for line in lines), default=0),
            "abstract_words": abstract_words,
            "marker": m is not None}


def _strip_links(text):
    return BARE_URL.sub(" ", LINK_OR_IMAGE.sub(" ", text))


def abstract_only_reason(body, engine):
    """Return the abstract-only refusal for a burner-tab capture that is not an article
    beyond its abstract (the two arms above), else None.

    Premise failures: an empty or unknown engine is not the burner tab, so the rule does
    not apply (the ordinary gate still does); an empty body measures no words and is
    refused (on the write path the size floor refuses it first); a collapsed conversion
    has no line structure, so only the word arm is applied to it.
    """
    if not is_burner_engine(engine):
        return None
    m = article_measures(body)
    lead = "abstract-only: a chrome-burner capture from a domain that refused headless carries "
    if m["words"] < ARTICLE_MIN_WORDS:
        return (lead + f"{m['words']} words of prose after the abstract, fewer than the "
                f"{ARTICLE_MIN_WORDS} an article carries (link text and reference entries not counted)")
    if (m["longest_line"] <= COLLAPSED_LINE_CHARS and m["headings"] < ARTICLE_MIN_HEADINGS
            and m["references"] < REFERENCE_MIN_ENTRIES):
        return (lead + f"no section structure after the abstract ({m['headings']} heading lines, fewer than "
                f"{ARTICLE_MIN_HEADINGS}) and no reference list ({m['references']} reference entries, fewer "
                f"than {REFERENCE_MIN_ENTRIES})")
    return None


# THE CAPTURE CHECK (capture_probe.py): a web page is fetched once and routed on its HTML (a collapsed or
# tabbed block sends it through markitdown, anything else through defuddle on the same copy), and a
# capture is compared with the page the probe fetched. The comparison only warns: every write records
# its stamp (capture_check: in frontmatter and in the ledger entry), and nothing the check finds, no
# missing, unreadable, malformed or failed result and no missing capture_probe.py refuses a write. The
# engine that produced the body plays no part in it.
STAMP_MAX = 900            # characters of a stamp, as capture_probe.STAMP_MAX; set by judgement
CHECK_VERDICTS = ("no loss found", "suspected loss", "not run")   # capture_probe.VERDICTS
# A provenance field name followed by its colon, which a frontmatter reader looking for an engine field
# anywhere on a line would read inside a stamp (as capture_probe.ENGINE_FIELD_LIKE).
ENGINE_FIELD_LIKE = re.compile(r"(?i)(?<![a-z0-9_])(['\"]?)(converted_by|conversion_engine|converter)(['\"]?)[ \t]*:")


def _probe_module():
    """capture_probe.py from this script's own folder, loaded only when a result is to be read (a copy
    of this script without it still writes, its stamp not run); no cache file is written."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capture_probe.py")
    if not os.path.isfile(path):
        raise ValueError(f"capture_probe.py is missing beside capture_write.py ({path})")
    import importlib.util
    spec = importlib.util.spec_from_file_location("capture_probe", path)
    mod = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    return mod


def _one_line(text, limit=300, keep_fields=False):
    """A stamp, reason or title fit for a double-quoted frontmatter value that every YAML reader takes
    the same way: one line, none of the characters a YAML reader refuses or breaks a line at, a double
    quote written as a single one and a backslash as a slash, and bounded (the bound set by judgement;
    None for a title, whose words key it). A stamp or reason never carries a provenance field name
    followed by its colon; a title keeps its colon (keep_fields), since that colon decides its de-dup
    keys."""
    text = re.sub(r"\s+", " ", FRONT_UNSAFE.sub(" ", str(text))).strip().replace('"', "'").replace("\\", "/")
    text = text if limit is None or len(text) <= limit else text[: limit - 1] + "…"
    return text if keep_fields else ENGINE_FIELD_LIKE.sub(lambda m: m.group(1) + m.group(2) + m.group(3) + " -", text)


def capture_check_stamp(a, body):
    """(verdict, stamp): the capture check's warning for this body, recorded and never a reason to
    refuse it. Without --probe-result there is nothing to compare against; with one, capture_probe.py's
    check_stamp compares the body with the page the probe fetched. Any failure on the way is not run,
    never no loss."""
    if not a.probe_result:
        return "not run", "not run — no probe result given"
    if not os.path.isfile(os.path.join(os.path.dirname(os.path.abspath(__file__)), "capture_probe.py")):
        return "not run", "not run — capture_probe.py is missing beside capture_write.py"
    try:
        verdict, stamp, _info = _probe_module().check_stamp(a.probe_result, body, a.url, also_url=a.resolved_url)
    except Exception as exc:                  # check_stamp never raises; a probe that cannot load or run is not run
        return "not run", _one_line(f"not run — the check could not run: {type(exc).__name__}: {exc}", STAMP_MAX)
    if verdict not in CHECK_VERDICTS or not isinstance(stamp, str) or not stamp.startswith(verdict):
        return "not run", _one_line(f"not run — the check gave no stamp it can record ({verdict!r})", STAMP_MAX)
    return verdict, _one_line(stamp, STAMP_MAX)


def write(a):
    body = sys.stdin.read()
    if not body.strip():
        raise ValueError("empty stdin — nothing fetched, nothing written")
    reason = quality_check(body)
    if reason and not a.allow_degraded:
        raise ValueError(f"quality gate: {reason}; retry with the next engine in the chain — "
                         "a body you deliberately accept needs --allow-degraded '<why>', "
                         "declared in the run report")
    abstract = abstract_only_reason(body, a.engine)
    if abstract:  # not overridable: the design writes such a body "only when" it carries an article
        raise ValueError(f"quality gate: {abstract}; refused whatever --allow-degraded says, nothing written. "
                         f"For the hand-fetch list: {a.url} "
                         f"(python3 .claude/skills/gather/oa_resolve.py --hand-fetch '{a.url}')")
    ledger_path = run_ledger.path_for(a.ledger_id)
    data = run_ledger.load(ledger_path)              # missing → FileNotFoundError (exit 2)
    captured = len(data["captures"])
    if captured >= min(data["budget"], run_ledger.HARD_CEILING):
        raise ValueError(f"budget spent ({captured}/{data['budget']}) — refusing to write; "
                         "raise the budget explicitly or stop")
    slug = a.slug or slug_from(a.url, a.title)
    dest = os.path.join(a.vault_root, "raw", f"{slug}.md")
    if os.path.exists(dest):
        raise ValueError(f"{dest} exists — raw files are immutable; pick another --slug")
    pairing = pdf_pairing(a, dest)                  # an arXiv HTML capture names its PDF capture, or why none
    pdf_bytes = pdf_dest = None
    if a.pdf_file is not None:                      # the PDF itself, kept beside its conversion
        pdf_bytes = read_pdf_file(a.pdf_file)
        pdf_dest = dest[:-3] + ".pdf"
        if os.path.exists(pdf_dest):
            raise ValueError(f"{pdf_dest} exists — raw files are immutable; pick another --slug")
    verdict, stamp = capture_check_stamp(a, body)   # a warning recorded with the capture, never a refusal
    title = _one_line(a.title or slug, limit=None, keep_fields=True)
    front_lines = ["---",
                   f'title: "{title}"',
                   f"source_url: {a.url}"]
    if a.resolved_url:  # the open copy the body came from; source_url stays the row's own URL
        front_lines.append(f"resolved_url: {a.resolved_url}")
    front_lines += [f"converted_from: {a.url}",
                    f"converted_by: {a.engine}",
                    f"converted_on: {datetime.date.today().isoformat()}"]
    if pairing:
        front_lines.append(f"pdf_capture: {pairing}")
    note = _one_line(a.allow_degraded or "", limit=None)
    if reason:  # only reachable with --allow-degraded — stamp the acceptance
        front_lines.append(f'capture_quality: "degraded — {_one_line(reason, limit=None)}; accepted: {note}"')
    elif a.allow_degraded:  # the gate passed; the capturer declares damage the gate cannot see
        front_lines.append(f'capture_quality: "declared — {note}"')
    front_lines.append(f'capture_check: "{stamp}"')
    front = "\n".join(front_lines) + "\n---\n\n"
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8") as fh:
        fh.write(front + sanitise(body))
    if pdf_bytes is not None:
        try:
            with open(pdf_dest, "xb") as fh:        # exclusive: never over an existing file
                fh.write(pdf_bytes)
        except OSError as exc:
            raise ValueError(f"wrote raw/{slug}.md but not its PDF {pdf_dest} ({exc}); the ledger does not "
                             "record this capture — report both and stop")
    entry = {"url": a.url, "slug": slug,
             "ts": datetime.datetime.now().isoformat(timespec="seconds")}
    if a.resolved_url:
        entry["resolved_url"] = a.resolved_url
    if pairing:
        entry["pdf_capture"] = pairing.strip('"')
    if pdf_dest:
        entry["pdf_file"] = f"{slug}.pdf"
    if reason:
        entry["degraded"] = reason
    elif a.allow_degraded:
        entry["degraded"] = f"declared — {a.allow_degraded}"
    entry["capture_check"] = stamp
    data["captures"].append(entry)
    run_ledger.save(ledger_path, data)
    tag = " · DEGRADED (accepted)" if reason else (" · DEGRADED (declared)" if a.allow_degraded else "")
    pair = (f" · PDF beside it: raw/{slug}.pdf" if pdf_dest else "") + (f" · pdf_capture: {pairing.strip(chr(34))}" if pairing else "")
    print(f"wrote raw/{slug}.md · ledger {len(data['captures'])}/{data['budget']} · capture check: {verdict}{tag}{pair}")


def check_verb(a):
    body = sys.stdin.read()
    reason = quality_check(body) or abstract_only_reason(body, a.engine)
    if reason:
        print(f"REJECT: {reason}")
        if reason.startswith("abstract-only"):
            print(f"for the hand-fetch list: {a.url or '(pass --url to name the row)'}")
        sys.exit(3)
    print("PASS: body looks like real content")


def _dedup_keys():
    """Load the arXiv id / DOI / title key logic from the ingest skill's dedup_probe.py — the one
    copy both de-dup probes use. Missing or broken -> exit 2, never 'new'.
    """
    path = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                         "..", "ingest", "dedup_probe.py"))
    if not os.path.isfile(path):
        raise ValueError(f"de-dup key module missing ({path}) — the arXiv id, DOI and title keys "
                         "cannot run; STOP and ask, never report 'new' without them")
    import importlib.util
    spec = importlib.util.spec_from_file_location("dedup_probe", path)
    mod = importlib.util.module_from_spec(spec)
    keep, sys.dont_write_bytecode = sys.dont_write_bytecode, True   # no cache file beside the ingest skill
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = keep
    bad = mod.self_test()
    if bad:
        raise ValueError("de-dup key self-test failed — " + "; ".join(bad))
    return mod


def _report(label, found):
    if found:
        on = sorted({x for labels in found.values() for x in labels})
        print(f"{label} -> ALREADY IN VAULT: {'; '.join(sorted(found))} (matched on: {', '.join(on)})")
    else:
        print(f"{label} -> new")


def slug_key(url):
    """(host, final slug) of an http(s) URL for the likely-duplicate key, else None: the host
    case-folded with a leading www. dropped; the last path segment percent-decoded and case-folded,
    a trailing slash and a .html or .htm ending dropped; query and fragment ignored. A URL with no
    path segment (a site's root) gives no key."""
    try:
        parts = urlsplit(url.strip().strip("\"'"))
        host = (parts.hostname or "").lower()
    except ValueError:
        return None
    if parts.scheme.lower() not in ("http", "https") or not host:
        return None
    if host.startswith("www."):
        host = host[4:]
    seg = unquote(parts.path.rstrip("/").rsplit("/", 1)[-1]).casefold()
    for ending in (".html", ".htm"):
        if seg.endswith(ending):
            seg = seg[: -len(ending)]
            break
    return (host, seg) if seg else None


def dedup(a):
    # accept comma-joined, space-separated (nargs), or mixed: a single accepted form fails as soon
    # as its restatement drifts
    urls = [u.strip() for tok in (a.urls or []) for u in re.split(r"[,\s]+", tok) if u.strip()]
    titles = [t.strip() for t in (a.titles or []) if t.strip()]   # one argument per title, never split
    if not urls and not titles:
        raise ValueError("dedup needs --urls a,b,c (or --urls a b c) and/or --titles 'T1' 'T2'")
    if not a.control and not a.allow_no_control:
        raise ValueError("dedup needs --control <known-present URL> (proof the scan runs); "
                         "--allow-no-control only for a provably fresh vault, and say so")
    dp = _dedup_keys()
    targets = urls + ([a.control] if a.control else [])
    hits = {u: [] for u in targets}
    slugs = collections.defaultdict(set)   # (host, final slug) -> {(raw path, field)}: the advisory key
    # resolved_url: the open copy a capture came from. source: the address an Obsidian Web Clipper page carries
    # alone, read in the frontmatter only, since a page's body uses the word too ("Source: <a cited URL>").
    key = re.compile(r"^(source_url|converted_from|resolved_url|source):", re.I)
    for root in ("raw", "wiki"):
        top = os.path.join(a.vault_root, root)
        for dirpath, _dirs, files in os.walk(top):
            for name in files:
                if not name.endswith(".md"):
                    continue
                fp = os.path.join(dirpath, name)
                try:
                    with open(fp, encoding="utf-8") as fh:
                        head = fh.read(4096)
                        # The de-dup keys live in frontmatter. If the opening --- is not closed
                        # inside the fast window, extend once (64 KB hard stop) rather than
                        # silently scanning a truncated head (§12: bounds need stated headroom).
                        if head.startswith("---") and "\n---" not in head[3:]:
                            head += fh.read(61440)
                except OSError:
                    continue
                rel = os.path.relpath(fp, a.vault_root)
                end = head.find("\n---", 3) if head.startswith("---") else -1   # dedup_probe.py's frontmatter bounds
                front = len(head[:end].splitlines()) if end >= 0 else 0        # the block's lines, its opener included
                for i, line in enumerate(head.splitlines()):
                    m = key.match(line)
                    if not m or (m.group(1).lower() == "source" and i >= front):
                        continue
                    for u in targets:
                        if u and u in line:
                            hits[u].append(rel)
                    if root == "raw":   # the advisory key reads raw captures' own provenance fields
                        k = slug_key(line[m.end():])
                        if k:
                            slugs[k].add((rel, m.group(1).lower()))
    if a.control and not hits[a.control]:
        raise ValueError(f"control URL {a.control} not found — the scan cannot be trusted; "
                         "fix the control or the scan before claiming clean")
    # arXiv id, DOI and normalised title keys over wiki/sources/ and raw/ frontmatter: a paper compiled
    # from a local PDF carries no source_url, so the URL key alone would pass a later URL capture of it
    # as new. Scoped to source pages and raw files: a concept page named
    # after a paper is not a copy of it.
    idx = dp.build_index(a.vault_root, roots=("wiki/sources", "raw"))
    if idx["unreadable"]:
        raise ValueError("unreadable under the key scan: " + "; ".join(idx["unreadable"][:5]))
    if titles and idx["files"] and not idx["title"]:
        raise ValueError(f"title index empty over {idx['files']} files — the title key searched "
                         "nothing, so a title reported new is unproven")
    for u in urls:
        found = {p: ["url"] for p in set(hits[u])}
        for p, labels in dp.lookup(idx, arx=dp.arxiv_ids(u), doi=dp.dois(u)).items():
            found.setdefault(p, []).extend(labels)
        _report(u, found)
        k = slug_key(u)
        likely = sorted({p for p, _f in slugs.get(k, ())} - set(found)) if k else []
        if likely:   # a second line, never the verdict: the line above stays the definitive answer
            fields = sorted({f for p, f in slugs[k] if p in likely})
            print(f"{u} ~> likely duplicate of {'; '.join(likely)} (same host and final slug: {k[0]} · {k[1]}; "
                  f"from {', '.join(fields)}; advisory, never definitive: show it at the gate for the owner, "
                  "never exclude it)")
    for t in titles:
        key = dp.title_key(t)
        if key is None:
            print(f'title "{t}" -> not keyed (under {dp.TITLE_MIN_TOKENS} tokens once normalised); '
                  "check it by eye")
            continue
        found = dp.lookup(idx, titles=[key])
        # A review site's name cannot say whether a page is the paper or its reviews, and a review is never
        # a duplicate (CLAUDE.md section 3): a hit resting on a stripped key alone is shown, never settled.
        stripped_only = found and not any("title" in labels for labels in found.values())
        if stripped_only and (dp.names_review_site(t) or set(found) & idx["review_site"]):
            on = sorted({x for labels in found.values() for x in labels})
            print(f'title "{t}" ~> paper or its review: {"; ".join(sorted(found))} (matched on: {", ".join(on)}; '
                  "a review site's name cannot say which; advisory, never definitive: show it at the gate for "
                  "the owner, never exclude it)")
        else:
            _report(f'title "{t}"', found)
    n = len(dp.SELF_TEST)
    print(f"keys indexed: {idx['files']} files · {len(idx['arxiv'])} arXiv ids · {len(idx['doi'])} DOIs"
          f" · {len(idx['title'])} titles · key self-test {n}/{n} · {len(slugs)} host-and-slug keys over raw/ (advisory)")


def main():
    ap = argparse.ArgumentParser(description="Sole write path for /gather captures (v3.1).")
    ap.add_argument("verb", choices=["write", "dedup", "check", "plan"])
    ap.add_argument("--url"), ap.add_argument("--title"), ap.add_argument("--slug")
    ap.add_argument("--engine", default="unknown",
                    help="the engine that fetched the body (a free string); an engine naming "
                         "chrome-burner meets the abstract-page rule")
    ap.add_argument("--ledger-id", dest="ledger_id")
    ap.add_argument("--urls", nargs="+"), ap.add_argument("--control")
    ap.add_argument("--titles", nargs="+", metavar="TITLE",
                    help="dedup: candidate titles, one argument each (never split), matched as "
                         "normalised titles against wiki/sources/ and raw/ frontmatter")
    ap.add_argument("--allow-no-control", action="store_true")
    ap.add_argument("--allow-degraded", dest="allow_degraded", metavar="REASON",
                    help="write despite a quality-gate rejection, or declare damage the gate "
                         "passed; REASON is stamped into frontmatter + ledger either way "
                         "('degraded — ...' or 'declared — ...') and must be declared in the "
                         "run report (never lifts the abstract-page rule)")
    ap.add_argument("--resolved-url", dest="resolved_url", metavar="URL",
                    help="write: the open copy the body came from (oa_resolve.py), recorded as "
                         "resolved_url: beside source_url:")
    ap.add_argument("--probe-result", dest="probe_result", metavar="PATH",
                    help="write: capture_probe.py's result.json for this page; the body is checked "
                         "against the page the probe fetched and the check's stamp recorded as "
                         "capture_check: in frontmatter and ledger, a warning that never refuses the "
                         "write (without it, or with a result that cannot be read, the stamp is "
                         "'not run — <why>')")
    ap.add_argument("--pdf-file", dest="pdf_file", metavar="PATH",
                    help="write: the PDF this body was converted from, kept beside it as raw/<slug>.pdf "
                         "(refused unless it is a PDF, or when that name exists)")
    ap.add_argument("--pdf-capture", dest="pdf_capture", metavar="NAME",
                    help="write, an arXiv HTML capture: the file name of the same paper's PDF capture, "
                         "written beside it first; checked and recorded as pdf_capture:")
    ap.add_argument("--no-pdf", dest="no_pdf", metavar="REASON",
                    help="write, an arXiv HTML capture whose PDF cannot be had: recorded as "
                         "pdf_capture: \"none — REASON\" and reported")
    ap.add_argument("--vault-root", default=None,
                    help="vault to scan/write (default: this script's own vault; "
                         "must contain raw/ + wiki/)")
    a = ap.parse_args()
    try:
        if a.verb in ("write", "dedup"):   # check and plan read no vault — no root needed
            a.vault_root = resolve_vault_root(a.vault_root)
        if a.verb != "write" and (a.pdf_file or a.pdf_capture or a.no_pdf is not None):
            raise ValueError("--pdf-file, --pdf-capture and --no-pdf belong to write")
        if a.verb == "plan":
            if not a.url:
                raise ValueError("plan needs --url")
            plan_verb(a)
            return
        if a.verb == "write":
            if not (a.url and a.ledger_id):
                raise ValueError("write needs --url and --ledger-id")
            if a.no_pdf is not None and (not a.no_pdf.strip() or re.search(r"[\r\n]", a.no_pdf)):
                raise ValueError("--no-pdf needs a non-empty one-line reason")
            if a.allow_degraded is not None and not a.allow_degraded.strip():
                raise ValueError("--allow-degraded needs a non-empty reason")
            if a.allow_degraded is not None and re.search(r"[\r\n]", a.allow_degraded):
                raise ValueError("--allow-degraded needs a one-line reason "
                                 "(a line break would inject frontmatter)")
            if a.resolved_url is not None and not re.fullmatch(r"https?://\S+", a.resolved_url):
                raise ValueError("--resolved-url needs one http(s) URL with no whitespace "
                                 "(a newline would inject frontmatter)")
            write(a)
        elif a.verb == "check":
            check_verb(a)
        else:
            dedup(a)
    except FileNotFoundError as e:
        print(f"capture_write: ledger missing ({e}) — STOP and ask the owner; "
              "never hand-write a capture around this script", file=sys.stderr)
        sys.exit(2)
    except ValueError as e:
        print(f"capture_write: {e}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
