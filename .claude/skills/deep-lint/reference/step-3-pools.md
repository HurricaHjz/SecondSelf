# Deep-lint skill, step 3: the two pools, the cap, the report lines and a failed premise
  - **Pool A — changed** (`updated` ≥ baseline, **plus every `flagged:` page whatever its `updated:`** — the
    stratum is defined by the flag, not the window; `audit-pools.py` lifts such pages out of the tail and prints
    `flagged lifted from below the baseline: n`, so a flag written without an `updated:` bump is still read; the
    Stop hook now stamps a frontmatter-only `flagged:` add, change or removal, so the lift is the belt for pages
    flagged before it). **Cap: 40 new page reads.** Fill in this order:
    1. **Always — `flagged:` pages.** Step 2 already read and resolved them, so they count toward the
       reported total at **zero** extra cost and never consume the cap.
    2. **Always — `confidence: authoritative` pages, in full.** Their high blast radius warrants
       a complete read; §4.6 lets only that tier exceed the compiled/derived ceiling.
    3. **Fill the rest of the cap at random: two-thirds from compiled/derived pages badged `high`**
       (`concept`/`entity`/`tool`/`model`/`benchmark`/`synthesis`/`development` — aggregations sitting on
       the §4.6 ceiling, the badge an edit most easily overstates), **one-third from everything else
       changed** (sources and non-`high` pages — never a zero share: a mis-tiered source propagates into
       everything compiled from it). Either pool short of its share hands the slack to the other. The
       two-thirds split is **set by judgement, unmeasured**; the per-stratum re-tier counts reported below
       are the measurement that will settle it.
    - **Sampling derivation:** 40 changed reads plus at most 20 tail reads bounds the combined
      sample at 60 pages. These compatibility defaults are set by judgement, unmeasured for a new
      vault; review their affordability from the reported read sizes. **Absolute, never a fraction
      of N** — the cost must stop growing with write volume, and the report names the unsampled share.
  - **Pool B — the unaudited tail** (everything else), ordered **least-recently-audited first**: sort key
    `audited:` where present, else `updated:` (pre-rule pages, §4.1; an unparseable `audited:` is ignored
    and the fallback keys it). Sample **up to 20** from the **oldest third** (the whole tail when it holds
    < 60 pages). **Relative, not a fixed age:** a fixed age can select no pages in a young vault.
    A relative ordering works at every vault age. As `audited:` coverage grows, the key converges
    on time since a badge was last checked, rather than time since the page last changed.
  - **Reporting is part of the rule, not a courtesy** (CLAUDE.md §11 — no silent caps). Print every stratum,
    empty ones included as `0 of 0`; an omitted line reads as "not checked":
    `changed: audited k of N — flagged f (Step 2) · authoritative a of A · compiled/derived-high b of B · other c of C · not audited N−k`
    `re-tiers per stratum: flagged f′ · authoritative a′ · compiled/derived-high b′ · other c′ · tail t′` (the ⅔ split's own evidence)
    `tail: sampled j of M least-recently-audited (of T unchanged)`
    `audited: coverage n of E eligible pages (x%) — stamped this run: s`
    (the script prints the first three lines and the coverage line up to the percentage; the agent
    appends `— stamped this run: s` and the `re-tiers per stratum:` line, since only it knows what it
    judged and stamped)
  - **When the premise fails** (§12 — attack the guard):
    - *No baseline* (first run, or the log grep finds no prior `deep-lint` entry) → say so, treat the whole
      vault as one pool, draw the same stratified sample at the cap. Never "everything", never zero.
    - *Zero changed pages* → a zero is a claim (§11). Re-run the comparison against a date older than every
      page; it must return the full audit-eligible count. Control returns 0 too → the date probe is broken:
      report a **probe failure**, and state that the changed audit did not run. Control passes → "0 changed"
      is a real finding, reported as one.
    - *Cap ≥ N* → audit all N; report `audited N of N (under cap — no sampling)`; no draw, no exclusions.
    - *A stratum is empty* → contributes 0, its budget flows to the next in fill order, and its line still
      prints `0 of 0`.
    - *The always-include strata alone exceed the cap* → take them in fill order to the cap, draw nothing
      from the random pools, and report the overflow (`authoritative: 40 of 57 — cap reached, 17 not
      audited`). The cap never silently stretches.
    - *A page has no parseable `updated:`* → it belongs to neither pool: list it as **unclassifiable** and
      audit it this run: broken frontmatter deserves a read. More than a capful is a Step 1 structural finding, not an audit pool.
