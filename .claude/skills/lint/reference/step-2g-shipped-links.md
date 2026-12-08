# Lint skill, step 2g: shipped-surface wikilinks
Every `.md` under `.claude/skills/` and `.claude/agents/` ships with the public framework; a `[[wikilink]]`
in one of them that resolves in this vault but not in the published copy is dead for every installer — the
class the 2026-08-30 delegate-skill finding proved. Run `python3 .claude/skills/lint/check-shipped-links.py --skip-skill <name> .`
(one `--skip-skill` per skill the exporter's skip lines keep out of every public build, the names the publish gate's leg 14 passes) and copy its first line into the report verbatim. Scope is keyed on the export's auto-discovery contract
(`list_skills`/`list_agents`), minus vault-shaped content bundled inside a skill (any `wiki/` or `raw/`
segment, i.e. the shipped seed demo); names that ship are never findings (`index`, `log`, and the seed's own
pages); links inside code spans, fenced blocks and HTML comments are not links; targets resolve as Obsidian
does, frontmatter aliases included; root docs are out of scope (their `[[…]]` are naming examples by design). A link dead in both copies is counted on
the control line, never flagged: shipped skills use placeholders such as `[[topic]]`. The script carries its
own §11 control (a synthetic surface linking a synthetic page must be caught) and tells legitimate absence
from a broken premise: an empty `wiki/` (a fresh install, the published copy itself) reports `n/a`; a missing
`wiki/`, no surfaces, an unreadable surface or a silent self-control reports `PROBE FAILED`, never "clean".
Exit 1 = findings: the fix, applied after the report and listed, is rewriting the citation in ship-safe
wording — the page name in code font, no link — never deleting the reference. The publish gate's test suite runs the same script
(its leg 14), so an edit-time miss here is caught there; regression fixtures live beside the script
(`bash .claude/skills/lint/test_check_shipped_links.sh`).
