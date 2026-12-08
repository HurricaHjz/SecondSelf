# Gather skill: query craft, and triage and ranking
- **Query craft.** Goal: cover every sub-question, wide before narrow — unguided agents
  over-narrow. Derive per sub-question one WIDE and one NARROW phrasing by default; across the
  set cover the applicable expansion axes: terminology shift · entity-anchored (named
  systems/people/orgs) · temporal (recency terms where freshness matters) · provenance-targeted
  (phrasing that surfaces the source class sought). Add native-language queries when the topic's
  primary literature is non-English (capture stays verbatim; ingest translates, §3.1). When the
  scripted band overrides two-per-facet (floor 3 · cap 12), the band wins: keep every
  sub-question represented first, then trim narrow variants. Round ≥2 queries narrow onto the
  open gaps. The pool holds the top candidates by triage score up to the scripted pool value — a
  cap, not a quota; underfill is reported with `--queries`/`--rounds` suggested.
- **Triage & ranking.** Metadata-only — no capture fetches at discovery; capture is what the
  owner consents to. Dedupe by URL, recording ×k multiplicity (a URL surfaced by k>1 distinct
  queries) as a declared centrality signal, not a verdict. Source trust is objective-relative, so
  declare the **provenance ranking frame** chosen for THIS brief ("operational how-to → official
  docs first"; "landscape scan → engineering blogs first") and rank under it — the frame is
  declared, never implicit. Classify provenance (official docs / paper / repo / engineering blog
  / news / aggregator); score relevance against the brief. Drop junk (listicles, undated
  marketing, off-topic) — every drop with its reason, per the envelope.
