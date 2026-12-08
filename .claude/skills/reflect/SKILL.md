---
name: reflect
description: >
  Sweep the current conversation for things worth keeping — knowledge and insight, working context
  (decisions, directions, preferences), method lessons, framework defects — and propose where each
  should be recorded, then write what the owner approves, and lessons on a feature's existing experience page by the route
  this skill gives each one, by default once an independent checker failed to refute it. The test is future performance across
  ALL the owner's work (research, writing, funding, life), never framework development alone; an
  intuition the owner states counts. It reports the unrecorded essentials, ranked, and no number cuts a survivor. Use ONLY on an explicit instruction: /reflect, "capture what we learned", "reflect on
  this session", "store the lessons from this". NEVER runs automatically and never fires from
  passive context. It is a SECOND lane beside the agent's ordinary in-flight filing, which is
  unchanged: this is the owner's own trigger for what that lane missed. Preview every run and
  approve what needs it; opt-in `--yes` writes inside wiki/ within the bounds its section sets, and may correct
  aiMyth's own working records outside it. `--cross
  <transcript>` runs the same bar over ANOTHER session's transcript via a read-only reflector
  lane (cross-reflection; see its section below).
user-invocable: true
---

# reflect — capture what a session learned, on the owner's word

The agent files findings as it works. **That lane is unchanged and ungated.** This skill is the *second* lane: an explicit trigger the owner owns, for the
times the first one did not fire. It removes model-dependence from the **trigger**, not from the quality
of the harvest — a weaker model still finds less; it just no longer has to think of looking.

**The test is always future performance, across everything the owner does** — research, writing, funding,
work and life as much as framework development. A hunch about a research direction, a preference learned
from how a draft was received, a decision and the reason behind it: each can be worth more to a future
session than any number of process notes. Do not read "essential" as "technical".

## Trigger — explicit only
`/reflect`, or an imperative addressed to the agent: "capture what we learned", "reflect on this
session", "store the lessons from this". **Passive context never fires it** — not an `<editor_selection>`,
not an `@`-mention, not a line in `IDEAS.md`. If a phrase like "we should remember that" appears in
passing, surface it and ask; do not start a run.

**Non-interactive runs** (headless, scheduled) need an explicit trigger. A read-only reflector lane
proposes and never writes. An authorised head follows Step 6's modes, and `--yes` never widens a file
grant, since a flag cannot authorise a write its grants do not hold.

## Pipeline

### Step 1 — Read the register's open entries
`wiki/developments/known-issues.md`, `## Open` only. Two reasons, both intrinsic: a candidate defect must
not duplicate an entry already there, and a lesson from this session sometimes **closes** one. Surface an
entry to the owner **only when a candidate touches it** — do not print the list every run.

### Step 2 — Sweep the visible conversation, and say how far it reaches
Collect candidates of four kinds. The first two matter most often; the last is the narrowest.
- **Knowledge & insight** — something established, corrected or discovered here that the wiki does not
  hold: a correction the owner made, a finding from a probe run in the conversation, a conclusion drawn
  across pages that sits on none of them, or **a stated intuition worth testing later**.
- **Working context** — how the owner works and where they are going: a decision and its reason, a
  direction taken or abandoned, a priority, a standing preference, a constraint that will recur. Usually
  `wiki/user/`, and usually invisible to any source-driven route. It includes a text the owner approved
  in the span whose facts about them `wiki/user/` lacks: the `output` skill's Step 7 was missed, and
  its lines are the candidate.
- **Method / process lesson** — something about how to work that would change a future session.
- **Defect** — a fault in a framework surface (the schema, a skill, a script).

**The pages this session edited.** Read the wiki pages the session wrote to, as its edits name them,
for an old state left beside the newer one. Leave out `wiki/index.md`, `wiki/log.md`, and the fault
list with its closed page where it exists, and the work list with its closed page: the first two
state nothing about a subject, and their
primitives, and `check_register.py` for the fault list, guard the other two. Read a page of up to
30,000 bytes whole; of a larger page, read the sections the session edited. Stop at 300,000 bytes in
all, and name the pages not read: deep-lint's changed pool takes them by their `updated:` date (both
limits set by judgement). For each state the session replaced, search the wiki once for another page
that still states the old one. Each one found is a certain fix (the `--yes` section): the older
statement is held first, as `wiki/developments/stale-marks.md` sets, then replaced, and the change
is logged with its `Replaced` line under this reflection's entry.

**Horizon, measured every run.** Before reporting how far the visible conversation reaches, read `reference/step-2-horizon.md`, beside this file.
On `--full` (explicit request only), read the compacted-out remainder from the transcript file itself,
declaring the token cost before reading.

### Step 2b — Usage and waste (development runs only; owner-added 2026-09-05)
Runs when the session ran a development item: the visible conversation shows the owner invoking an
IDEAS todo or naming a `wiki/developments/` page as the plan of record, or a spawn record names this
session (`grep -l <sid> ~/.llm-wiki/spawn-records/run-*.jsonl`, printed with the store's file count and
a grep for another record's known session id as its §11 controls; no store or no session id → say so and
use the conversation test alone). Otherwise print `usage: n/a (not a development run — <the test that
failed>)` and skip.
- **The billed line at each boundary.** From the run's boundary records — the spawn record's
  `phase-boundary` and `decision` events and the hand-off document's trace rows (delegate skill §4) —
  list the billed line at every item or phase boundary, per session as the meter printed it
  (`fable-share.py --session <sid> --lanes auto`, §2a), then the heads' total as a shown sum of those
  session figures, and beside it the run total: the run spend the last boundary or close recorded
  (`run_spend_usd`, every head metered alone plus every lane on the record), never the heads' total
  plus the lanes, since a session figure may already hold some of them (register entry 2026-09-20
  01:09). Records with no boundary figure → meter the session once now and say the boundaries
  carried none; an `unmetered` or `unbilled` exit is quoted as printed, never read as zero or estimated.
