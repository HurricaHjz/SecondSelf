---
name: workflow-design
description: >
  Design the workflow for a job before it starts, and agree it with the owner in a few lines. For
  the lead only: the session that talks to the owner, or the one that prepares or leads a run for
  them. A helper working from a brief never uses it. Use before any task that involves the owner
  and has more than one phase, or that needs them more than once along the way (a question, a
  choice, an approval, a look at a draft): a paper or a section, a talk, a deck, a film, a funding
  answer, an experiment plan, a framework change, a discussion in stages, a hands-off run of
  several items. Use it too when the owner asks how a job should be run, and when either side
  wants to change a workflow already agreed. From the job as described it proposes the smallest
  workflow that does the job and keeps the owner's rules for that kind of job (its phases, the
  moves in each phase: align, work, review, judge, and who sits in each) and says what every
  further phase, move, seat, record or gate buys. A one-phase task with one call on the owner (a small
  fix, a lookup, a single answer) needs no workflow: do it directly.
---

# Workflow design

From a described job, design the smallest workflow that does it within the owner's rules for that kind of job, agree it with the owner in a few lines, then follow it. This skill is for the lead, the session that talks to the owner or leads a run for them. A helper working from a brief stops reading here: its brief sets its work, and it has no owner to agree with. You, the lead, design it yourself, in your own context: you hold what the job needs, and a separate designer would have to rebuild that from a summary. This skill runs nothing and guards nothing. Helper seats run through the delegate skill, and every rule named here keeps its own home.

## 1 · First: does this job need a workflow?

Count two things. A **phase** is a named stretch of an item (one job with its own result) that ends on one judgement. A **call on the owner** is a point after their request where the work stops for them: a question, a choice, an approval, a look. Moves with the owner in them that follow one another, with no work or review between, are one call, and a looped move is one call.

- **One phase and at most one call:** no workflow. Say so in one clause ("one phase, one call on you, so no workflow") and do the task. Nothing below applies.
- **More than one phase, or more than one call:** design it (§3) and agree it (§4) before the first move.
- **A hands-off run:** design it the same way. Its pre-flight is the agreement (§5).

Count the job as it stands under the owner's rules for its kind (§3, step 2): such a rule can add a judgement or a call that the request does not name.

The owner's rule that sends tasks here sets the same test (CUSTOMISATION.md, "Workflows for tasks with me"). Where the two differ, that rule governs.

## 2 · The grammar

This is the owner's grammar (26 November 2026, with the item level and the terms item, phase and move they agreed on 30 November 2026). The marks this skill adds for writing a workflow down are notation on top of it and no part of it: whose judge it is, a seat in brackets, a procedure's name in place of a chain, and the words that say what ends a loop or takes an optional part.

- A **workflow** lists one or more **items**. An item is one job with its own result.
- Each item is a series of **phases**. A phase is a named stretch of its item: it has one purpose and ends on a judge.
- A phase is a chain of **moves**, and each move is one of four kinds:
  - **align**: settle with the owner what is wanted and what done means. Talk is its usual form.
  - **work**: make it. Every kind of making counts: writing, coding, designing, compiling, planning, searching.
  - **review**: examine what was made and return findings, changing nothing.
  - **judge**: decide on the result: the next round, or move on.
- Moves come in any order and may repeat. `[move]` is optional, taken on the condition its line names. `move×n` and `( … )×n` are loops: the part repeats, once per round or once per item of a list, and its line says what ends it.
- Any move may hold more than one seat.

Write one line per phase, the moves joined by `–`:

```
1 Results    align×n – review – judge(you)
2 Direction  (align – [work] – [review])×n – judge(you)
3 Build      align – (work – review – judge(you))×n
```

A kind of work shows only the moves it needs. In a talk the aligning is the work, so the phase is align in rounds. A clear, reversible job is `work – judge`.

The notation lets a plan fit on a line and lets progress be named. It is not a way of talking: in conversation, name a phase when it opens or closes and leave the moves unsaid.

## 3 · Design the smallest workflow that does the job and keeps the owner's rules

