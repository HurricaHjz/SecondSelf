# Reflect skill, step 2: measuring the horizon
**Horizon, measured every run.** Earlier turns may have been compacted out of context, so measure the
boundary against the on-disk session transcript instead of asserting it: `echo` a fresh nonce in shell,
then grep for it **in a later call** under the harness transcript directory (the transcript records a
call's result only after that call returns, so the same call cannot find its own nonce) (Claude Code: `~/.claude/projects/<vault path,
separators as dashes>/*.jsonl`). The single file containing the nonce IS this session's record — the
transcript logs the probe itself, which is the positive control (CLAUDE.md §11). A **negative** control here needs a needle the transcript has not already recorded: assemble it at runtime rather than typing the literal (a typed literal matches because the command logging it is part of the medium), or state the baseline count of self-hits. A control that fires against its own stated expectation is repaired, never narrated past. Count its human turns
with a filter **verified against the visible span** (every visible human turn must be matched; beware:
tool results, harness task-notifications AND Skill-tool injections (`isMeta: true`, opening "Base directory for
this skill") all carry `"type":"user"` and must all be excluded: №103 cross-reflection P1, 2026-08-28; cross-reflection R1,
2026-09-05), and report
`visible k of N recorded turns`. **Fallback** — no transcript, no unique nonce match, or a filter that fails its own check →
the unmeasured form: name the earliest visible turn and state that the boundary carries no control
this run. **Never report "nothing to capture this session"** — only "nothing in the visible span".
