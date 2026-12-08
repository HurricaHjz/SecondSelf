# Deep-lint skill, step 2: the spawn-record review
- **Spawn-record review (carries the instrument rule's over-calling guard and the per-call
  model-and-effort rule's pick guard).** Head-side, never routed — the records live outside the vault
  at `~/.llm-wiki/spawn-records/<run>.jsonl`, beyond any lane's grants — and scripted:
  `python3 .claude/skills/deep-lint/spawn-record-review.py` (report-only; `--json` for the structure;
  `PROBE FAILED` and exit 2 on a missing records directory or an unreadable `routing.json`). It reads
  every record whose run opened on or after this log's last `deep-lint |` entry (no such entry: the
  whole history, said once; a resumed run is re-reviewed and labelled; a record with no `run-open`, the shape an attended session writes, is dated by its earliest `lane-open`, labelled `attended` and reviewed like any other), tallies each run's
  instrument-rule letters, and per lane checks the recorded pick against the line's `row_default`
  (older lines re-resolved from today's `routing.json` and labelled): under `default` a model or
  effort below the row default must carry `<model> because` / `effort <x> because` in `reason`; a
  floor the owner wrote (`cheap`, `fast`, `cheap-fast`) skips that axis and flags a pick above the
  floor; `top` flags a pick below a ceiling; under `auto` (the default preset; on a
  line carrying the wrapper's `model_src`) a departure from the anchor on either axis in either
  direction must carry its reason (`model_src`/`effort_src` = `auto: <reason>`, or a non-empty
  `choice_reason`), else the finding `auto pick without --choice-reason`. It lists unclosed lanes,
  unread applied effort, unknown
  classes, out-of-set picks and unparsed fields, and cross-checks `effort_applied` where the wrapper
  read it. The phrase checks start at the script's `RULE_FROM` (the ship instant of
  2026-09-06, carried by that `framework` entry's title; the suite asserts the two agree) and the
  letter check at `LETTER_FROM` (2026-09-04, the instrument rule's date). Each FINDING line is a
  `known-issues` entry (`vault-writes.py register add`, its `--why-not-fixed-now` naming what blocks the
  fix), one per run; `no lanes this window` with the file count is the empty case.
  Suite: `bash .claude/skills/deep-lint/test_deep_lint_scripts.sh` (its spawn-record legs plant every
  branch).