1. **Read the job.** What must exist at the end, and for whom; what done means; which acts are hard to undo; what the records already settle. A decision on record is the owner's answer: design from it, and ask nothing it answers.
2. **Find the rules that bind this kind of job, before any shape is proposed.** They live in three places, and this skill restates none of them. `wiki/index.md` lists the experience pages under `## Experience`, each with the moment it is read: read whole, now, every page whose moment this job reaches in any phase, because the workflow has to carry what that page fixes. The later reads the page asks for still stand. CUSTOMISATION.md holds the owner's rules for kinds of job (a deck or a film, an application, a text others will read, an email, an experiment and a hands-off run are among them): take each one that names this job's kind, and any other standing rule that does. CLAUDE.md, always loaded, holds the rest, for example the independent critic review a framework-changing plan takes before the owner's gate (section 12): take each one that names this job's kind. Whatever those rules fix, be it a judgement of the owner's before a move, a review or rounds of them, a read, or a whole procedure, is part of the workflow from the start. Write each such part as that rule's part, under the rule's name, and never among the lettered parts a smaller workflow could leave out. Where a rule or a page names a procedure of its own, the phase is written as that procedure's name (step 6).
3. **Start from the smallest shape that keeps those rules:** the parts they fix and, beyond them, one phase, `align – work – judge`, every seat yours, the owner in the align and in the judge. Leave out the align where the request already says what is wanted.
4. **Add a further part only for a reason of this job,** and write beside each part what it buys:
   - **A phase,** where a judgement must land before later work can start, because that work depends on the answer or would be redone if the answer went the other way. Phases come from where judgements fall, not from kinds of activity: "research", "planning" and "checking" are not phases by themselves.
   - **A review,** by the level of the work it reads: simple, reviewed or looped, named with one clause of reason (delegate skill §1, "Three levels of work", which also sets how many reviewers). In the chain, simple work has no review move, reviewed work has one, and looped work is work and review in a loop. Each review move names its level; a work move with no review names "simple" and why. A review that a rule fixes (step 2) names its level too, with that rule as its reason.
   - **A loop,** where the level is looped or the aligning takes rounds. Its line says what its judge looks for. When rounds go on, hold or stop is the owner's rule (CUSTOMISATION.md, "Rounds are judged by progress, not counted"), so the workflow sets no round count.
   - **A seat beyond yourself,** only under the instrument rule (delegate skill §1). Its line carries three things: its reason by that rule's letter, (a) independence that a rule or a contract requires, (b) breadth, (c) isolation or (d) length; its input, as the files it must read with their size measured; and what the split buys over giving the job to its neighbour, which is the seat before or after it, or you.
   - **A further call on the owner,** beyond the align and the judge that closes the job, where the choice at that point is theirs and still open, as "Act, ask or hold" (CUSTOMISATION.md) defines it. Say what the wait buys the way "Decisions are asked in one pattern" (CUSTOMISATION.md) asks of any hold. Every other judge is yours, within their rules, and they read its result in the Handback.
   - **A record,** where a named reader will read it at a named moment: the next phase, a helper's brief, a successor session, the closing reflection, the owner. What another rule already requires, such as a spawn record or a Handback, is neither added nor dropped here.
5. **Take each part you added out again, one at a time.** If you cannot say what would go wrong on this job without it, it stays out. A clause that would fit any job ("for quality", "to be safe") buys nothing: name the miss it would catch, the time it saves or the rule that asks for it. A part that a rule fixes is not put to this test: it leaves the workflow only on the owner's word (§6).
6. **Where a rule, a page or a skill already sets a phase's procedure,** write that phase as the procedure's name. Its phases, moves, seats, reviews and entry conditions stand as it sets them.
7. **Where the job holds a big act** (an external submission, a hands-off launch, a framework plan, anything else hard to undo), run the alignment check before the first move and put its outcome in the agreement: read [alignment-check.md](alignment-check.md). Other jobs have none.
8. **Where the workflow has helper seats, price it** seat by seat from the class figures (delegate skill §2a, "A plan is priced from the figures").

Read [seats.md](seats.md) when the draft holds a helper seat. Read [examples.md](examples.md) when you have no shape yet for this kind of job.

## 4 · Agree it

Put the workflow to the owner before the first move, as a table and short formatted lines they can accept in one word, and wait for that word. Their go agrees the workflow and nothing else. A yes that one of their rules keeps for a later moment (an approval, a go on a run, a send) stays a call in the chain and is asked at that moment.