- **One waste table, three classes:**
  `| Item | ≈ $ or idle min | Kind | Fix and
  where it lands |`, keyed on what the spend produced — **real** = its output was lost or unused (a lost
  lane, a wrong probe, a stall); **arguable** = its output was used, but a better brief, order or spec
  would have bought it cheaper; **structural** = a cost of the chosen shape (the contract prefix, a
  rewrite after a long hold). Each row names its event (Step 3 clause 1) and carries its figure with its
  derivation — a meter total or per-agent row, a lane's `lane-closed` cost, or `≈` with the arithmetic
  beside it — else `unmeasured`, never a bare number. Its fix lands in exactly one of: a phase of a named
  plan of record, a `known-issues` entry (the register's format, written with `vault-writes.py register add`
  and its required `--why-not-fixed-now`), an IDEAS todo (a proposal — nothing enters
  IDEAS.md unless the owner says "queue it", Step 8), `accepted` (a cost of the shape, or a fix
  already shipped, named), `fixed` (made by this run where the fix is certain and the run may make it:
  CLAUDE.md §12, "Act now if you can") or `handed` (a certain fix it may not make, handed by name:
  Step 7). No waste found → one row saying so and naming what was searched (the billed line's
  `rewrites` and reason tally, the trace's idle minutes and denials), since a zero-findings claim
  needs its control (§11).
- **The waste fields are read, not recalled.** Each `phase-boundary` event carries
  `idle_min`, `over_cap_reports`, `denials`, `respawn_cost_usd` and `rewrites`; list each as its own
  row with the figure the field holds and the event it came from — the field is the source, never a
  memory of the run — and where an event omits one, write `field absent` rather than `0`, since a
  missing field and a measured zero are different claims. The run's `gate` events carry the head's
  context at each item, so context per item is read off them as the delta between consecutive gates
  rather than estimated; a run with no `gate` events says so and drops that column.
- **A candidate like any other.** The table takes Step 3's bar, the 5b critique and the Step 6 preview,
  and its destination is the run's record page in `wiki/developments/` (Step 4), where it is written as
  the run's record of its waste, `--yes` included. Each fix the run may make (Step 6's duty, the `--yes`
  bounds, his approval) is made in the pass, and a certain fix it may not make is handed (Step 7). The
  rows reach the owner as his approved words of 24 October 2026 set out, kept word for word ("you" is
  the owner; the five groups are the Handback's, CUSTOMISATION.md, "Five groups"):
  > The table stays as the run's record of what was wasted and how much. What reaches you is its rows, sorted into the five groups:
  > - **Decide:** a fix that changes a plan's direction or one of your rules.
  > - **Approve:** a recommended fix that needs only your yes, such as an entry in IDEAS.md.
  > - **Your to-dos:** anything only you can do, such as an account setting.
  > - **Undo if you disagree:** certain fixes aiMyth already made, each one reversible.
  > - **Done:** blocked fixes registered with their reasons, and costs accepted as part of the design.

### Step 3 — Apply the bar, then keep only what matters
**The bar is deliberately narrow: the unrecorded essentials, not everything noticed.** A long session
generates dozens of small observations. The three clauses below keep the lessons, the Handback keeps
the owner's part to what needs him, and no number cuts a survivor.

A candidate survives only if all three hold:
1. **Evidenced** — it points at something that actually happened here: a command and its output, a
   correction, a file read, a review, **or the owner stating a judgement, hunch or preference**. The
   owner voicing an intuition *is* the event, and it is recordable — marked as a hypothesis and graded
   honestly by §4.6, not discarded for lacking proof. What fails this clause is *the agent's* own
   generality with no event behind it.
2. **Not already recorded** — check *everywhere* it could already live before proposing it: the
   destination page, `known-issues.md`, the relevant `developments/` doc, a `grep` of `wiki/` for
   the claim and, for a rule or a method, the rule files (CLAUDE.md, CUSTOMISATION.md) and the
   skill step it concerns, any place the reader cannot read named as not checked. **Open every hit.** A `grep -l` answers "does this string occur", never "is this idea
   recorded", and the filename it returns often looks unrelated to the candidate — an unopened hit
   can be the one page already carrying the candidate's entire argument, and the candidate is then
   proposed as novel. A hit that is not opened leaves the candidate *unresolved*, not clear. A content-mode search prints `[Omitted long matching line]` for a line over about 500 characters: that is a hit, so read the line by number. **Stamp each dedup probe with the time it ran:** a reflect run over a session that
   edited the vault is checking a moving surface, and a candidate can be fixed by the same run that
   raised it, and a critic can spend its budget refuting defects that no longer exist. The stamp is what lets a later reader tell a stale candidate from a
   wrong one. This is also what stops repeat runs re-proposing the same thing; there is no session
   cursor for proposals, and none can be built (the log carries no clock). Check against the files on disk, never the copy of
   `CLAUDE.md` or `CUSTOMISATION.md` injected into your context: a helper agent's injected copy is the
   head's session-start snapshot, so it can lack edits made since.
3. **Load-bearing** — one decidable question: *would a future session do the work worse without it?*
   That covers both halves — repeating a mistake, redoing work or answering wrongly, **and** missing a
   better approach, a known preference, or a direction already decided. If the honest answer is no, it
   is an observation, not a lesson. "Interesting" is not the bar; "would change what a future session
   does" is.

**Stored is not recorded.** A lesson about doing something, stored only where no reader reads it at its
moment (a notes page, a run page, a report), counts as not yet recorded and goes on to Step 4 as new.

**Missed moments.** Print the `## Experience` section of `wiki/index.md`, one line per feature with a
page, and open a page only when a candidate routes to it or a suspected case below concerns it. A
moment of a listed feature with no use note after it is a suspected miss; a use note with no such
moment is a suspected false trigger. Each is a candidate for the independent check, never a conclusion
from a keyword.

**Then rank and merge.** Order the survivors by the third test and report every one.
Where several candidates are variations of one underlying point, merge them and propose the general
form once — three symptoms of one fault are one lesson. End every survivor in the same pass: applied
where the mode admits it, registered with the reason that blocks it, or dropped with the reason it is
not worth doing, so that none rests only in a reply.

**Scope.** `--all` and instructions like "capture everything" or "don't filter" change no test: the
evidence, deduplication and load-bearing clauses stay the candidate bar whatever the flag.

**Self-conduct.** A lesson about the agent's own behaviour is a candidate only if it **names the external
mechanism that caught it** — a printed control, a failing test, an owner correction, a reviewer. An
unwitnessed self-assessment has no witness and does not survive step 3.

**Probe discipline.** A dedup grep never carries an exclusion filter — one can filter out
 the very record that makes a candidate redundant, manufacturing false novelty. And a probe's control is never
the claim under test: pair every 0-hit with a positive control that hits on the same surface (§11),
phrased in the subject's own vocabulary — a path or name as the checked text spells it, never as the
checker would spell it; a spelling mismatch must not turn a present record into a false absence.

### Step 4 — Route it
In priority order. Say which rule sent it there.

| Destination | When | Note |
|---|---|---|
| A **rule** — `CLAUDE.md`, `CUSTOMISATION.md` or a skill | The lesson generalises, **and** it can tighten or replace an existing line | Contracts and skills are the surfaces actually read. But a rule that only *adds* a line feeds the always-on ratchet: report the byte delta and prefer a tightening. In a user's copy the core is read-only (CLAUDE.md §12): a rule for it goes to a skill of the user's own (a `my-` name) or to `CUSTOMISATION.md`, and a lesson for the core becomes a suggestion (the `suggest` skill) |
| An **experience page** — `wiki/experience/<feature>.md` | A lesson about how one feature should decide next time, applied case by case | A checked `lesson` entry on an existing page, within the bound (`--yes` section). No page yet: one Approve line carrying the page and its pointer together, never a page alone (Step 7). An `owner` entry changes under CLAUDE.md §12, never here. In a user's copy the pointer goes in a skill of the user's own or `CUSTOMISATION.md`, since the core is read-only |
| A **wiki page** (`concepts/`, `entities/`, `tools/`, `models/`, `benchmarks/`, `user/`) | Domain or research knowledge | New page or an addition to an existing one. `user/` is the owner's to curate — propose, never auto-write, except a record of his own words on an existing page, which it keeps current, where the `--yes` bounds admit records |
| A **`notes-*` synthesis** | A reusable procedure or a cross-page conclusion | `type: synthesis`, kebab-case, `notes-` prefix, `## Sources Used`, and `sources:` in frontmatter |
| `known-issues.md` | A framework defect that a named reason blocks from being fixed now (CLAUDE.md §12: fix it now if you can) | The register's own entry format |
| The run's record page in `developments/` | The Step 2b usage-and-waste table of a development run | An append to the page holding the run's trace or design; written as the run's waste record, including under `--yes` |
| **Discard** | Fails the bar, or is already recorded | Report it as discarded and why — a silent drop reads as "nothing found" |

**Reaches.** Each lesson about doing something names the reader and step that read its destination at
its moment. If none reads it then, route it again. Knowledge and working-context candidates keep their
own routing tests and show `not a doing lesson`.

**Replacements and contradictions.** A candidate that gives a newer state of something a page states
(the owner's own world or decisions, a measurement taken again) replaces the older statement under
CLAUDE.md §6, once the older text is held as `wiki/developments/stale-marks.md` sets, and the
preview shows the old and the new side by side. A candidate that disagrees with a sourced claim,
with neither replacing the other, opens a `## Conflicts / Open Questions` block keeping both
statements (CLAUDE.md §4.4), and the preview says so.

**Sources.** A conversation here almost always rests on wiki pages, so cite them: `## Sources Used` plus
`sources:` in frontmatter. Where a finding is genuinely original with nothing prior to cite, that is a
legitimate page — say so plainly and let §4.6 grade it.

### Step 5 — Grade and attribute
**No confidence rule of its own.** Apply CLAUDE.md §4.6 (the slice: the schema slice's section 4.6,
explained in `contract/confidence-rubric.md` where present) to the evidence and to how the speaker knows
it, never to the speaker's standing in the session: the owner's own work is `high` by default and drops
if they state uncertainty; an inference that follows directly from an `authoritative` page carries that
page's support within its own page's cap (compiled and agent-derived pages never above `high`); an
extrapolation beyond the evidence is `very-low`. Record **provenance** in the page — what the claim rests
on — so a later reader can tell.

### Step 5b — Independent critique (default-on)
Before the preview, brief a subagent to **refute** the candidate table: per candidate — is the evidence
a real event in the recorded span, is it genuinely unrecorded (re-run the Step 3 destination checks),
is it load-bearing, and does a self-conduct item name a true external witness? For each lesson about
doing something, test Reaches and that a proposed pointer precedes its decision. For a repeat, say
whether the page was not read, read and not followed, or the evidence is insufficient. For a suspected
miss or false trigger, return not read, read with its note missing, no moment, or unresolved with the
missing evidence. Quote the deciding evidence. A refuted candidate
moves to "seen, not proposed" with the refutation as its reason; an arguable refutation stays proposed
with the objection attached. **A refuted candidate's defensible residue is a NEW candidate**: it
re-enters at Step 3 and waits for the Step 6 preview like any other — never a direct write, however
broad the standing go (№103 session,
recorded 2026-08-28). This is the bounded per-run witness self-reflection lacks (the
cross-session form is `## Cross-reflection` below). `--no-critic` skips it and the preview says "critic: skipped"; where the
harness offers no subagent mechanism, say "critic: unavailable". **The critic filters proposals; it
never approves writes.** The head judges a checked lesson within the bound; everything else still
terminates at the owner. A skipped or unavailable critic, an unanswered experience question or an
arguable refutation holds the lesson for the owner's yes, so that no unchecked entry steers a later
decision, and the text written is the text the checker read.

### Step 6 — Preview, and get approval for what needs it
One table, always, before any write:

```
Reflect — visible from turn N ("<first few words>"); earlier turns may have been compacted.
| # | Candidate | Evidence | Reaches | → Destination | Tier | Edit |
Seen, not proposed (3): <one line each, with its reason>
Discarded: 2 (already recorded ×1, no event behind it ×1)
Proposed rules: 1 · always-on cost +180 bytes
```

`Reaches` names a lesson's reader and step, or says `not a doing lesson`. An experience lesson the bound
admits reads `N approve — <reason>; applied under the experience bound`.

**The preview leads with the head's recommendation** (owner instruction 2026-09-06): one line per
item — approve · strike · defer, each with its concise reason — printed before the approval
question, so the owner can accept in a word; the recommendation is the head's, never the critic's,
and it changes nothing about who approves. **The line is style-invariant** (owner ruling 2026-09-07:
a style chooses the form of an obligation, never its presence): under `brief` and `shortest` it
gives a concise reason per item (`1 approve — repeat`, `2 strike — already recorded`), never to a
bare verdict in a column and never absent; a style's `Test:` bounds content, never an obligation's
presence (CUSTOMISATION `## Output styles`). The Stop-hook check that logs its absence, warn-only,
is recorded on the per-reply contract enforcement page (`reflect-preview`).
The owner approves per item ("1 and 3", "all but 2"). **Nothing is written without approval**, except
under `--yes` below and the experience bound. One exception is a duty, not a licence: a defect the run itself finds is handled
under CLAUDE.md §12 with the pass whatever else is approved — fixed where the fix is certain, inside
`wiki/` and outside the `--yes` section's never-list, else handed by name (Step 7), else registered
with the reason that blocks it — and listed in the preview as `fix (§12)`, `hand (§12)` or
`register (§12)` so the owner can strike it (owner-approved, cross-reflection XR-2, written 2026-09-05
20:27 BST; fix before register under CLAUDE.md §12, "Act now if you can").

**Experience pages.** A lesson changes by aiMyth's judgement once a reflection found it and its
independent checker failed to refute it, or at a session's close by the route Cross-reflection gives it, so the head applies it within the experience bound (`--yes`
section) and lists it under Undo if you disagree, with its evidence and exact reverse edit. A lesson the
head is unsure of goes under Decide instead. What each mode admits:

| Mode | Automatic experience writes | The rest |
|---|---|---|
| Attended `/reflect`, with its critic | Checked lessons, within the bound | Preview and approval as above |
| An attended session's own cross-reflection with `--yes`, or its eligible successor | Checked lessons, within the bound | The reflector proposes; the head re-verifies and writes |
| A close that a helper session runs over another session's transcript, or the own close of a session that runs without the owner and is no hands-off run (a hands-off close keeps the two rows below) | None | The `--yes` section's records, certain fixes, register lines and corrections of working records are written at once and listed under Undo if you disagree. Knowledge, lessons (the experience bound included) and any change to how the agent works wait under Approve, each with its exact edit. The close's independent reviewer sorts each proposed write into one of the two groups in its table before anything is written, a write it has not sorted waits, and the close's report gives each write the group the reviewer gave it and names the reviewer's report (owner ruling 19 November 2026; the sorting seat is the reviewer since the closing order of 20 November 2026, which keeps a separate checker only for a lesson that would be written without the owner's yes) |
| A hands-off close with `--yes` | Checked lessons, within the bound | Its other writes stay inside the `--yes` bounds beside it (delegate skill §5); checked lessons are listed in the morning report under Undo if you disagree, what the bound excludes waits there under Approve with its exact edit, and a hands-off close records a waiting lesson there, not in the register |
| A hands-off close without `--yes` | None | The whole table goes to the morning report, each lesson under Approve with its exact edit, and a waiting lesson is recorded there, not in the register |
| Any other run, such as another session's cross run that is no close of the kinds above, a read-only reflector lane, a headless head without `--yes`, or a run with `--no-critic` | None | Findings and exact proposals, which prevents applying a lesson without its required authority or check |

