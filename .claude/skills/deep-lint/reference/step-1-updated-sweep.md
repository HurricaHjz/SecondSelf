# Deep-lint skill, step 1: the `updated:` accuracy sweep and the hook logs read with it
- **`updated:` accuracy sweep (one pass over frontmatter + body):** for every page with a parseable
  `updated:`, flag any `YYYY-MM-DD` in its **body** that is later than that field and not in the future.
  A date can only be written on or after the day it names, so a later body date proves the page was
  edited after `updated:` claims — the field understates when the page last changed. This is not
  cosmetic: **Step 3 partitions its entire audit on `updated:`**, so a stale value hides an edited page
  in the cold tail. Report each as `old → latest-body-date`; fix it in the run by setting `updated:`
  to that date. Skip `wiki/log.md`. §11 control before trusting a zero: `audit-pools.py` runs this sweep and prints its own control (a
  copy of `index.md` planted, in memory, at a date derived from the vault's own oldest body date, and
  caught), so the plant never touches disk. Prevention is the editor's own duty: whoever changes a
  page's body sets its `updated:` to that day;
  this sweep is the belt that still works on any copy where no hook does it.
  Read the №115 context-hook logs where present and compare transcript compaction records with
  hook events. A compaction without its hook event is a finding; use observed sessions to review
  the context bands.
