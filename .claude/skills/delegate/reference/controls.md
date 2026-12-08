# The declaration grammar of a brief's controls

Read at: a declaration beyond a plain `CONTROL+` or `READ+`, or a spawn that refuses one. Part of the delegate skill: its `SKILL.md` points here at that moment, and every § number below is that file's.

   **The declaration grammar:** a marker standing unquoted on a line declares,
   wherever it stands — at the start, after a bullet, after a label such as `VERIFICATION:` or
   after prose — one per line, and a declaration with nothing after its marker refuses. A marker
   in a fenced block or a block quote declares nothing, and neither does one quoted in prose (in a
   code span or double quotes) unless the quoted form names files that exist, which is read as the
   declaration it spells out; any other quoted form is a mention, said on stderr, so a brief may
   quote the form and a quoted control is never dropped unseen. A code fence that never closes and
   would hide a marker refuses. The control's file lies inside the lane's read grants, since the
   lane must hit it; a relative control file resolves against the vault root, as a grant does, so a
   stage or `/tmp` file is named by its absolute path. `<<REPORT>>` as the file names the pass's own
   report: the control is recorded
   as pending and checked at the close on the response that pass returned (`checked`, `failed` or
   `unverified`, on the close line and the summary), which is how an online lane, with no local
   artefact at the spawn, declares its control. Three more declarations share the grammar:
   `READ+: <path>`, an input the lane needs, which must exist inside the read grants (a zero-byte
   file refuses with its path, and a directory must hold a file with content);
   `RUBRIC+: <rubric> in <tree>`, with which a reviewer's brief has every folder its rubric names
   checked in the reviewers' tree, with content; and `WEB+: <what>`, declared web work. A Claude
   lane whose class definition allows WebSearch gets that tool (server-side, so no client network:
   it joins the class row's tools and the per-spawn settings admit it; a definition that does not
   allow it never gets it), and a declaration that needs search alone, written
   `WEB+: search: <what>`, is admitted there. Any other declaration needs page fetches, which only a lane of
   class `searcher` gets (its per-spawn settings admit WebFetch; on every other class WebFetch stays
   withheld and is named on the spawn's `tools withheld:` line), so elsewhere it is refused and
   pointed to a `searcher` lane, or, for a job the routing table gives a GPT seat, to
   `codex-lane.py --search`, as is a search declaration on a lane
   without WebSearch; a Codex lane does web work only with `--search`. A fourth shares the grammar:
   `HOST+: <host>[, <host> …]`, the hosts the lane may reach, as bare host names (`HOST+: none` is
   the empty set, and a quoted form is always a mention). A Claude lane gets no network, so a brief
   that names hosts is refused there and pointed to `codex-lane.py --network`. A Codex lane with
   shell network (`--network`, or a `--config` extra that opens or may open the sandbox's network)
   needs the declaration; each host holds a dot and, on a hands-off run, lies inside the run's
   network grant (a subdomain of a granted host counts), and only the hosts that pass reach the
   lane, as `LLM_WIKI_LANE_NETWORK` for the tools that read it, the capture tool among them. No lane
   of either launcher inherits that variable from its caller. A resume or a beat carries the
   lane-open's network and hosts, and adds neither network nor a host. Once the Codex sandbox's
   network is open the lane's own commands can reach any host, so such a lane is held to its hosts
   only by those tools: its lane-open records `network_enforcement: cooperative …`, and every
   spawn, resume or beat with shell network prints one plain line, written the same on its
   lane-open, lane-resumed or hold-beat as `network_limit`: the network fence on this helper is one
   only cooperating tools respect, and the helper's own commands can still reach any address (the
   owner's choice of 9 November 2026). The guard's mode is one constant, `NETWORK_GUARD_MODE` in `lane.py`,
   shipped as `trial`: each of its refusals, an empty or malformed host included, is then a `would
   refuse` line and a lane-open entry, and the spawn goes on (DW-20261024-2). In a Codex brief
   `<<STAGED_COPY>>` names the lane's staged copy
   (`--stage-from`): it is substituted after staging, and its controls are checked on the finished
   copy. A `READ+` or `RUBRIC+` path inside a source the copy mirrors, absolute or relative to the
   vault, is checked, recorded and handed to the lane as its place in the copy, so a file the copy
   lacks (an excluded one among them) refuses. Those sources are the spawn's `--stage-from`, each
   refresh a later `lane-resumed` line records, and a resume's own refresh, the latest holding the
   path deciding its place. A refresh not yet copied (a dry run, a detached caller before its
   worker) checks such a path as written; a refresh whose resume was then refused is on no record,
   so its source is not mapped.