The reply shows the agreement rendered, in the form below: the phases as a table, then one short line for each point, opening with its label in bold. It never reaches the owner as a block of raw text or inside a code fence (owner, 29 November 2026; aiMyth's wording). The words in italics are slots to fill, and the filled agreement carries no italics.

**Workflow: *job*** · *p* phases · *c* calls on you · *h* helper seats, ≈ *price*

| Phase | What happens | Who judges its end | It ends when |
|---|---|---|---|
| 1 *Phase* | *its moves in plain words, or a procedure's name* | *You, or Me* | *what ends it* |
| 2 *Phase* | *its moves in plain words, or a procedure's name* | *You, or Me* | *what ends it* |

- **It stops for you:** *each call on them, in a few words*.
- **Your rules for *the kind of job* already fix:**
  - *part* — *the rule or the page, by name*
- **Beyond that, each for what it buys:**
  - **a** · *part* — *what it buys*
  - **b** · review, *level*: *why this level* — *seat* · (*letter*) *reason* · reads *files, size* · over *neighbour*: *what the split buys*
- **Left out:** **c** · *part* — *what it would buy*
- **Already done:** *what the records show is done and is not repeated here, or "nothing on record"*
- **Alignment check:** *what was read* — *what it found*
- **I assume** *something only they know*.

Say "go" to take it as it stands, or name a letter to drop or add, or change any row or line.

- The title line carries the counts, so the size shows at a glance and the owner can narrow it in a word. Calls are counted as §1 defines them, and the line "It stops for you" names each one, since the table leaves the moves unsaid. The helper seats and their price leave the title line where the workflow has none.
- Where the job holds more than one item, the agreement lists the items, each with its phases: the table opens with an **Item** column, and the title line counts the items before the phases. A job of one item leaves both out.
- The parts the owner's rules set (§3, step 2) carry no letter, since they are not offered for dropping. A seat among them still shows its instrument-rule letter and its measured input, and what its split buys is the rule. Where no rule names this kind of job, that line says so in one sentence.
- Where you added nothing, the lettered parts become one line: **Nothing beyond that:** *why it is enough*.
- The table says each phase's moves in plain words and leaves the grammar's notation out (§2: the notation is not a way of talking). The column "Who judges its end" says You or Me for each phase. A seat that is neither of you is named in "What happens": "one critic reviews it".
- Propose one workflow. A part you weighed and dropped goes under "Left out" only where the owner may well want it. Where two routes differ in kind and the choice is theirs, put that single choice above the table in their decision pattern (CUSTOMISATION.md, "Decisions are asked in one pattern").
- Where the design rests on something only the owner knows, state the assumption instead of asking first: a wrong assumption costs one exchange, and a question always costs one. Ask first only where the possible answers lead to workflows with nothing in common.
- `Already done`, the lettered parts and `Left out` are this plan's answer to what repeats work already done or could be cheaper, which every plan put to the owner owes (CUSTOMISATION.md, "Decisions are asked in one pattern"). `Already done` is always there.
- Leave out `Left out`, `Alignment check` and `I assume` where they do not apply, and add no line: no list of risks, and no timeline unless a date binds the job.
- Where the owner's request already spells out the workflow, and you would add nothing, leave nothing of theirs out, and step 2 finds no part they did not name, state it back in this form and start in the same reply: their request is their word. Anything you would add or leave out, and any part a rule fixes that they did not name, is put first and waits.
- The agreement stands in the conversation. Where a later reader needs it (a successor session, a helper who must follow it, a job that will outlive this context), also save it as one small file in the session's or the run's stage folder, and name that reader in the agreement.

## 5 · A hands-off run: its pre-flight is the agreement

Design the run as above, one line per item, then write the result into the run's pre-flight (delegate skill §4, "Hands-off pre-flight"; `.claude/skills/delegate/templates/pre-flight.md`) and nowhere else:

- the items and their chains into the phase order;
- the parts the owner's rules fix for a hands-off run and for each item's kind (§3, step 2), each under its rule's name;
- each helper seat, with its reason, its level and what it buys, into the rows on lanes and routing and on waste, and its input into the lanes' inputs;
- each call on the owner into what the pre-flight reserves to them;
- the alignment check's outcome beside the phase order. A hands-off launch is a big act, so the check runs.

The owner's go on the pre-flight is the agreement. Put no agreement lines to them before it or beside it: two agreements for one run can come to differ. While they are away the judges inside the run are yours, within their rules and the pre-flight's grants.

## 6 · Follow it, and re-agree when it stops fitting

These hold for the whole task.

- **Progress.** At each phase's judge, say in one line which phase closed and which opens. That line is the progress record; this skill adds no other.
- **Say each departure when it happens,** in one clause with its reason: a phase or a move skipped, added, merged or reordered. An optional part taken or left on its named condition is no departure. A part that one of the owner's rules fixes is never left out on your own word, and putting back such a part that the agreement missed is a correction: do it and say it.
- **When the owner changes the workflow,** in a word or in a line, apply the change, restate only the lines that changed with what the change saves or gives up, and carry on in that same reply. Their word is the agreement, so ask nothing back. Where the change removes a part that one of their rules requires, name the rule in that reply. What their word does to it is settled by the precedence rule (CLAUDE.md §1, "Precedence"), not by you: where their word stands, apply the change; where the rule binds over their word, the part stays and the reply says so.
- **When you find it no longer fits** (a phase has become needless, a new judgement or a new big act has appeared), put the changed lines and the reason to the owner. "Act, ask or hold" decides whether the work goes on meanwhile. A new big act takes the alignment check before it.
- **After a compaction, or in a successor session,** read the agreed workflow back from where it stands before the next move. If it cannot be found and the owner is there, say so and agree it again. While they are away, rebuild it from the records (the pre-flight, the hand-off, the conversation's own record), carry on, and say so in the Handback, as "Nothing waits on me while I'm away" (CUSTOMISATION.md) asks of any question to them.
- **At the last judge,** say in one line whether the job ran as agreed, or name its departures. Where the alignment check ran, say again what it caught.

## 7 · After the agreement

Two things a workflow leaves open are settled in the delegate skill §1: whether a review runs at all ("Whether a review runs"), and who fixes a review's findings ("Findings go back to the helper that made the work").