The register duty above also takes a lesson that must wait (a new page's yes, his decision, a missing
grant or input): one entry per feature, in the same pass, listed as `register (§12)`, so nothing rests
only in a reply (widened to waiting lessons on 7 November 2026, provisional).

### Step 7 — Write, log, report
- Write the approved items, what Step 6's modes admit and, under `--yes`, what its bounds admit, reading each write back. Every new page gets `## Related` and an `index.md` entry (§4.4, §5).
- **Log by what changed, never by which command ran**: `synthesis` for knowledge written into the wiki,
  `framework` for a contract or `developments/` change, nothing for a register append (§12 exempts it).
  A run that changes nothing logs nothing.
- **A new experience page, approved with its pointer.** Create both in one pass, from
  `.claude/skills/reflect/experience-page-template.md`, filling its placeholders and keeping its fixed
  words. The pointer is one sentence at the deciding step, under its Markdown heading, inside a
  vault-local block in a shipped file: `**Experience:** before <the decision>, and before changing how
  it is made, read `wiki/experience/<feature>.md` whole.` Where no step reliably runs at the moment,
  it is one always-on line in `CUSTOMISATION.md`, under CLAUDE.md §12's central rule. Judge `confidence:` and stamp `audited:`; keep
  `sources:` and `## Sources Used` to the first entry's evidence; start `Measures` with `reach changed`,
  `entry added`, `uses 0 and repeats 0 since` the creation date and `last label E1`, the probe reading
  `not yet run` until it runs; add the page's line under `## Experience` in `index.md`, naming its
  moment, since a reflection routes by that line; log the pair as `framework`. A reflection's automatic
  bound creates neither a page nor a pointer.
