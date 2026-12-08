---
name: weekly-audit
description: "The weekly review's tools: the fresh-eyes audit (AUDIT.md), the waste report (weekly-waste.py) and the rule register's one pass (rule_register.py). The calendar's Weekly review runs them each Sunday; /weekly-audit runs them on request. Nothing here schedules itself or stops other work."
user-invocable: true
---

# Weekly audit

The Weekly review in `CALENDAR.md` runs these tools, in this order; nothing schedules them, and
each tool's procedure is its own file.

| Tool | What it does | Its procedure |
|---|---|---|
| The fresh-eyes audit | One reviewer with no prior context reads the week's changed framework files, the lifecycle rows due for review, the items with no row and one rotating slice; the head re-verifies and disposes of each finding. | `AUDIT.md`, with `slice.py`, `pass_order.py` and `brief-audit.md` |
| The rule register's one pass | `rule_register.py weekly` lists what the rule register finds, inside the audit (`AUDIT.md`, step 8). It only lists. | `rule_register.py`'s own docstring |
| The clean-up's listing | `rule_register.py cleanup` prints the store sizes and the old records no wiki page, calendar line or open register entry names, for the weekly review's clean-up step. It lists and deletes nothing. | `rule_register.py`'s own docstring |
| The waste report | Recorded helper consumption and operational outcomes across runs, from the run records alone. It judges nothing. | `README.md` and `FIELDS.md`, with `weekly-waste.py` |
| The weekly read | Five counts from the records, each with its source and its week: the owner's corrections, faults found after work was called done, first reviews failed per kind of helper, cost and time per job, and the picks per option. A count is a prompt to look, never a verdict: it writes no rule, moves no default and files no fault entry. A source it could not read prints "not read" and exit 1. Run `python3 -B <store>/tools/weekly-read/weekly-read.py` after the waste report and read its "look:" lines with the owner. | `weekly-read.py`'s own docstring, in `<store>/tools/weekly-read/` (outside this folder; a fresh copy has none) |
| The closed-entry sweep | `sweep_closed.py` moves every entry under the fault list's `## Closed` to `wiki/developments/known-issues-closed.md`, byte for byte and in its order, after the audit; it writes those two pages only, and a run with nothing to move writes nothing. | `sweep_closed.py`'s own docstring |
| The dreaming re-check | One read-only verifier, a seat other than dreaming's, reads a sample of the changes dreaming made by itself in the week against the records they cite. A change found wrong is undone and listed. | `dream.py sample` and `dream.py recheck-record`, in `.claude/skills/dream/`; the skill there |
| The approvals list | `step7_backstop.py` lists, from `output/approvals.md` and the deliverables, each `.md` or `.tex` deliverable whose first 12 lines match its fixed phrases for a sending, a submission or an approval and that no record names, each fact still held for the owner's yes, each record with no sha256 and each record whose file has gone without its line saying so (`--show` prints them; the docstring names the action that clears each); `--drift` adds, on demand only, the approved files changed since. It lists and writes nothing, checks its own reading on every run, and cannot see an approval that those lines do not record in those phrases. | `step7_backstop.py`'s own docstring |

After the audit, run `/usr/local/bin/python3 -B .claude/skills/dream/dream.py sample --trigger ~/.aimyth/dreaming/trigger.json --week <YYYY>-W<ww> --out /tmp/run-<YYYYMMDD>-audit/dream-sample.md`. It writes a claim list to that file and prints the read grants the verifier needs, one absolute path a line. The list holds every new note of the week, then others of the week's acts drawn at random, with the week's label as the seed, until it holds twenty; where the week's new notes alone are more than twenty, it holds all of them and nothing else. Each claim gives the change's id and night, the changed file's absolute path, the old and the new text, and for each piece of evidence the absolute path of the file it stands in as that file lies now (a turn file under `raw/owner-turns/` or its `cold/` folder, or the night's extract under dreaming's store), the heading it stands under, and the quote. Start one verifier on that list, read-only, with `--tools Read,Grep,Glob`, `--grants-only`, and one `--grant` for each path `sample` printed and for nothing else. Its brief says: open each file by the path the list gives, and never search a folder, since a search skips the cold folder. For each claim it answers stands, wrong or cannot tell, with a locator. Record each with `dream.py recheck-record`. Undo each wrong change with `dream.py undo` and list it for him under Undo if you disagree, with what was wrong. Where a wrong change shows a fault in dreaming's rules or briefs and not a single slip, add a fault entry. Where a new note stands, put to him the change of its index line that drops the word "unchecked", if he has taken the line. With no change in the week, the step says so and starts nothing.

## Where things live

This folder ships, so it holds code and procedure only. Everything a run produces stays out of it:

- **State**, outside the vault: `<store>/tools/weekly-audit/slices.json` and
  `<store>/tools/weekly-waste/dispositions.jsonl`, where `<store>` is `LLM_WIKI_STORE`, else
  `~/.llm-wiki`. Never delete either to start over: each holds a history the next run depends on.
- **Reports**, in the user's layer: `output/reports/audit-report-<date>.md`,
  `output/reports/waste-report-<date>.md` and `output/reports/waste-detail-<date>.md`. The shipped
  `.gitignore` keeps `output/` out of every push.
- **Rows**: `wiki/developments/check-lifecycle.md`, which `setup.sh` seeds with its rules and no rows.
- **The rule register's data**: `wiki/developments/rule-register-data.json`. It holds the owner's
  wordings and never ships, so on a fresh copy the register's pass says "not applicable".

## First use

`setup.sh` makes both stores on a fresh vault. By hand, once each:

```bash
store="${LLM_WIKI_STORE:-$HOME/.llm-wiki}"
mkdir -p "$store/tools/weekly-audit" "$store/tools/weekly-waste" "$store/hooks" output/reports
python3 -B .claude/skills/weekly-audit/slice.py --init
python3 -B .claude/skills/weekly-audit/weekly-waste.py init
```

The audit's `slice.py` needs markdown-it-py 4.2.0 (`python3 -m pip install markdown-it-py==4.2.0`);
without it every pick stays incomplete and says so. The waste report and `pass_order.py` need
nothing beyond Python itself.

The suites are `test_slice.py`, `test_pass_order.py`, `test_weekly_waste.py`,
`test_rule_register.sh`, `test_sweep_closed.py`, `test_step7_backstop.sh` and `test_old_state_listing.py`; each ends `PASS n/n` or `FAIL k/n`.
