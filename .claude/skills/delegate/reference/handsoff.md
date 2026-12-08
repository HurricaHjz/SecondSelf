# The hands-off run

Read at: writing a pre-flight, launching a hands-off run, and each head's start and gates. Part of the delegate skill: its `SKILL.md` points here at that moment, and every § number below is that file's.

**Window limits (owner ruling 2026-10-21; limit policy 1).** A hands-off run's grants file carries three limit settings, written at run-open: `on_limit`, Claude's 5-hour action (`resume` by default: the supervisor waits for the reset the stop text names, then resumes); `claude_week_limit` (`stop` by default: the run stands down at Claude's weekly limit; `wait` only where the pre-flight sets it, within the supervisor's 8-hour wait bound and only for a reset the installed parser reads, an ISO time or a time of day: a dated reset such as `resets Nov 15 at 7:59am` reads `limit-unparsed` and the run ends with no wait); and `gpt_credits_approved` (`false` by default). Pass the pre-flight's choices at run-open with `--on-limit`, `--claude-week-limit` and `--gpt-credits-approved`. Every later `grants` or `run-resume` carries them; `grants --gpt-credits-approved no` withdraws an approval, and nothing raises one after run-open. A run opened before the policy keeps its own `on_limit`, else `stop`, with `stop` at the weekly limit and no credits. The supervisor classifies Claude's stop text before it acts: a weekly text stands the run down (`limit-weekly`), a session or 5-hour text follows `on_limit`, a model-scoped text keeps its own path, and a text naming neither takes one fresh usage reading or stands down (`limit-unclassified`). A head resumed in place resumes each Claude lane that closed `limit` after its last start; a Codex lane's `limit` close follows the GPT rule instead. Without approved credits, `codex-lane.py` refuses a spawn, a resume or a beat while GPT's weekly window reads 100 % or more (exit 2, with no record line written: a start in the foreground leaves only the lane's empty A3 gate lock, and a detached start is read before it detaches, writing nothing, and again by its worker, whose own refusal leaves its detach log and the lane's A3 gate lock; a later detached spawn under that lane id is refused while the log stays). Each Codex lane's own wrapper reads GPT's week at the interval its constant sets (10 minutes as shipped) while the lane runs and, at 100 % or more without approved credits, stops the lane, recording the stop with its figure; a lane that crosses the line runs at most one interval, two readings' 15 s bounds (the reading in flight when it crossed and the next) and the stop's 6 s more, 636 s as shipped. Claude work continues. The supervisor reads GPT's week once more at any stand-down while a Codex lane is open, stops those lanes the same way through `codex-lane.py kill`, and records the lanes still open after that (`codex_lanes_open`). The refusal of a start whose GPT reading is unreadable is in its trial state: it records what it would refuse and blocks nothing, and the weekly review reads those records and proposes enforcing or dropping it; an unreadable reading never stops a running lane, and a lane's watch that turns unreadable raises a warning on the console. A Codex lane whose wrapper started before the watch was installed has no watch: the run's report names such a lane when a stand-down leaves it running, and leaves any credit debit unknown. None of this changes a login, sends a probe or retires the dollar advisories.

