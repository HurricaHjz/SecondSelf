# Cost: the budget lines, the figures and metering

Read at: a budget close, a raise or a resume, the cost figures, and the close-out's metering. Part of the delegate skill: its `SKILL.md` points here at that moment, and every § number below is that file's.

- **Soft line:** the estimate itself, with `soft_src: expect`. The close records `soft_exceeded` and prints `soft-cap: $<cost> over $<estimate> (expect)` when billed cost exceeds it; this comparison stops nothing and changes no exit code. The estimate stays the soft line even where the envelope limits the hard stop below it.
- **Hard stop:** the base is 5 × the estimate, rounded to cents. The multiplier is set by judgement, unmeasured for a new installation. The CLI receives the smaller of this base and the run's envelope remainder as `--max-budget-usd`, or the base alone when the envelope cannot be metered. `hard_src` names the estimate, the limiting remainder or the reason the envelope is unmetered. The remainder is the envelope minus the run's spend as the gate, the close and the successor read it, never the head-exits' summed session totals; where that spend is a floor (a lane still running, a head or lane the meter cannot read), `hard_src` reads `at most` and `at least`. It is still read by `handsoff.py` from the run record without reservations, so simultaneous spawns may see the same remainder.
- **Raise-only:** an explicit `--budget-usd` above the composed cap raises it; at or below it the cap stays and one line says so. The record names the comparison as `raised over composed` or `composed cap kept` on spawn, and `raised over resumed` or `resumed cap kept` on resume. An exhausted envelope still refuses unless the explicit override is supplied; that override names the exhausted envelope in `hard_src`.

- **Resume:** the hard base is 5 × the `lane-open`'s recorded `expect_usd`, composed with the current envelope remainder and raised only as above. A missing or invalid recorded estimate is a broken premise. A resume's optional `--expect-usd` overrides its soft line only; otherwise that line stays the recorded estimate. A `budget` close still requires an explicit `--budget-usd` above the cap of the pass that stopped (`hard_usd`, or the legacy `budget_usd` on the latest `lane-resumed` before the close, else `lane-open`; critic fold, 2026-09-15). Missing or invalid cap fields on that start refuse; an earlier cap is never substituted. A raise records `hard_src: explicit --budget-usd (raised over a budget close from $<cap>)` and `after_budget: true` beside `after_limit`.

- **The figures are a dated snapshot** (`window`, `n`). `lane.py cost-figures --check`
  re-folds the store's completed closes and prints, per class, one of four verdicts: `same`,
  `drift (soft a → b · usual c → d · n e → f)`, `no block (n < 3)`, or `fold due` (a class at
  three completed lanes without a block); it writes nothing. `lane.py cost-figures --fold` is
  the one path in the command that writes: it folds each drifted class's block back into the
  table `--routing` names, at that file's own indent and in its own key order, so the diff of a
  fold is the fields that changed and nothing else, and a fold with nothing drifted writes
  nothing and says so. The tolerance is zero and every completed close moves `n` and often the
  median, so a drift is expected after any run: the head folds the drifted blocks at its next
  log entry, naming the new figures there, never mid-run. The check's schedule is the deep-lint
  skill's Step 8; between deep-lints the head runs it before the log
  entry that folds a drift (above).

**Metering and attribution.** Transcript-derived output follows CUSTOMISATION.md's "Transcripts"
rule. Lane-reported figures are estimates; the metered figure is the
close-out truth. Headless results carry `modelUsage` (top-level `usage` excludes subagents —
never sum it); capture it into the spawn record at receipt. Where no result JSON was captured,
re-meter from transcripts — in-session lanes under `<session>/subagents/agent-*.jsonl`,
headless lanes in their own top-level session file (pre-set `--session-id` so the spawn record
names it). Transcript method: dedupe assistant records by message id keeping the final usage
record per id (per-step `output_tokens` is a placeholder; the final record is real), sum
input/cache/output per model. Dollar figures are price-table estimates, never billing truth.
`fable-share.py` beside this file runs that method: `--session <id> --start <marker> --end
<marker> --lanes auto` prints `fable share: head <out> out / <flow> flow / <peak> peak · lanes … ·
share <x%>`, with `--format json` for a structure and `--baseline-output <n>` for a delta line
against the previous run. Read the exit code before quoting anything: exit 2 prints `fable
share: unmetered (<reason>)` and no figure. `--lanes none` meters the head alone and asserts no
share; a scan that reaches no readable transcript is itself a broken premise, so a run with
genuinely no lanes says so with `--expect-lanes 0`, and a `--spawn-record` holding no `lane-open`
event says it for a run before its first lane (the head is metered alone and the billed line reads
`lanes 0`, under either lane mode; 2026-09-13). In-session lane transcripts live under
`<project>/<session>/subagents/agent-*.jsonl`; volatile copies also sit under
`<tmp-root>/claude-*/<project-basename>/<session>/tasks/*.output`. Suite:
`bash .claude/skills/delegate/test_fable_share.sh`.

**The billed line (2026-09-04, thin-lanes phase 1).** The same run prints, after the share line,
`billed (list, prices <date>): head $X · lanes $Y · session $Z · rewrites k ($w) · tool uses/call
head <a> lanes <b> · delegation <single|multi> (<head|owner>) or unstated · baseline <label|none> · lanes n (reasons: (a)×i
…, none×m) · metered n of m recorded`, then one line per model with that model's tokens beside
its dollars. `rewrites k ($w)` counts full-context rewrites — a non-first call whose cache write
is at least 0.9 × both the previous call's context and its own, so it writes the context back
instead of reading it (fixed 2026-09-05; the previous call's context alone would count long turns) — and
prices their cache writes alone; the classifier and its derivation live in the script's docstring.
Prices live in `prices.json` beside the script, dated and list-only — a proxy for
plan accounting, which is why the tokens print too. Compare runs only on the same work: `--delegation`
(default: the run's regime and source from the session state file, else a hand-set Settings word, else
`unstated`; the spawn-record JSON key stays `mode` for continuity with earlier records) and
`--baseline <label>` record what is compared. Run the meter before the run's `set-delegation clear`, or pass
`--delegation`/`--delegation-src`; the control line names which source supplied the regime. `--per-agent` adds a row per agent (label · model(s) · calls · first-call prefix · peak
context · output · tool uses · $); the JSON payload always carries the same rows.
`--spawn-record <path>` meters lanes by id — in-session by `agent_id`, headless by `session_id`
under `--projects-root` — and turns on the reason tally; `metered n of m recorded` flags a
recorded lane the meter never found, without failing the run. Billing has its own premise line: a
missing or invalid `prices.json`, a model id matching no family, or the built-in price control
failing prints `billed: unbilled (<reason>)` after the share line and exits 2, never a zero. So
every spawn writes a `lane-spawned` event carrying `agent_id` (headless: `session_id`), or that
lane goes unmetered. The log entry of a routed run carries the billed line only;
the model rows and the control line stay in the meter's output and the spawn record.