- **Experience writes.** One anchored edit inside `## Rules`, by the bound. Re-judge `confidence:`, stamp
  `audited:`, and keep `sources:` and `## Sources Used` to the evidence the remaining entries cite. An
  addition moves `entry added` and `last label`, and a label is never reused. A new lesson's bracket gives, after its date, the model that learnt it and the kind of evidence behind it (a fault aiMyth made, the owner's request, others' practice, or it worked in use), in the template's order; an older entry without them reads as `model not recorded`. A reworded entry's bracket states the ground of the rule as it now stands, and is never extended with how the entry changed. A retirement removes the entry once its text is held, as `wiki/developments/stale-marks.md` sets; the log entry names the lesson in a few words, its date and the reason. Log a lesson change as
  `synthesis`. An `owner` change is outside this step: its exact text goes to him (CLAUDE.md §12).
- **A new lesson's kind.** A new lesson goes where its moment is, as before: inside `## Rules`, under the group for its moment, or under `## Rules` itself on a page with no groups. The page sends its reader to the group for the step at hand, and the programs that read a lessons page find entries only inside `## Rules`. Before the write, name the lesson's kind: a rule, a procedure, a fact or a standing description (CLAUDE.md §4, Kinds). Where that is the kind of the heading it goes under (the kind on the heading's `Kinds:` line or, with no line, the page's first guess, rule), nothing more is written. Where it differs, the lesson is named by its label on that heading's kind line, the first line under the heading, in the one form: `Kinds: rule; E9 procedure`, or `; E9 procedure` added to a line already there. An approved preview writes that line with the entry; the automatic bound edits nothing but the entry, so there the report names the line and a later pass allowed to write kind lines writes it. The kind is the agent's reading of the lesson and never changes how the entry binds, which its label (`owner` or `lesson`) decides.
- **Repeats and uses.** A repeat the checker confirms adds one to `repeats` on the `Measures` line in the
  same pass, as a records-only edit, which changes no claim and stamps neither `confidence:` nor
  `audited:`. Uses are counted monthly by deep-lint (Step 4a), never here.
