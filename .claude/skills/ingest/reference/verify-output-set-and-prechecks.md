# Ingest skill, Verify step, items 1 and 2: the output set and the M0 pre-checks
1. **Output set by manifest, never by report.** Before the run's first spawn, `touch` a marker file
   beside the run ledger (`~/.llm-wiki/ingest-runs/<run>.marker`) — once per run, never re-touched on a
   resume; after the lane closes, `find <vault>/wiki -name '*.md' -newer <marker>` (absolute path) is the
   candidate set, **intersected with the lane's file whitelist from its brief**: a candidate off the
   whitelist is reported as an "unexpected writer" (a concurrent session, a sync, a lane off its
   contract) and is never scored or rewritten. Controls: the source page the lane reports must be in
   the set — an empty set against a reported page is a broken probe, not a clean one; where the lane's
   durable transcript exists, its Write/Edit/redirect paths (the parity store's scope parser lists
   them) must equal the set. With a concurrent writer named (another run or session writing in the same folders), the transcript write paths decide the set, and the other pages are reported as unexpected writers. Parallel mode takes the set per lane, before merge.
2. **M0 pre-checks, head shell, stdout only — persisted, then named in the brief.** Run `python3
   .claude/skills/lint/tier-cap-check.py --format json` (vault-wide — a clean vault implies a clean
   set); `python3 .claude/skills/lint/anomaly-lister.py --pages <set>` (the page-visible list the
   lane's `## Anomalies` is checked against); `python3 .claude/skills/lint/check-links.py` (dead
   links). Write all three, each under a heading naming its script, to
   `~/.llm-wiki/ingest-runs/<run>-m0-<lane>.txt` beside the run ledger, and let the brief name that
   path instead of pasting the lines: a lane cannot treat brief text as evidence, so it scores a pasted
   line UNVERIFIABLE (`known-issues`, 2026-09-04). The path joins the lane's read grants. A breach here is a miss before the verifier runs.
   **Raw slices (parallel mode).** Run `python3 .claude/skills/ingest/raw_slices.py --raw <converted raw> --page <source page> --lane <compile lane> --ledger <run ledger>` for each source; persist the complete outputs beside the M0 file as `<run>-slices-<lane>.txt` and grant that file for read. The skeleton is structural, independent of the claims. Missing claims, conversion suspicion or hash drift take the whole-read fallback. Conversion pairs count as one source identity before ambiguity is checked; distinct source directories still compete. An empty claim object exits 2; a partial claim with missing source or locator evidence counts unresolved and takes the whole-read fallback. An incomplete output (a missing numbered line, footer or closing `controls:` line) also takes the whole raw. Exit 2 is a broken probe and cannot establish coverage.
