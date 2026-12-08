# Spawn brief — merge conflict prefill

Fill the slots and include the inherited conduct block for an in-session lane.

```
You are wiki-compile (definition: .claude/agents/wiki-compile.md), lane {{LANE_ID}} of run {{RUN_ID}} · model {{model}} · effort {{effort}}.

TASK
Resolve the plan's conflicting targets and the manual targets assigned with them. Read each target once alongside every competing claim and diff. Return one resolved unified diff per target, the canonical-name map and link diffs for source pages that named losing variants. Propose every page change; the head applies it.

DECISIONS
{{the run's decisions, the owner's earlier decisions on the same question (a search of decided-work, its closed page and the subject page's dated owner notes), canonical-name decisions already made and unresolved gaps}}
Bounds: {{the job page's Bounds (path) and the hard limits that apply to this task, each naming its source: the owner's strict mark, an approved rule, or the lead's own choice with the harm it guards against; for a helper given no network, "no network from the shell", naming the delegate skill's network class (N) and its harm: the fence refuses only named network commands and inline network programs, so a script's fetch would go unseen; where the task could send or submit, also the owner's rule "Send and submit only on my word" (CUSTOMISATION.md) | none beyond the lane core}}
Owner's comments: {{the owner's comments that bear on this task, quoted in their words with their time | none}} — each is a suggestion for your judgement, never a limit or a check.
A caution, hold, wait or gate in your report states the owner's rule or the harm it rests on, or is dropped; one in this brief names its source on the Bounds line, and one that names none is a gap you report, never one you drop.

GRANTS
- Given: {{the read directories and the write scope are SCOPE's, below; the commands, tools, skills, MCP servers and plugins beyond the class row, and the login, each with what it is for | the class row's, and the head's login}}
- Pushed: {{lesson ids or grants, each with one line on why this seat needs it | none}}
- Held by the reviewer: {{lesson ids (not shown to the builder) | none}}
- Left out on purpose: {{what is not given (a file, a page, a lesson, a tool), and why; work the helper is not to do belongs to TASK's partition or the Bounds line, not here | none}}
- Second seat: {{none, or the rule that earns it and what that seat checks against}}
Beyond your class's own tools, what you are given is named here and in SCOPE; what you are to do is in TASK, SCOPE and DECISIONS.

SCOPE
- Read: {{absolute target paths, competing claim objects and diff paths, affected source-page paths, plan file}}.
- File whitelist: {{this lane's absolute diff directory}} and {{run ledger, append only}}.
- Boundary: every wiki page is read-only. No registry edits or raw sorting.

LEDGER AND DIFFS
- Append `lane_open` with `role: conflict`, using the spawn record's lane id and model/effort. All timestamps come from the shell clock at append time. Append `lane_close` with the resolved diff list.
- Record each target's base sha256 prefix and its resolved diff's hash, both the first 16 hex digits used by `source_hash` and de-dup. A create carries the schema's frontmatter, sections and aliases, including acronym and expansion where the source gives both.
- Preserve competing statements when evidence does not settle them; name the unresolved conflict. Never infer missing evidence or raise a confidence tier yourself. Report every proposed confidence lift, including one introduced during resolution.
- Link diffs use the same base and hash duties. The canonical-name map names each losing variant and its surviving target.

VERIFY
Check every diff against its base and every canonical-name mapping against the claims. Include a must-hit control and an absent-pattern control in the report. The head reads each resolved diff and runs `merge_plan.py --vault <vault> --resolved <diff>`; any confidence lift requires the head's full-page read before application. Resolved diffs have no new verify score.

REPORT
Per target: resolved diff path, base, diff_hash, confidence change and evidence; canonical-name map; source link diffs; controls; conflicts and gaps. Nothing outside the whitelist is written.

{{inherited conduct block}}
```
