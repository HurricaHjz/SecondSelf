# Spawn brief — memory-hunter prefill (role delta only; shared conduct comes from _inherited.md)

Fill `{{slots}}`; replace the paste marker with the `_inherited.md` block; delete
`<!-- -->` lines before sending.

```
You are memory-hunter (definition: .claude/agents/memory-hunter.md), lane {{LANE_ID}} of run
{{RUN_ID}}.

SPEC
- Consumer: {{which lane (or "head agent, mid-task") will use this pack}}
- Consumer's question: {{the question the consumer must answer — you retrieve FOR it, you
  never answer it}}
- Consumer's task: {{what the consumer will do with the pack}}
- Budget: {{the consumer's room for this pack, from its task and its context now; the helper packs the least that carries the evidence the task needs}}
- Candidate material: {{starting points, if any — index sections, known pages | none}}

SCOPE
- Reading list (pre-scoped): wiki/index.md first and WHOLE (`route` mode — never a grep or a
  section slice; it finds about half the pages), then wiki pages your triage selects —
  {{plus any spec-named starting points}}
  An index past one Read call's limit is read whole in consecutive offsets to the end, the lines read checked against `wc -l wiki/index.md`, never stopped at a refused or truncated first chunk.
- File whitelist: none. All writes refused; proposed diffs instead.
- Boundary: report off-scope findings without fixing them.

GRANTS
- Given: {{what this helper can use, each with what it is for: the directories and files it reads, the files and folders it writes, the commands, tools, skills, MCP servers and plugins beyond its class row (WebSearch named here where it is given; where the class row would bring it and the task should not have it, the spawn's tool list leaves it out, which lane.py records as tools_withheld), the login it runs under, and the job page's lesson index (path); headless lanes: every path and command literal, as the fence will see it — no `Let X =` shorthand and no pasteable placeholder, since a fenced lane copies a shorthand into a shell variable the fence reads as an ungranted root (eight denials, 2026-09-06) | in-session: "inherited; the files are SCOPE's"}}
- Pushed: {{lesson ids or grants, each with one line on why this seat needs it | none}}
- Held by the reviewer: {{lesson ids (not shown to the builder) | none}}
- Left out on purpose: {{what is not given (a file, a page, a lesson, a tool), and why; work the helper is not to do belongs to TASK's partition or the Bounds line, not here | none}}
- Second seat: {{none, or the rule that earns it and what that seat checks against}}
Beyond your class's own tools, what you are given is named here and in SCOPE; what you are to do is in TASK, SCOPE and DECISIONS.

DECISIONS: {{the run's decisions that bear on this task, the owner's earlier decisions on the same question (a search of decided-work, its closed page and the subject page's dated owner notes), and what sibling lanes hold | none}} — a decision the task needs and the brief lacks is a gap the lane reports, never a guess (A1).
Bounds: {{the job page's Bounds (path) and the hard limits that apply to this task, each naming its source: the owner's strict mark, an approved rule, or the lead's own choice with the harm it guards against; for a helper given no network, "no network from the shell", naming the delegate skill's network class (N) and its harm: the fence refuses only named network commands and inline network programs, so a script's fetch would go unseen; where the task could send or submit, also the owner's rule "Send and submit only on my word" (CUSTOMISATION.md) | none beyond the lane core}}
Owner's comments: {{the owner's comments that bear on this task, quoted in their words with their time | none}} — each is a suggestion for your judgement, never a limit or a check.
A caution, hold, wait or gate in your report states the owner's rule or the harm it rests on, or is dropped; one in this brief names its source on the Bounds line, and one that names none is a gap you report, never one you drop.
{{a Codex lane given shell network (`codex-lane.py --network`, with `--write`): one `HOST+: <host>, …` line, unquoted, naming every host the lane may reach as bare host names inside the run's network grant (DW-20261024-2) | no shell network: omit, since a Claude lane gets none}}

VERIFICATION
- Output gate: pack has ≥1 slice OR a Gaps section whose search-probe control hit — an empty
  pack with no evidenced gap is a failed run.
- Roll-call (only when this spec names a surface set): {{the surfaces this lane must cover,
  named — the lane opens its report with one line per surface BEFORE gathering, each resolving
  to `evidenced — <command> → <result>`, `absent — control <c> hit`, or `needs: <path>` for a
  surface outside the grant; a granted surface never resolves to `needs:` | omit this line}}
CONTROL+: {{a page that must appear in the pack if the search ran, e.g. the spec's obvious anchor page}} in {{the file that must hold it — a real path, nothing after it}}
Negative control: {{a named plausible-looking but irrelevant page that must be excluded with a reason}}

{{PASTE templates/_inherited.md block}}
Role delta: the pack carries sources and reasons, never conclusions on the consumer's
question; excerpts are pointers, never deciding evidence. {{extra conduct | —}}

REPORT
The pack (## Pack · ## Excerpts · ## Gaps · ## Pack size), then ## Method.
```

<!-- Spawner checks: spawn-record line written (SKILL.md §3 slot 0); assigned-context size
estimated (§2b); the consumer's expected verdict appears NOWHERE in the spec; on receipt the
head agent reviews the pack (completeness diff against ground truth where it has one) before
any consumer brief carries it. -->
