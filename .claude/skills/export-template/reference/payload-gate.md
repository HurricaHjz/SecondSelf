# Export-template skill: the payload gate's draft mode, and what the gate leaves to you
   **Draft mode (`publish_guard.py --draft <file>`):** the `suggest` skill's gate. The same probes read one suggestion draft
   before a person files it as a public issue, with the same exits: 0 clean, 1 hits, 2 a broken premise. No allowlist
   applies, and the default agent name `setup.sh` seeds is no needle there, since it identifies nobody. A hit warns:
   a person decides, and nothing files by itself. Its path probe reads more spellings than a payload's, because a draft
   is a person's paste; the guard's header lists them, and what it still does not read.
   **What the gate leaves to you** (it derives and adjudicates; the judgement stays yours):
   - **Extra strings only you can name** — an affiliation, a second handle, an ORCID — go one per
     line in `output/publish-gate-strings.txt` (owner-local, never shipped, absent by default and
     reported as absent on every run). Nothing else reaches the gate that the vault cannot derive.
   - **A credential finding has no allowlist.** Remove the value from the payload, and rotate it
     if it was ever pushed. A value shorter than 6 bytes is not scanned (floor set by judgement, unmeasured) — at that length it is
     ordinary text — and every run counts those on its `personal-strings:` line.
   - **An unallowlisted hit halts for inspection.** Judge it: fix the payload, or adjudicate it into
     `publish-allowlist.md` with its reason, once, permanently. That file states its own format and
     the guard parses it, so an entry that names no file or an unknown placeholder halts the gate.
   - **A provisional entry** (an owner-ruled deferral of a class fix to a named release) carries
     per-file occurrence counts. While the class is deferred those counts track the files' growth:
     an over-cap finding on a file the entry already names is a count refresh, a hit in any other
     file is a real finding.
   - **Its expiry** is reported on every run. At the recap, once the candidate version is derived,
     re-run with `--release <ver>`: a provisional entry the candidate has reached becomes a finding
     and must be removed or re-adjudicated before the commit.
