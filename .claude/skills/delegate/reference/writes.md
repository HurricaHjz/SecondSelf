# Vault writes

Read at: before a session's first write through `vault-writes.py`. Part of the delegate skill: its `SKILL.md` points here at that moment, and every § number below is that file's.

**The vault writes carry the clock.** `vault-writes.py` stamps the time itself and
never takes one as an argument: `register add` heads its entry `### [DATE HH:MM] …`, `register
close` writes the status fact as `closed DATE HH:MM — …`, `ideas annotate` writes `*(agent DATE
HH:MM: …)*`, and `log-append` adds a `- **Clock**: HH:MM ZONE` bullet between Changed and
Conflicts while its `## [YYYY-MM-DD] action | Short title` heading stays as CLAUDE.md §5 fixes it. A free-text
argument naming a clock time (a two-digit `HH:MM` or `HH:Mx`; a meter's model count such as
`claude-opus-5:88` is not one, 2026-09-13) whose hour disagrees with the clock's earns one stderr
line per token (`clock: the note names 21:3x, the clock reads 01:48`) and the write proceeds — a
note may cite a past event — so a head reading such a line checks the stamp it just wrote rather
than re-running the verb. `log-append` also prints one `payload:` line for each argument carrying an
odd number of backticks or the text `command not found`, the traces a double-quoted shell argument
leaves when a backticked token ran as a command (2026-09-13); the write proceeds, and a clean loss
leaves no trace, so the quoting stays the caller's discipline. `--dry-run` shows the stamp and
prints the same warnings.

**The register goes through it too (Batch 10).** `register add`
requires `--why-not-fixed-now`, the named reason that blocks the fix now (CLAUDE.md §12), and writes
it as its own bullet; the reason also says who checks it and when (a named run, review or date), so that no entry waits on something nobody checks (20 November 2026); an add in a minute whose stamp another heading already carries takes a suffix
letter inside the brackets (`### [DATE HH:MM b] …`), so a pointer cites a stamp with its brackets.
`--cause-kind tested|observed` puts that one word before the suspected cause: tested when a test
showed the cause, observed when it was only seen.
`register annotate --match … --kind Status|Recurrence|Correction --note … [--by …]` with `--kind Status`
replaces the entry's one Status field, and with `Recurrence` or `Correction` appends a dated note,
so no note is written by hand. A close or a note takes only the entry's own
lines (bold field bullets, lines indented under them, a date-led first bullet) and refuses an entry
that holds another.
Every write locks its folder (a lock it cannot take refuses), the log append included. Every write
but the log append refuses when its file changed between its read and its last look before the
replace, leaving the other writer's change as it is: re-run the command. A write landing after that
last look is not seen; the tool's docstring states that window. The log append probes and appends
through one descriptor under its lock and never overwrites: an entry pushed later by another
program's append is `ok` at the line it landed on, with one `readback:` line on stderr, so it is not
re-run; only an entry absent from the log is an `error`, and then the re-run writes it once.
A clock time written directly after its date (`the entry of
2026-09-30 13:54`), or as the far end of a range from it (`13:54–14:10`), earns no `clock:` line;
any other time in the argument is still checked.

**Decided work goes through it too.** `decided add --date D --work …
--locator … --state … --by …` inserts one line under `## To build` of `wiki/developments/decided-work.md`
by the page's Shared writes span, with the next unused id for its date over both pages, and prints
that id; a `blocked:` or `later:` state it writes names who checks it and when (20 November 2026); `decided status`, `decided state` and `decided close --kind built|retired|dropped
--evidence …` change one open line by its id, the close by the page's Closing rule (the closed page
is counted first, and a count of 1 confirms the closed line and removes only the open copy, so the
same command finishes a close that was cut short). So no decided-work line is written by hand, and an
open line keeps one status clause, which `decided status` and `decided state` replace. Each refuses a
page whose structure, an id's line or a state it cannot read.

