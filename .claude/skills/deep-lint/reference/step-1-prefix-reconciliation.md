# Deep-lint skill, step 1: always-on prefix reconciliation
- **Always-on prefix reconciliation (`prefix-budget.py`):** measure every always-on context layer —
  `wc -c CLAUDE.md` · each skill's `SKILL.md` frontmatter (the ever-loaded `name:`/`description:`
  block between the `---` markers), per skill · **each `.claude/agents/*.md` frontmatter, per
  definition** (the harness surfaces every definition's name and description in the system prompt of
  every session, exactly as it does for skills; measure the whole frontmatter block, the same
  convention as the skill arm — **markers included**: two `---` lines and their newlines total 8 B.
  Also measure **each user-level skill's and each enabled plugin's skill's `SKILL.md` frontmatter, per skill**,
  using the configured skill and plugin roots, because both ride every session's skill listing; and measure `wc -c CUSTOMISATION.md` (§13 imports it on every request) and the
  count of **project-declared** MCP servers (`.mcp.json` / project settings; report `0 declared`, not
  a bare `0` — user-level servers load into the session too and this probe does not see them, so a
  bare zero would overstate what was checked) — and report the absolute total as ≈ tokens/request
  (bytes ÷ 4). Report `wiki/index.md` beside it as entries × bytes-per-entry (`grep -c '^- \[\['` and `wc -c`) and attribute the delta since the last entry to new entries versus densification (the registry-read policy, its growth section). Then **reconcile composition — never threshold the total** (CLAUDE.md §12: a growth
  threshold converts sanctioned change into alarm). Diff each layer against the per-file figures in the previous deep-lint entry
  (`grep "prefix budget:" wiki/log.md | tail -1`; first run, or first after a format change, =
  baseline — say so; **the agents layer and the `declared` MCP wording were added 2026-08-28, so the
  first run after that date is a format baseline for those two fields and cannot diff them; the user-skills and plugin-skills layers were added 2026-09-13, with the same consequence for the first run after that date**) and
  annotate every delta with its cause: **new/retired skill or agent definition** (sanctioned — §12
  logs it) · **matches a `framework |` log entry** since the last run (sanctioned) ·
  **`CUSTOMISATION.md` delta** (user-space: report the number, never "unexplained" — owner edits need
  no log) · **UNEXPLAINED — the only flag** (report-only; trimming is never automatic, §12 governs any
  cut). Record this run's figures per skill and per definition so the next run can reconcile:
  `prefix budget: CLAUDE.md <N> B · skills <M> B (<name> <n> · …) · agents <A> B (<name> <n> · …) · user-skills <U> B (<name> <n> · …) · plugin-skills <P> B (<plugin>:<skill> <n> · …) · customisation <K> B · MCP <k> declared · total ≈<T> tok/request`.