**Window accounting.** A reviewed pre-flight may include a JSON usage attachment: per-window rates for each unit (`usd_list` for Claude; fresh input, cached input and output million tokens for GPT), each with its basis or the words "set by judgement, unmeasured", and the planned helpers with their items and expected units. Pass its literal path with `handsoff.py run-open --preflight-data`, and pass `--item` on planned helper spawns; an omitted item is inferred from the last boundary at lane-open and recorded as `usage_item`, labelled inferred (the lane-open's own `item` stays the explicit `--item` alone), and a resume or a beat keeps the lane's first item. Run-open, every boundary and the close record Claude's two windows and GPT's week with the change since the previous reading, and the Spend section shows the three windows and any missing coverage; an account that prints no 5-hour window shows that window as not shown by the account. Expected and estimated shares, per window and never summed across windows, the unit comparisons and each window's measured upper-bound rate sit only in the `run-close` record: they never warn the lead, enter a notice or change a gate.

**Hands-off pre-flight (owner rule 2026-09-04, extended 2026-09-05).** A hands-off run needs the
three context hooks under `.claude/hooks/` (`context-watermark.py`, `handsoff-gate.py`,
`head-fence.py`). The first is on in every copy; the other two are the `hands-off` kit, which
`bash setup.sh --enable hands-off` turns on (`--disable hands-off` turns it off). Without the kit
the run's context is unmetered, an armed head is refused at its second gate and the run ends after
one hand-off (`handsoff.py`, the unmetered path). Where the kit is off, the pre-flight table says so
and names that verb. Before a run the owner will
not attend, the plan reaches the owner first as five lines (its seats, its price and its largest part), the critic reads the shape the owner leaves standing, and the head then presents one table the owner can confirm in a single message: every gate a contract
reserves for the owner that the run will hit (a gather shortlist, a critic disposition, a
pre-report wait, a persisted change to a CUSTOMISATION ruling, `reflect --yes`, a backup
commit or publish), each with the default the head will apply on "go"; the grants it *may*
need (a fallback, a cap raise) and what triggers asking; the review and build dispositions, by
pointer to CUSTOMISATION.md's "Rounds are judged by progress", "Routing and rounds" and "Stopped
designs"; the other stop conditions it will apply without asking (a gate failing twice for one class, a
suite still red at an install once its retries end, its backup restored and that fix held, a lane refusal
or detected safeguard fallback after its move to Astra, an unrecoverable harness error, the gate refusing
the next item with no successor left); the spend envelope with the rule for stopping on overrun; and the context hand-off
expectation, whose default is a hand-over only when the gate refuses the next item, any earlier cadence the
pre-flight sets being recorded with its reason (owner decision of 1 November 2026; a successor's first message is fixed, as the hands-off head's row of `reference/break-continue.md` sets; the hand-off's `## Resume prompt`
holds only the owner's next-session prompt). The owner's confirming message is the go for exactly
those grants; anything outside them stops the run with a report. **Owner, 28 October 2026 (Handback ruling of 24 October 2026):** The table comes inside a Handback (CUSTOMISATION.md, "Five groups, named the Handback"), the table itself under Approve and each choice it leaves open under Decide. Record the grants and stop
conditions verbatim in the hand-off document at the first item boundary, so a fresh session
inherits them without re-asking. Model: the 2026-09-04 thin-lanes pre-flight (eight grants,
five stop conditions). Its current form is the pre-flight template of the hands-off
design: rows **G1–G32**, each
with its permission class, the value the head applies on "go" and the trigger that makes it ask
— the go and the phase order (G1), lanes and routing (G2), critic disposition (G3), write scope
(G4), commits (G5), the task's own gates (G6), reflection (G7), account (G8), the spend envelope
(G9), context and the bands (G10; a run has no limit on successor leads, and a limit is added only where this pre-flight justifies it and the owner approves it), the window plan against the reset time (G11), the standing
rules (G12), the morning report's contents (G13) and what the first turn lacks (G14), and capability grants (G15, class C, 2026-09-05: one row per adopted
add-on the run may use, `skill <name> · part · scope · runs ≤ n`, copied from the register's wording in
`wiki/developments/capability-register.md`; such a grant is the yes a `propose-first` or `by-name` row needs), the limit gate (G16, class L,
2026-09-06, limit policy 1 of 2026-10-21: Claude's 5-hour limit waits and resumes, Claude's weekly limit stands the run down, and GPT work past GPT's weekly limit needs credits the pre-flight approves, each unless the owner's word moves it; D42–D44) and the viewer (G17, 2026-09-08:
`terminal` always — the agent never chooses `viewer: none` and a pre-flight never recommends it; only the owner's own written `none` for a named run opts out (owner ruling 2026-09-11) — a Terminal window on `handsoff.py watch --run <run>` (since 2026-09-18: opened by `/usr/bin/open -g` — the absolute path, `AIMYTH_OPEN_BIN` overriding it only for a suite's stub, and `-g` keeping Terminal behind the owner's current app (register 2026-09-22) — on the run's `<run>-console.command` file, which Launch Services hands to Terminal, and counted open only once a `watch` process for the run is in the process table within 15 s and still there 3 s after it was first seen (2026-10-10: a console that exits within the hold is reported started-then-exited, with the by-hand line, and is not retried; a probe whose exit status says nothing confirms nothing); no AppleScript, known-issues 2026-09-17 20:29; `handsoff.py open-console --run <run> --check` prints the console's pid or `NO CONSOLE`; a console command handed to the owner, the by-hand line included, names the interpreter that runs `handsoff.py` by its absolute path, never a bare `python3`, which an interactive shell may map to another program, register 2026-09-30 17:36) at
`run-open`, and at every later head start (`successor`, `resume-head`, the supervisor's own successor start and
in-place resume) unless a console for the run is already alive; since 2026-09-08 (owner ruling: every
multi-agent run is watched) also at every lane spawn on the paths the vault has, `lane.py spawn` and the
in-session spawn guard's allow, whenever no console for the run is alive (`--viewer none` or
`AIMYTH_VIEWER=none` opts out; an advisory lock beside the record settles concurrent openers (`fcntl.flock`,
LOCK_EX|LOCK_NB on `<run>-console.lock`, taken before the opener's live check and released by the kernel when
its holder dies — the held lanes' own claim mechanism, ruling of 2026-09-18), and the live console shows
a later lane or a re-spawn itself, so none is doubled; unwatched: a Workflow-tool pipeline, a spawn under
`AIMYTH_SPAWN_GUARD=0` or from inside a lane); the grants file's `viewer` key carries the
choice beside `on_limit`; D46). The six
residue items of 2026-09-04 are carried as
rows there rather than as a list here: facets not counts, and a raised cap as a ceiling resolved
at the advice count (G6); per-phase prices from the vault's own per-unit figures, each item priced and priced again as §2a's "A plan is priced from the figures" sets, and a soft line
that warns, re-estimates and continues once passed (G9); the policy for re-routing a skill-assigned head step to a lane on
context grounds (G12); and what the first turn lacks (G14). Two duties sit beneath that table and
are created by the pre-flight rather than assumed — the trace section, and the persistence of
every lane report to the run store at receipt, since lane reports die with their lanes. The
warning and hold rules table is part of every pre-flight. Every pre-flight also includes **G18 outcome branches** and **G19 stage root and held artefacts**, following the hands-off design's outcome branches and its pre-flight template. Every pre-flight also carries **G22, the host snapshot**: while writing it, run `python3 .claude/skills/delegate/host_check.py --caller` with a 30 s timeout on the call (the Bash tool timeout or a Python subprocess deadline) and paste its lines verbatim in a fenced block under the table; if the command cannot run, exits non-zero or prints nothing, write the one line `host <HH:MM:SS> · collector · unknown · <reason>`. Nothing it prints blocks the launch. Every decision a pre-flight or a run's report puts to the owner follows their decision pattern (CUSTOMISATION.md, Interaction preferences, "Decisions are asked in one pattern"): its high-level context first, then the options, then, on a line of its own, the recommendation with its reason and how sure aiMyth is, in plain words. Every pre-flight also carries rows **G23 to G31**: the wall a cluster job is sized to (G23), jobs already live on the cluster (G24), read-only cluster inspections (G25), the head as a headless process (G26), the inputs each lane reads (G27), the usage windows (G28, read at the start and the close with `python3 .claude/skills/delegate/read-usage.py`, which prints both windows and writes no file), environments built with `--copies` (G29), the role and style the launch prompt names (G30) and the install boundary for the tools the run itself uses (G31). The install step is the default under G31 ("The install boundary" below): a pre-flight that holds a prepared package back from it names the owner's word that holds it . **The launcher sees the run start (owner ruling 2026-10-04):**
the attended session that launches a hands-off run stays with it through its start. After the launch check it follows the run read-only, by a background wait, until the head has finished its start-up and its first batch of helpers has opened cleanly.
It fixes a problem only through the run's decisions file, which the head reads at every gate and names to `gate` and `close` with `--decisions-file <path>`, or by a stop and relaunch, never by editing a file the head is using. It writes large content through the file tool, never a shell heredoc, since an attended session's shell can block on
a harness permission prompt a headless head never sees (known-issues 2026-09-07). Once the start is clean it closes, following CUSTOMISATION.md's closing order ("Session hand-off after a queue item"), with its one closing review where the launcher's session carried a ruling of the owner's or an event, and by default none otherwise. A launcher's plan of
record writes every spawn line with the run's regime and its source (`--delegation multi --delegation-src owner`
for a run the owner opened `multi`), and its hand-off seed's `## Trace` section holds the five-column table
`boundary` appends to (Time · Item · Decision and its rule · Billed line · Waste so far). A seed pid
(`run-open --pid`, `successor --pid`) names a process that exits within seconds, such as the shell a single command
runs in, never a long-lived launcher script, whose `$$` stays the script's own pid inside its subshells:
`run-open --session-kind seed` records no pid unless `--pid` is given, the starter does not wait on a seed with no
pid, and `successor` refuses a `--pid` that is the caller's own ancestor older than 60 s (set by judgement, unmeasured).
An attended head that hands a run over passes `successor --seed-pid` rather than a pid of its own: its process
does not exit at the end of a reply, so a starter waiting on it would wait out its whole bound; `--seed-pid`
starts, once every check has passed, a seed process that exits 2 s after the call, and the starter waits on that
(2026-10-10). A head `handsoff.py` starts never runs on the harness default model: `successor` and `resume-head`
take `--model`, else the newest head start's model on the record (`run-open --model` records the launch's), `--effort`
likewise, with `xhigh` only where nothing names one (owner, 28 November 2026), and
refuse a record that names none; `launch-check` refuses to certify a start with no readable model (exit 1), reading a
run-resume's from the start naming its session, and `run-resume --model` names one no start named. A run has no
limit on successor leads (the owner's decision of 2026-11-04): a limit is added only where a run's pre-flight
justifies it and the owner approves it there (G10). Then `run-open --max-successors N` or `grants --run R
--max-successors N` writes it to the grants file, which the starter reads before `AIMYTH_MAX_SUCCESSORS`;
`--max-successors none` clears it, and a refusal at the limit names where its number came from. The repeat-exit,
repeat-stop and unmetered-loop guards and the envelope bound a run either way. The launch passes that envelope, the
hard line the pre-flight states (G9), as `run-open --envelope-usd USD`, which `run-open` requires: with no figure, or
one that is not a positive number of dollars, it refuses (exit 2) and writes nothing, a `--dry-run` included.
`handoff --final` and `successor` apply a run's limit when they are called, before either writes a head-exit: with
no successor left each refuses (exit 10; `handoff --final` still writes the pack it was given), so the run's last
lead works on within its band and closes the run with its morning report rather than handing over into nothing;
`gate` and `run-resume` print the successors started on every line, and those left where a run has a limit. `successor` also names each
background task still running beside the call under the calling head's own process, which would keep that
process alive or die with it: the head stops each with `TaskStop` before its last reply, as the hand-over rule
below requires.
A night watch treats a dead head pid as a death only once a `head-successor` or `head-resumed` event
older than 300 s (a night watch's value, set by judgement, unmeasured) is in the record, since
no live head is the normal state before the first head start. A launcher that arms a `Monitor` on the run record
records it (`handsoff.py ledger --run R --observation "watcher: <session id> · <task ids>"`), and before it leaves
the conversation its hand-off reply names those monitors and stops them with `TaskStop`: a monitor belongs to the
conversation that armed it and keeps firing there after the run passes to another session. The head's brief
closes each item with the boundary commit and the hand-off update; a `framework` log entry only where the item changed the
system, since an item that changes nothing logs nothing (CLAUDE.md §5) — the per-item
`framework`-entry formula of the run-2 and run-3 briefs is retired. A head working items side by side records each one as it finishes (its boundary commit and hand-off update), never all of them at the end, and writes into the hand-off any part of an item it defers, so the next session finds that part open. **Every session that hands over leaves no wait armed behind it (register 2026-10-05 19:05):** a launcher, an attended head or any session that passes a run, an item or a task to another lists in the hand-off every background wait it still has armed (a `Monitor`, a helper's background `wait`, a heartbeat). A wait bound to its conversation (a `Monitor`, or any background wait, task or heartbeat that conversation started) keeps firing there after the hand-over, so before its last reply the session stops every such wait with `TaskStop`, launchers included; naming the successor never discharges such a wait, and the successor arms its own where it needs one. Only a wait that no conversation owns (a detached process or a scheduled job that the successor can read and stop by the pid or id the hand-off gives) may be handed over, by naming the successor as its owner. That last reply asks the owner to close the old conversation, since an open one stays a live head that a firing wait can wake. A hands-off reflection's
`--yes` writes stay inside the reflect skill's `--yes` bounds, their one home, checked lesson edits
landing only on existing pages in `wiki/experience/` within its experience bound; a run brief never widens them (owner ruling 23 October 2026, as the agent read it; the experience bound admitted by owner ruling 8 November 2026).

A line written into a run's or a session's decisions file (a run's is the file `gate` and `close` take as `--decisions-file <path>`; a session's is a file a session keeps of the owner's words to it) records an owner ruling in their words, copied whole from the chat record (CLAUDE.md §1's bottom layer), and adds no exclusion, condition or reach that their words do not contain; anything inferred from them is marked as the agent's reading, never as theirs, and a held rule change the owner already applies is written onto the live run's decisions file at once (register 2026-09-24 02:0x). Where their words answer a numbered or lettered option, the line also quotes that option's text, since numbering can move between replies. A program that copies the owner's words into such a file lists them with `handsoff.py extract-transcript --session <id>` and labels no harness record (a hook's notice, a reminder, a calendar digest, an interrupt marker) as theirs; the extraction keeps a harness shape it does not recognise as a human turn, so each turn it lists is read before it is labelled theirs (decided 11 November 2026). A session's decisions file is written with `handsoff.py extract-transcript --session <id> --decisions-file <path>`, never by a script of its own.
A hands-off head reads the run's decisions file, where the run has one, at every gate, before
every spawn of any class and before the close, and names it to `gate` and `close` with `--decisions-file <path>`. A relayed
`AUTHOR` observation in the run record is the signal to read the file at once. One beyond the furthest point any gate or ack has read
holds `gate` and `close` (exit 6) until the head passes `--ack <line>`, which the record keeps as an `ack:`
observation. A head that arms, disarms or re-arms a run inside a turn says so in that reply: the
status line is composed when the turn starts and cannot show it.
**The ack digest:** an `--ack` passes only with `--ack-digest <sha256>`, the digest
`handsoff.py decisions-read --run R --decisions-file <path>` prints beside the lines no ack has covered yet. A
decisions file (the one `--decisions-file` names) whose content differs from what the last accepted ack read
holds `gate` and `close` (exit 6) as a relayed line does; an ack whose digest the file has since grown past holds again, printing the lines appended
after that read; the record keeps the digest on the `ack:` observation. `close` reads the file once more just
before its first write: a line that arrived while the close was preparing holds that same close, and a close that
goes through records on its `run-close` the digest it acknowledged and the cutoff after which nothing is covered.
**The spawn hold:** a run's decisions file is bound on its record, by `run-open
--decisions-file <path>`, else by the first `gate` or accepted ack that names it; `gate`, `close`,
`decisions-read` and both launchers then find it there, and another path that exists is refused.
`lane.py` and `codex-lane.py`, on `spawn` and on a `resume` with a brief, read the record in the caller
before anything starts. Content no accepted ack covers, an unread `AUTHOR` observation, or a head that
has acknowledged nothing itself holds the call: a fresh head inherits its predecessor's ack and has read
nothing, so its `decisions-read` prints the whole file, and its `gate` holds (exit 6) on the same ground until it acknowledges. Under `trial`, the hold's undo, the launcher prints
the text, logs `decisions-hold trial: …` once per digest and head, and goes on. Enforcing, as it has since the install of 20 November 2026, a held
call exits 7, with no record line and nothing started, and a bound file that cannot be read exits 2.
Exit 7 on a spawn line is this hold, never a limit. To clear it, read with `handsoff.py decisions-read
--run R`, acknowledge with `handsoff.py decisions-ack --run R --ack "<one line naming what was read>"
--ack-digest <the digest it prints>`, and spawn again; one ack admits a whole burst, and a spawn script
never chains the read into the ack. A lead that writes to the file acknowledges it in the same step. A
plain lane run, a closed run, a no-work beat and a recorded movement are not held. `lane.py`'s
`DECISIONS_HOLD_MODE` is the one switch: `enforce` since the install of 20 November 2026 (the owner's yes of 19 November 2026); `trial`, its undo, at an install.
**Rule files at a head's start:** both start messages name `git log --oneline
--since=<run-open ts>` on `CLAUDE.md`, `CUSTOMISATION.md`, `CUSTOMISATION-definitions.md`, this skill and each entry of `rule-files.txt` beside `handsoff.py`, the list a move of rule text into another file extends.
A line there, or one of those files in the status, means a rule file changed since the run began: the
head reads what changed, as far as its pack and RUNBOOK rest on it, before its next item. It holds nothing.

**Head-model check (DW-20261021-1; trial state, which the weekly review proposes ending, from its
`model check would refuse` observations):** `gate` and `boundary` first compare the model a head the
starter started was served, as its own transcript shows, with the model its start briefed (an attended head is not
checked). A verified check rides on the event as `model_check`. An unverified one prints `model-check: UNVERIFIED
(<reason>) · carrying on marked unverified …`: the item goes ahead and a boundary's checkpoint is made, marked on
its event, and until a later check reads verified the run installs none of that session's work. `close` first
checks once more each head session holding a completion that no verified check of its own covers (a session
a check already found swapped excepted), each check reading that head's transcript under that head's own login
(`run-close.close_model_checks`), then lists for him the items a check read and did not verify (`held for the
owner: …`) and, apart, those whose check is missing, none having followed or none could be made (`model check
missing: …`; both in `run-close.model_checks`); the console reads the second kind as `unchecked`, never held.
A confirmed swap, while `handsoff.py`'s
`MODEL_CHECK_MODE` is `trial`, is one `observation` (`model check would refuse`) and nothing else. In `enforce` the
gate refuses with exit 11 (`stop-condition` `which: model`); the boundary writes no hand-off, commit or
phase-boundary and exits 11; the head opens no item and writes no hand-off (`handoff` inside the head exits 11);
no successor starts and the session is never resumed. The run then holds until he runs `handsoff.py
release-model-stop --run R --session S --reason "…"` from a shell outside the head, after which a fresh session
may start on the briefed model.

**Launcher duties:** before the launch, the launcher rehearses every spawn command of its plan of record with `--dry-run` and without `--detach --no-wait` — a dry run never detaches, and the wrapper refuses `--no-wait` without a detach before it reaches the controls, so the pair is dropped for the rehearsal and restored for the real spawn — since both wrappers take `--dry-run` on `spawn` and both run the brief's control pre-flight before printing anything (`lane.py`'s `check_controls`, which `codex-lane.py` imports: every `CONTROL+: <phrase> in <file>` line grepped as a fixed string in its file, a missing file or a zero match refusing with exit 2 and no record line), so a refused brief or a missing grant is found at the launch; and a file a brief says binds the lane sits inside that lane's grants, as a copy in the lane's own root where the original's directory holds anything the lane must not read. After every spawn burst the head compares the `lane-open` ids on the record with the burst's list before it does anything else. Both wrappers run every argument and grant check before a `--detach`, and `--detach --no-wait` returns 0 only once the worker has written this call's own `lane-open` (or `lane-resumed` for a resume); otherwise it exits 2 refused with no worker started, the worker's own code with its log tail when the worker exits first, or 4 when the worker is alive but unconfirmed within `--ack-wait-s` (60 s by default), the worker left running and named by its pid: it may still start the lane, so nothing re-spawns it until that pid has exited and the record shows no line of the call — the record's silence alone is never the signal. A detached `lane.py` spawn or resume ends its output with one line, `lane.py: summary: clean` or the warnings, any decisions HOLD and any refusal it printed (register 2026-11-12 09:13), on stderr after stdout, so a launch script that joins the two streams into a log shows it as the log's last line. Read the whole output of every rehearsal and spawn for HOLD, never through a keep-list or a tail. A launch or hand-off claim about the cluster ("no job of ours is running", "the queue is empty") is made only from a fresh `squeue --me` read quoted in the same message, never from a job ledger or the run records; a claim that no hands-off head is live is made the same way, from a fresh read of the run records (register 2026-09-22 02:55). A run whose part feeds a Handback messages the main session when that part is final. Before `run-open` (written against a launcher's omission of 8 November 2026), the launcher copies into the run's decisions file every session whose turns the pre-flight cites: `handsoff.py extract-transcript --session <id> --decisions-file <that session's file>`, then that file appended whole under `# Part · his turns to session <id>`; words relayed into a session are cited from the session they were typed in, and words held only in a file are copied whole from it under a part heading naming its path. It then passes each cited time to `run-open --cited <UTC time>`, which refuses the open while a cited time heads no turn of the file.
**The window is an estimate:** an estimated duration, window or close time in a plan or a pre-flight (G11's window plan, an item's expected duration) is a soft target, never a hard stop — passing it is recorded and the work continues; a clock hard stop exists only where the owner states one for that run, and the spend envelope, the stop conditions and a venue's deadline stay hard. Nothing in the code enforces a clock stop: `run-open` takes no close-time flag, and the reset wait's `--max-wait-s` bounds that wait alone.
**The install boundary (owner decisions of 10 October 2026):** while a run is live, the files its supervisor, launchers, console and hooks run (`handsoff.py`, `lane.py`, `codex-lane.py`, `fable-share.py`, `watch.py` and the hooks its sessions load) are prepared and held, never installed mid-run: no install of them happens at any point before the run's last step, since an install while an item or a helper remains changes the tools that the run's remaining work still uses. A fix to a tool the live run uses is built and tested in the run on a staged copy, held there, and installed by the run itself as its very last step, after its final helper has finished and before `run-close`, and at no earlier point: each package by CUSTOMISATION.md's install rule, every result in the run's report. Such a fix is never left prepared for a later session unless the owner's word holds it. A record of the owner's words or a wiki page's dated note is no part of an install: it is written when made, never staged behind one. While a run is live, an edit to a file the run cites by line number keeps those line numbers, or the run is told, in its hand-off or in its decisions file (named with `--decisions-file <path>`), to cite that file by its text from then on. While an install chain is alive, from its start to its result, no session changes a file under its code roots, and the session that starts it says so on the board (register 2026-11-23 17:05).
**Install backups (register 2026-09-30 03:21):** a run that installs backs up each file it replaces into its own stage (`<stage>/backup/<batch>/`, a unique name each, its sha256 recorded), never beside the original: a backup left inside the vault ships in an export, answers every vault-wide search and rides the private backup.
**Pinned wiki pages (register 2026-10-21 23:35 c):** an install's exact-byte check on a wiki page sets its `updated:` line aside.
**The launch rehearsal (register 2026-09-29 20:47):** a launch script's own `--dry-run` rehearses every `handsoff.py` call the launch makes (`run-open`, `handoff --final`, `successor`), not `run-open` alone, since each of the three carries checks that can refuse the real launch. `handoff` and `successor` refuse before they honour `--dry-run` when no run record exists (register 2026-10-20 03:28), so the rehearsal opens the run for real in a throwaway store (`LLM_WIKI_STORE` and `AIMYTH_STATE_DIR` pointed at a scratch folder that holds a copy of the hand-off, `AIMYTH_VIEWER=none`), runs `handoff --final --dry-run` and `successor --dry-run` there, and removes the folder; where the plan's item 0 is the launch itself, the script records the item-0 boundary after `handoff --final` and before `successor`, so the console never shows item 0 as passed over. The rehearsal's `run-open` passes `--viewer none`.
**Confirming a launch:** a launch kit confirms the start with the shipped check — `handsoff.py launch-check --run <run> --wait <s>`, run by the launch script itself right after `successor` — never with a hand-written single read of the record: `successor` returns before its detached starter has written the `head-successor` event, so one read in the same second reports a started run as failed (known-issues 2026-09-17 16:32); the check polls the record to its deadline (60 s by default, set by judgement, unmeasured for a new installation) for a head start whose pid is alive and whose process started when the event says (a `head-successor` counts only once its head's own start-up event, the `run-resume` naming its session, follows it, and a `head-resumed` only once that session's head has written one: a live process alone is not a finished start), exits 0 started and 1 with the reason (the deadline, a `run-close`, an aborted starter, a dead head, a reused pid, a pid whose identity cannot be verified — its age or the event's timestamp unreadable — which is never counted as started, or a malformed pid, which is named and never raised), and refuses to run inside the run's own head — a head that called `successor` about itself must never wait on its own replacement — unless a separate shell outside that head supplies `--detach-safe`. With `--lanes A,B,…` (owner decision D21 (c), 2026-10-10) the check certifies `STARTED CLEAN` only when every planned first-batch helper's latest attempt since the head started has opened and shows activity after its open — a record event its wrapper writes once its model call has begun, or a transcript or session-file record stamped after the open; a process that is merely alive is not progress — or has closed completed: one failed helper ends the check at once (exit 1), a silent, missing or unverifiable one is `NOT CLEAN` at the deadline, and a record with an unparseable line never certifies. A launch kit passes `--wait 180`, which covers every seed launch on record whose head wrote its `run-resume` (60 of the 73 to 19 November 2026, every one since 10 October: the slowest took 150 s from its `head-successor`, and the check begins up to about 3 s before it; unmeasured for a new installation), and its seed pack carries an `Owed:` line (`Owed: none` where nothing is due), since `handoff --final` refuses a pack without one.


Install retries follow Progress-judged retries. One repair is the default, set by judgement,
unmeasured. Every failed install restores and checks its backup before another attempt; changes
to the installer's own code receive independent review before use.  When another
attempt is not permitted, the failed fix stays held.

**Trace.** A lead's settlement that changes an approval, an order, a seat or a writer carries its source quotation and a check of its consequence before it goes into the plan (owner, 1 November 2026).

**Separate.** Each phase of a run has one current execution brief, with its fold history kept apart. A review marks each finding as a new requirement, a surviving fault or a fault the repair made, and the rule on stopped designs acts on the mechanism affected (owner, 1 November 2026). A later review round reads the fix and the findings still open, and the whole only where the fix changed logic elsewhere; a fault that predates the build is listed and opens no new round; and the lead applies "Rounds are judged by progress" at the third round.

**Supervise.** An unattended go covers preparing and finalising the plan as its first supervised phase; work that depends on the plan waits behind its review gate, and the owner's steering is acknowledged on delivery (from aiMyth's waste study of 1 November 2026, approved by the owner for every run).

**Boundary records.** One primitive writes them:
`python3 .claude/skills/delegate/handsoff.py boundary` meters the run, writes the `phase-boundary`
event (`from`, `to`, `disposition`, `meter` — the billed line — `waste` — the three-class line —
`context`, `next`, the waste fields `idle_min`, `denials` (the lanes' tool denials) beside
`head_denials` (the head fence's deny lines in events.log for the span) and, labelled apart, the lanes' fence
and sandbox denials (`fence_denials`, `sandbox_denials`), `over_cap_reports`,
`respawn_cost_usd` with `respawn_src` (a lane closed with no cost is billed from its transcript,
else the figure is `unmeasured`), `limit_cut_resumed_usd` (the first attempts of lanes closed
`limit` and resumed) and `rewrites`, and `commit`), appends the matching row to the hand-off's
trace section, re-derives `## In flight` from the record (2026-10-10: the boundary's `next`, every lane still open
on the whole record with its liveness, the decisions since the previous boundary and every relayed `AUTHOR` line,
the replaced pack's hand-written lines kept verbatim under their own header), refreshes
the morning report's figures and takes the checkpoint commit, listing first the untracked entries at the vault
root the commit is about to take (advisory; `unverified` when git cannot list them), printing one line. Hand-composing a
boundary is what produced the schema errors and the six separate meter invocations it replaces.
`run-open` refuses a runbook, `--runbook` or the stage's own `RUNBOOK.md`, that never names `handsoff.py boundary`: the
console draws an item's end from boundary and item-done records alone. An in-flight pack may carry `- Remaining: 120k`, the tokens left
of the item in flight; read from a pack written since the last gate, it sizes an in-place resume in place of the estimate.
Each decision taken on the owner's behalf stays a `decision` event (`phase`, `what`, `grant`),
written before the act with `handsoff.py decision --run R --phase P --what … --grant …`, which writes the event and a findings-ledger row in one call (2026-09-13). The reflect skill's Step 2b reads both, so a run without them carries no
boundary figure and no waste figures.
**Head decision references:** `decision` prints the decision's identifier, `HD-<n>`, and the
disposition of the boundary that acts on it names that identifier: a boundary whose disposition names an `HD-<n>`
the record holds no decision for warns, its exit unchanged and the references on its event; a decision described
in words and not named is not seen.
At every boundary the head checks each outcome-branch row of the pre-flight that the item
exercised and confirms a `decision` event exists for it, or writes one observation naming the row
and the reason no decision was taken (`handsoff.py ledger --run R --observation …`); a choice that
survives only as a findings-ledger row, with no `decision` event, is a defect for the register
(2026-09-17).
**The item bars:** an item reads done only on an explicit completion record: a `boundary`
from it, or `handsoff.py item-done --run R <item>...`, which takes no meter and suits items worked side by
side. The orientation row `item0` alone keeps its older rule: measured orientation, or work on phase
`item0`, then the first allowed gate, on `item1`, settles it, on the board and in `close`'s list alike. A gate, a spawn's `--item <item>`, or an event whose `phase` names a planned item records activity
and never completion. Each spawn of a hands-off run names its item with `--item`, on either launcher; one
with none warns and sits under the item in hand, shown with `~` as inferred. `close` lists each started
item with no completion before it writes and carries them as `items_unresolved`; it converts none, and the
console reads them unresolved, so run `item-done` first for each one that finished, late if need be.
Under `trial`, the spawn hold's undo, the lead reads the run's decisions-hold trial lines and records each
as true or false on its lifecycle row.
`close` states the run's items (`--items`, refused when absent unless `--dry-run`, with a stderr note for an absent
`--register`, `--log` or `--lint`) and, once its `run-close` is written, removes the arming marker of every head
session the run names, a marker of another session left alone; `handsoff.py disarm --run R` does the same by hand
(2026-10-10).

**Boundary reflection inputs (design D36).** `handsoff.py reflect-inputs --run R
--session SID --out DIR` writes the P4 reflector's whole input set into DIR, a new or empty directory outside the
store: `turns.md` and `counts.json` (the head's own extraction, which since 2026-09-07 carries the
assistant's tool calls and never their results, each call's field named for every tool, a newline shown as ` ⏎ `,
and since 2026-10-10 a mid-turn owner message the harness queued as an attachment, interruption markers and
compaction summaries counted out), `waste-table.md` (Step 2b rendered from the record,
its whole-run rows metered over the run's own window) and `record-filtered.jsonl` — the record minus
every observation whose phase starts `controls` and minus the `controls_checked`, `brief_copy`, `brief` and
`plant` keys; a line of the extraction that names such an observation's text, or the plant of a reflector or of an
event of no known class, is withheld and counted (2026-10-10); a `CONTROL+` phrase is a positive control its lane
must find, so it is never withheld from the extraction (register entry of 2026-11-10 23:50). The `controls`
observations are legacy: they serve records written before the reflection controls were retired, and no run records
one now; plants are written today. A record with no `run-open` (an attended session's lane record) is
read in its attended form: `--session`'s transcript, or the one `--transcript` names, with Step 2b rendered from
the record's lane events (2026-10-10). An `--out` inside the store or the projects root is refused, except the
run's own `<store>/stages/<run>/reflect` (2026-10-10, the stage root's reflection directory): the blind lane is
granted DIR alone, beside the wiki and the reflect skill (`--grants-only`, so the class row's transcript grant
never reaches it).

