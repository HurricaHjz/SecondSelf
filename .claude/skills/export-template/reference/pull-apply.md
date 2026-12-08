# Export-template skill: what `--pull --apply` does
**In a clone, what `--apply` does.** Git writes every core file. The script lifts Obsidian's four `skip-worktree` marks,
runs `git merge --ff-only --no-overwrite-ignore` onto the newest commit of the branch the clone follows, then
`bash setup.sh --lock`, which sets the marks and locks the core again, whichever way the merge went. Nothing else runs: no
step sets a file aside, replaces a file the user changed or saves the throttle's lines, and git's own refusals stand, each
naming the file in the way. A refusal or a failure exits 1. A user whose throttle is not `auto`, or whose
`.claude/routing.local.json` changes a helper, follows MANUAL.md's "Updating", which also says what to do when git refuses
and how to recover from a failure partway. A backup by `bash setup.sh --backup <URL>` adds no commit the release lacks.
`python3 .claude/hooks/core-check.py --report` prints the core's state after an update.

**From a separate clone,** the copying pull refuses a vault that is itself a clone of the release, whose root files it would
leave old, and it prints stale skills and agents in place of deleting them.
