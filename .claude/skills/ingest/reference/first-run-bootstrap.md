# Ingest skill, Step 5: first-run bootstrap
- **First-run bootstrap**: if `wiki/index.md` or `wiki/log.md` is missing (a fresh clone), create it first
  — an empty `index.md` with the standard `## Sources / Entities / Tools / Models / Benchmarks / Concepts
  / Syntheses / Experience / Developments / Maps / User` headers, and a `log.md` seeded with one `setup` entry. On this
  same fresh-vault branch, **once**, ensure the graph colour palette: run
  `python3 .claude/skills/lint/apply-palette.py --apply` (idempotent — a no-op if the shipped palette is
  intact; restores it if a fresh clone had `colorGroups` wiped by Obsidian). If it prints `APPLIED…`, tell
  the user to reload Obsidian with the graph view closed. This runs **only** here (registries missing),
  never on a normal ingest. Then proceed.