- Report what was written, where, at what tier, and what was discarded. Under `--yes` the report lists
  every write on its own line (path, anchor, class — record, fix, knowledge, register or correction — its
  evidence, clock time, and for an in-place repair or update the text it replaced) so the owner can strike
  any one; each item held for his yes with its exact proposed wording; and each handed fix with its taker,
  as pending.
- **Every write carries its clock time** (owner instruction 2026-09-05): beside the date, the local time of the
  write and the run or lane id — on a register entry's `Where observed` line, in a rule addition's dated note,
  in an appended block's heading, in a dated owner note's recording line (apart from the date of his words,
  CLAUDE.md §4.7), in the log entry of a change that keeps a page current, which leaves no dated
  note on the page — so a parallel session's
  earlier fix or later edit can be ordered against it;
  an agent that finds the item already fixed reads the two stamps and keeps the later state.
- **A certain fix this run may not make** (it lies outside `wiki/` and is no correction the `--yes`
  section admits, or would oblige such a change) **is handed by name**: to the session itself once the
  run ends, where its own rules let it make the fix now (CLAUDE.md §12), else to its successor or the
  next run, written into the hand-off the taker reads before any work with its target, the check that proves it and why this run could not make it. The
  report lists it as handed, never as done. Where it has an open register entry, the entry records the
  taking run and that run's gate state, clock-stamped; if that gate later refuses, or the taker cannot
  make the fix, the entry reverts to open with the refusal dated, or the taker registers it with its
  named reason, so a claimed-but-gated fix never reads as done (cross-reflection XR-2, written
  2026-09-05 20:27 BST; handing by name, the agent's step under the owner's reflection rule of 23
  October 2026).

