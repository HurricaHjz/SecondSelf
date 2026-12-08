# Export-template skill: the drift check, and writing a `vault-local` marker
   **Drift check:** before the recap, compare every staged file that also exists in the vault with its
   vault copy (`cmp -s` per path from `git diff --cached --name-only`; files the export transforms differ by design, and a
   file with `vault-local` blocks is compared after the same strip) and list any other difference with both mtimes. A difference means the
   vault changed after the overlay (a concurrent session can edit a shipped file between overlay and commit): re-overlay and re-gate, or name the exclusion in the recap. Never commit a tree you have not compared.
   `publish.sh` makes this comparison itself and derives the by-design classes from `export_template.sh` — the paths
   `apply_fixes()` rewrites and the conditional-compile marker whose blocks it strips — plus the files packaged from
   the skill's `payload/`; it runs a marked file through `strip_vault_local.py`, the export's own strip, before it
   compares, names every exemption in the recap and stops on anything else.
   **Writing a marker (`vault-local`, in Markdown):** an inline block goes exactly from its first marker to its last, so
   the begin marker sits straight after the last word that ships and the fragment carries the space it needs inside the
   markers; a block alone on its lines goes with those lines. A re-wrap must keep a marker whole: a split marker halts
   the export.
