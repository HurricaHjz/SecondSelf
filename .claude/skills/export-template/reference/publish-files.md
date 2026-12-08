# Export-template skill: where the publish files live
- **At the vault root** — `README.md`, `LICENSE.md`, `CITATION.cff` + the `assets/` screenshot
  (canonical and visible; edit them in place).
- **`payload/` (in this skill)** — the build machinery: setup.sh, `.gitignore`/`.gitattributes`
  (kept as inert `*.txt`), `settings.json` (shipped as `.claude/settings.json`; updates may
  replace it, so a user's own settings go in `.claude/settings.local.json`, and an approval
  that lands in its `permissions.allow` list stays until a release changes that file),
  `core-paths.txt` (shipped as `.claude/core-paths`: the core, one git pathspec a line) and
  `github/` (shipped as `.github/`: the issue forms), plus the seed demo.

Both round-trip: **push reads** from these locations; **`pull --apply` writes** back to them (the root docs →
the vault root, the machinery → `payload/`), so a repo-side edit flows home on the next pull and is never
clobbered by a push. The only thing deleted after a publish is the build dir (`template-export/`); the root
files and `payload/` always stay. A vault updated by an older exporter, whose pull did not know a newer root file,
needs no second pull: a push keeps the clone's copy of that file and says so, the next ordinary pull brings it to
the vault root, and only a fresh build stops on it, naming that pull.
