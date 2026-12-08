# Lint skill, step 1: index consistency
Run `python3 .claude/skills/lint/check-index.py --vault .` (exit 0 = the probe ran, findings or none;
2 = broken premise). It compares `wiki/index.md` with the pages on disk and prints three lists with their
counts: **unindexed pages** (on disk, registered by no `- [[…]]` entry), **dangling index entries**
(registered, no page on disk) and **duplicate entries** (the same target registered twice). The rules are
deep-lint `audit-pools.py`'s, copied so a reader can check them against it: resolution on the basename with or without
`.md`, `index.md` and `log.md` excluded as pages, and a page's frontmatter `aliases:` counting as a
resolution on both sides (one deliberate departure from audit-pools, which aliases the dangling side only). It
prints `SCANNED: <pages> pages · <entries> index entries` as its own positive control (§11): a root it cannot
scan ends in `PROBE FAILED` and exit 2 before any list prints, so a clean result always carries non-zero counts.
Copy the three figures into the report — never re-derive them by hand. Shared stems are printed as information, not a finding.