### Step 8 — Recommend, don't queue (owner-added 2026-08-27)
Close the report with next-action recommendations derived ONLY from what this run shipped, corrected or
left undecided — an open decision surfaced, a stale premise fixed, a watch worth setting. A short ranked
list: action · whose decision it is · when it becomes urgent. Where a written page ships, mirror it as a
`## Next` section **worded as recommendations with their reasons** — findings, never instructions to
future agents (§2.2 discipline applies to pages as to reports). Nothing self-executes; nothing enters
IDEAS.md unless the owner says "queue it" (normal IDEAS rules then apply). A run with nothing genuinely
open recommends nothing — no forced next.

## Cross-reflection (`--cross`) — one agent reflects on another's session

**Trigger, explicit only:** `/reflect --cross <transcript-path | session-id>`, or the owner accepting
a workflow-end proposal (the delegate skill §5 owns that policy: the head may propose once, cost
declared first, never auto-run; the run's log entry records whether one was proposed — `proposed`
or `not eligible`, 2026-08-30 — an accepted proposal being traced by the cross run's own entry). **Target:** a finished session's transcript, or the current
session's transcript as of spawn — the live-write race is declared in the report; for the current
session (a self-cross run) the head freezes a `/tmp` copy of the transcript, from the session's verified project path and never the first match across project folders, and grants the copy
alone, because the live file keeps growing while the lane reads it. The timing of the frozen
copy and any follow-up reflection follows CUSTOMISATION.md's closing rule in
"Session hand-off after a queue item". A close carries one closing review, run where the session carried a ruling of the owner's or an event and by default not otherwise; its report opens with a count of the lessons kept, and a follow-up reflection reads only the owner's turns after the review's copy. The close's follow-up check lists the owner turns with
`handsoff.py extract-transcript --session <id>`, once for each session the close covers; its extraction
reads both carriers, typed user records and `queued_command` attachments. It also reads the relayed messages the extraction lists apart from the owner's turns, each under its sender or "(no sender named)": a relay is its sender's message, never the owner's words, and is neither counted nor quoted as an owner turn.

**Mechanism.** The head agent spawns a READ-ONLY reflector lane (delegate skill,
`templates/brief-reflector.md`) that applies Steps 1–5, except 2b (head-only), to the target transcript. The lane extracts
the transcript's human turns and assistant prose (tool-result records excluded) to /tmp and reads
that extraction in full, reporting "read k of N turns"; a message the transcript program lists as a relay (`handsoff.py extract-transcript`) is its sender's, never a human turn of the owner's. **Horizon control** (replaces Step 2's
nonce, which only proves one's *own* session): target file exists and is non-zero; human-turn count
verified against the extraction; coverage declared, never claimed complete.

**Witness ruling.** Proposer ≠ behaving agent, so a transcript-grounded observation (file + line)
IS the external witness Step 3's self-conduct rule demands — cross mode is where unwitnessed
conduct faults become recordable.

**Scope v1:** the head transcript only; lane-internal events appear only as the lane reports
embedded in it. **Output:** findings, never writes — the FULL named candidate table including every
discard with the page that killed it (an aggregate count hides the dedup evidence). Step 5b is not
re-run on cross output — duplicative cost, since the fix that follows the review widens instead (owner, 20 November 2026: an independent review, then a fixer).
At a session's close the head that runs the close is the fixer: it applies each accepted item and checks it against the record as it writes, by a fresh dedup probe AND a re-read of the cited transcript span, under CUSTOMISATION.md's Transcripts rule, and lists both before the write. A lesson that would be written without the owner's yes (the experience bound) takes one of three routes, and the head names its pick with its reason. By default a separate read-only checking helper, independent of the reflection, reads it first: it quotes each span's deciding line and answers Step 5b's experience questions, and a lesson it has not answered is not applied. A lesson that only repeats what a record states word for word is written without that helper. A lesson that touches a guard on the owner's consent goes to the owner instead, whichever of the other two it would fit (owner, 28 November 2026). Until 20 November 2026 the helper read every reflection that proposed a write (owner ruling 2026-11-13); it returns to that reach once a write the fixer made is found wrong where a separate check would have caught it, one case being enough, as the closing reflection's row of `wiki/developments/check-lifecycle.md` records. A cross run with `--yes` that is no session's close keeps that helper wherever the reflection proposes a write (owner ruling 2026-11-13; a reflection that proposes none takes no such helper, and that lapse returns once such a reflection is found to have missed a fault or a lesson, one case being enough). A correction to an existing line is
logged as its own synthesis entry. Owner approval stays line-by-line for what needs it;
the head writes approved items and what the experience bound admits under Step 7, each write clock-stamped. **`--yes` never applies to cross runs.** **Qualified 2026-09-06 (owner ruling):** it does apply to the hands-off boundary form, where a reflector lane reads the head's OWN session at the head's request — the lane proposes, the head re-verifies each proposal (dedup, evidence) and writes only within the `--yes` bounds (design D36). **Qualified 2026-10-01 (owner ruling), with its reach settled on 10 October 2026 (a provisional choice under the owner's rule on provisional choices):** an attended session's own cross-reflection may run with `--yes` under the same bounds, and so may that cross-reflection when the session's successor runs it over the session's transcript (for example because the session's context was full); the head re-verifies each proposal as above, and every write it makes is listed in its report so the owner can strike any one (owner ruling 23 October 2026, as the agent read it). **Qualified 2026-11-19 (owner ruling):** two more close forms write under `--yes`, within narrower bounds: a close that a helper session runs over another session's transcript, and the own close of a session that runs without the owner and is no hands-off run. Step 6's table sets what they write at once and what waits. The close's independent reviewer, the reflector, sorts each proposed write for them in its table, and its brief asks for it in these words: "For each proposed write, say which it is: a record of the owner's words or decisions, a certain fix, a register line, a correction of a working record, or anything else, which waits for the owner."

**Hands-off boundaries (2026-09-05, hands-off design D36; `--yes` admitted for this form by owner
ruling 2026-09-06).** A hands-off run reflects once, at its close (owner ruling 2026-09-19), and the
head does not run this skill's sweep in its own context. It builds the lane's inputs with
`handsoff.py reflect-inputs --run R --session SID
--out DIR` (a directory outside the store): the extraction of its own transcript (the human turns and
the assistant prose, a count file beside them), Step 2b's table rendered from the run record alone
(every figure read from a field, none recalled, so Step 2b's head-only rule is satisfied by the
primitive rather than by the head's memory), and a filtered copy of the record. It then spawns a
reflector lane (headless, `lane.py`, fenced
Bash, the routing's model) granted DIR alone beside the wiki and this skill, and it receives the full
named candidate table including every discard. Before applying any item the head re-verifies it
exactly as this section prescribes: the dedup checks and a re-read of the cited transcript span. With
`--yes` the head then writes the items that pass, inside the `--yes` bounds below and nowhere else
(their classes inside `wiki/`, the experience bound's lesson edits, plus the corrections of aiMyth's own
working records the bounds name), logging each write by Step 7's rule; the run's morning report lists
every write so the owner can strike any one, names each certain fix the bounds leave to another session
as handed (Step 7), and carries every item the bounds exclude, and every item that fails
re-verification, with the full named table for the owner's line-by-line approval. With `--yes` the experience bound applies to this form as Step 6's table sets it: checked lessons are applied and listed in the morning report under Undo if you disagree; what the bound excludes goes to the morning
report under Approve, each with its exact edit, for the session that walks it to apply on his yes.
Without `--yes` the head applies nothing and the whole table goes to the
morning report. An ineligible cross run has no automatic experience grant, which prevents applying
another session's lessons without its required authority. Any cross run over another session's transcript that is none of the forms above stays outside `--yes` whatever the run.

## `--yes` — opt-in auto-approval (off by default)
Set per run (`/reflect --yes`) or as a standing owner setting. It means **writing without waiting, never
writing without telling**: the step 6 table and the step 7 report still appear, and the report lists
every write so the owner can strike any one.

Bounded **by path, then by class, and on experience pages by label and field** (the agent's bounds; the
records, fixes and register classes carry the owner's reflection rule of 23 October 2026, as the agent
read it): inside `wiki/` only these classes, and outside it only the corrections below, each write
listed with the evidence that admitted it. It may write:
- **Records of the owner's own words and decisions, at once, wherever they belong.** A record missing
  from the page or register entry that waits for it is written in this run, `wiki/developments/` pages
  and `known-issues.md` included: a dated owner note (CLAUDE.md §4.7), the decision itself written
  into the text it changes, or an open entry's one status.
  His words are recorded as CLAUDE.md §4.7 sets, and a reading of them is a named, dated reading,
  never his ruling (CLAUDE.md §1, "Recording the owner"). Every page that states a current state,
  including an existing `wiki/user/` page, is kept current by judgement, not only appended to (the
  owner's answer of 24 October 2026, as the agent read it): text his later words overtake, judged as
  §4.7's "Later words" sets, is brought up to date, replaced, the older text held first as
  `wiki/developments/stale-marks.md` sets, and the text built on his notes cites the note it rests
  on, as §4.7 asks; a note his later words replace is merged under the note that stands, any
  quotation in it unaltered. The log and decisions files keep their history, and the issue register keeps
  one status per open entry. Where no page waits, Step 4
  routes the record. Step 2b's waste table is also written as the run's record of its waste.
- **Certain fixes inside `wiki/`**, made rather than registered (CLAUDE.md §12, "Act now if you can;
  park only with a reason"): a fix whose target is resolved and whose effect is checked, such as a
  replaced state brought up to date, held and logged as `wiki/developments/stale-marks.md` sets
  (§6), a broken link, path, index
  line or frontmatter value repaired, or a register entry closed on its fix. A fix that rests on a guess
  stays a finding; a certain fix these bounds leave out is handed by name (Step 7).
- **Knowledge**: new pages in `wiki/concepts/`, `wiki/entities/`, `wiki/tools/`, `wiki/models/`,
  `wiki/benchmarks/`, `wiki/syntheses/`; **appends** to an existing wiki page outside `wiki/user/`,
  `wiki/developments/` and `wiki/experience/`, or to `index.md`.
- **The register, through its writer only** (`vault-writes.py register add`, `annotate`, `close`): a new
  entry only for what a named reason blocks, its `--why-not-fixed-now` naming that reason; a status line
  on an open entry for the owner's decision on it or for a fix handed.
- **Corrections outside the wiki**:
  **correct** aiMyth's own working records outside the wiki (a hand-off, a run's stage or status file)
  where a checked finding shows them wrong, each correction listed in the report for the owner to undo.
- **The experience bound** (in the modes of Step 6): on an existing page in `wiki/experience/`,
  add, reword or retire a `lesson` entry by one anchored edit inside `## Rules`, once the independent
  check failed to refute it or, at a session's close, by the route Cross-reflection gives the lesson, with Step 7's duties and records, and nothing else on the page. No automatic
  write creates a page or a pointer, edits an `owner` entry, changes the fixed preamble, removes a section
  or retires a page's last entry, which goes to the owner as the page's joint retirement with its
  pointer. A contradiction takes CLAUDE.md §4.4's block through his word, never this bound.

**Witness.** An own-session run writes the records, fixes and register classes only when its Step 5b
critic ran; under `--no-critic` or "critic: unavailable" it holds them for his yes (the agent's bound; a
cross run keeps its own re-verification).

**Precedence.** Step 6's duty takes precedence over the holds above: a defect the run itself finds is
fixed, handed or registered with the pass as Step 6 says, whether or not the run is a closing one and
whether or not its critic ran. The holds bind only what the records, fixes and register classes add
beyond that duty: every record of his words and decisions, and each fix or register line the duty
does not make.

It never writes, whatever the class:
- **Rule text or a design's direction**: `CLAUDE.md`, `CUSTOMISATION.md` and its definitions file, a
  skill line that states the owner's ruling, a wiki passage those files name as a rule's home (the
  experience bound's `lesson` entries apart); a design's approach,
  scope, requirements or plan, or an open choice his words do not settle (recording his decision is not
  revising the design). Each goes to the report with its exact wording, for his yes.
- **`wiki/user/` beyond the records class**: no fix, knowledge append or new page, and no change but
  keeping a page current with his own words; a certain fix there goes to the report.
- **A deletion**: no file, page, section, dated record or quotation of the owner is removed or moved (a
  register close moves its entry only within the register, and an experience retirement removes only
  its `lesson` entry, its text held as `wiki/developments/stale-marks.md` sets); a repair replaces
  only the faulty token, and a page kept
  current only the text his later words overtake, its old text held as
  `wiki/developments/stale-marks.md` sets and named in the report; a replaced state held so is no
  deletion.
- **Outside `wiki/`, beyond the corrections above** (`.claude/**`, `MANUAL.md` and `README.md` included). A
  wiki write that would oblige a change outside it, such as a page whose maintained derivative in
  `output/` must follow (CLAUDE.md §2), is handed by name with that change, never split. The session's own
  surfaces (its report, its hand-off, a line passed to a live run through that run's decisions file) are
  the session's writes under its own rules, never `--yes` writes.
- **A file a live run or another live session owns**: the item is passed to that run or session by
  name, or waits with that ownership as its named reason.
- **A rewrite** of an existing page's other text: beyond the records, fixes and experience bound above,
  appends only.

Every write is logged by what changed (Step 7; a register line is exempt from `log.md` and carries its
own stamp), clock-stamped, and listed in the report, so it is always traceable.

> **One stated judgement call.** `wiki/syntheses/` also carries `query` Step 5's ask. The owner's standing
> opt-in *is* the consent that ask exists to collect, given in advance, and it binds **only reflect's own
> writes** — `query` keeps asking when `query` runs. This is stated here in plain sight rather than
> applied silently.

## Hard constraints
- **Explicit trigger only.** Never automatic; passive context never fires it.
- **Never claim a complete sweep.** Only a bounded one, with the boundary named.
- **Never invent a lesson.** Every candidate carries the event it came from.
- **The bar stays narrow.** The unrecorded essentials only, every survivor reported; no instruction
  widens the bar itself.
- **The in-flight lane is not weakened.** This is not a place to defer to: if something is worth filing
  while working, file it then, exactly as now.
- **Approval terminates at the owner.** A subagent may propose; it may never approve. A `lesson` needs
  the independent check, or at a session's close the route Cross-reflection gives it, and the head's judgement within the experience bound; an `owner` entry changes
  only under CLAUDE.md §12, which protects his rule text from an automatic rewrite. Under `--yes` the
  owner's standing opt-in is that approval, given in advance and only for what the bounds admit; rule
  text and a design's direction always wait for his yes on their exact wording.
- **Records at once, certain fixes now, the register last** (owner ruling 23 October 2026, as the agent
  read it). Wherever the `--yes` bounds admit records, fixes and register lines, a record of the owner's
  own words or decisions is written in the run, a certain fix is made inside `wiki/` or handed by name,
  the register takes only what a named reason blocks, and every write is listed so he can strike any
  one. The agent's bounds hold in every `--yes` run: outside `wiki/` it writes only the corrections of
  aiMyth's own working records its section names, and no file, page, section, dated record or
  quotation of his is deleted, a replaced state held as `wiki/developments/stale-marks.md` sets
  apart.
- Write in British/UK English.

