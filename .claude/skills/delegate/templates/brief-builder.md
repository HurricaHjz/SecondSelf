# Spawn brief — builder prefill (role delta only; shared conduct comes from _inherited.md)

Fill EVERY `{{slot}}`; an empty slot is a spawn blocker. Replace the paste marker with the
block from `_inherited.md`, verbatim. Lines starting `<!--` are spawner guidance — delete
before sending. Send the fenced body as the Agent prompt.

<!-- Spawner: DONE-TESTS holds the same tests the reviewer's brief judges this build by, copied
word for word into both briefs before either spawns, so the builder's first pass is checked against
what the review reads. A test the reviewer adds later goes into the builder's resume brief before
its next leg, never only into the review. -->

*Kept here from CLAUDE.md §12, whose line there points here: read before building a check, script or hook.*

- **Attack a new guard before shipping it.** For any added check, script or hook, enumerate what it
  does when its own premise fails (missing file, deleted marker, zero-match pattern) and make each
  case behave sensibly — a guard that fires on its own broken premise is worse than no guard. Size
  this testing to what the check does. A check that only warns needs one case that must warn and
  one that must not; it must never say "all clear" when it should warn or could not finish, and
  must stay light on time and memory. Nothing more is needed, such as records that survive every
  crash. A check that blocks keeps the full testing: it must neither let through what it should
  stop nor stop what it should let through, and it states and tests what it does when it cannot
  decide. Key a
  guard on the observable property it tests, not a named instance (a specific model, a magic number):
  an instance constant silently excludes the next instance that should fire it — a failure the
  premise check above will not catch. Then run it before it is reviewed: a new guard is prototyped on
  its live surface with a planted case that must fire and one that must not, since a guard judged as
  prose can miss a live premise. A check on a finished reply warns and logs; it does not hold
  or rewrite the reply, and no warning asks for a correction (owner ruling 2026-09-04; a hold only
  behind an owner switch).

```
You are builder (definition: .claude/agents/builder.md), lane {{LANE_ID}} of run {{RUN_ID}}.

TASK
{{The build: what it makes and what it must do. State the partition: which question THIS lane
answers, and which belong to other lanes even where files overlap. Say which kind of job it is:
one planned to fit this helper's window, or a build that manages its own memory (SKILL.md §1,
"Memory by kind of job").}}

SCOPE
- Reading list (pre-scoped): {{per slice: `page — why — ~size` (SKILL.md §2b)}}
- File whitelist (may create/edit): {{paths}}
- Link whitelist (may link to): {{pages | n/a}}
- Boundary: anything outside the whitelists is out of scope — return a proposed diff
  instead of an edit, and report off-scope findings without fixing them.
- Scratch under /tmp goes through Bash: the file tools refuse it unless the head granted
  `/tmp/{{RUN_ID}}-{{LANE_ID}}/` with `--write`.

REGISTRIES
wiki/index.md and wiki/log.md are propose-don't-write: return entries as ready-to-apply diffs.

GRANTS
- Given: {{what this helper can use, each with what it is for: the directories and files it reads, the files and folders it writes, the commands, tools, skills, MCP servers and plugins beyond its class row (WebSearch named here where it is given; where the class row would bring it and the task should not have it, the spawn's tool list leaves it out, which lane.py records as tools_withheld), the login it runs under, and the job page's lesson index (path); headless lanes: every path and command literal, as the fence will see it — no `Let X =` shorthand and no pasteable placeholder, since a fenced lane copies a shorthand into a shell variable the fence reads as an ungranted root (eight denials, 2026-09-06) | in-session: "inherited; the files are SCOPE's"}}
- Pushed: {{lesson ids or grants, each with one line on why this seat needs it | none}}
- Held by the reviewer: {{lesson ids (not shown to the builder) | none}}
- Left out on purpose: {{what is not given (a file, a page, a lesson, a tool), and why; work the helper is not to do belongs to TASK's partition or the Bounds line, not here | none}}
- Second seat: {{the reviewer that reads this build, the path of its brief, and that it judges the build by the DONE-TESTS below}}
Beyond your class's own tools, what you are given is named here and in SCOPE; what you are to do is in TASK, SCOPE and DECISIONS.

DECISIONS
{{the run decisions that bear on this task, the owner's earlier decisions on the same question, and
what sibling lanes hold; "none" is a statement, not an omission. A decision this lane needs and
cannot find here is a gap to report, never one to invent.}}
Bounds: {{the job page's Bounds (path) and the hard limits that apply to this task, each naming its source: the owner's strict mark, an approved rule, or the lead's own choice with the harm it guards against; for a helper given no network, "no network from the shell", naming the delegate skill's network class (N) and its harm: the fence refuses only named network commands and inline network programs, so a script's fetch would go unseen; where the task could send or submit, also the owner's rule "Send and submit only on my word" (CUSTOMISATION.md) | none beyond the lane core}}
Owner's comments: {{the owner's comments that bear on this task, quoted in their words with their time | none}} — each is a suggestion for your judgement, never a limit or a check.
A caution, hold, wait or gate in your report states the owner's rule or the harm it rests on, or is dropped; one in this brief names its source on the Bounds line, and one that names none is a gap you report, never one you drop.

FOLD
<!-- A review's findings come back to this builder by a resume whose brief carries these same
fields (SKILL.md §1). For a first pass, replace the body with "n/a — not a fold". -->
- Earlier report: {{literal path}}.
- Findings to fold: {{each finding, its evidence and overturn condition, quoted verbatim from the
  reviewer's report}}.
- Held files: {{literal paths and the state to continue from}}.
- Must not change: {{requirements, decisions and accepted behaviour the fold must preserve}}.

VERIFICATION
- DONE-TESTS, the same list the reviewer's brief judges this build by, word for word:
  {{each test as: what it checks · the command or check · what passing prints}}.
  Run every one before you report and give each result; a test you cannot run is listed with the
  capability that blocks it, never reported as passed.
- Checks the sandbox cannot run: {{each as command · blocked capability · the head's permitted
  execution context | none known}}. The head runs each listed check against the same candidate in
  that context; until then it stays unverified.
- Output gate: {{the assert-nonzero / expected-shape assertion for every stage of the build}} —
  report each assertion's result.
CONTROL+: {{a probe that must hit}} in {{the file that must hold it — a real path, nothing after it}}
Negative control: {{an invented string that must NOT hit / must be caught}}

{{PASTE templates/_inherited.md block}}
{{extra role conduct | —}}

REPORT
First line: `VERDICT: done` or `VERDICT: not done: <what is missing>`. Then each DONE-TEST with its
result, the suite's own result, the files with their sizes, and the gaps. The lead reads the first
line first and opens the rest only where it must.
```

