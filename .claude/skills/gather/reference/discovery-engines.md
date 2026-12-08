# Gather skill: discovery engines
- **WebSearch** per derived query, `--include`/`--exclude` mapped to allowed/blocked domains.
  Results are US-region — say so when the topic suggests non-US sources (those may need direct
  URLs or the platform engines below).
- **Platform tier** (only when `.agent-reach-on` enables it; venv-only binaries — invoke via
  `~/.agent-reach-venv/bin/<cmd>`, incl. `yt-dlp`, never a guessed path; declare the tier with
  `doctor --json`, venv on PATH): `bili search "<q>" --type video -n 5` (Bilibili) · the V2EX public API · RSS/Atom feeds
  via the tier-1 feedparser channel (`~/.agent-reach-venv/bin/python3 -c "import feedparser; …"`;
  blog/newsletter coverage). Hits are triaged identically, metadata-only.
  Default X/Reddit posture (tier 3 inactive): login-walled — locate posts via WebSearch, read via
  the tier-1 Jina channel. A 0-result or auth failure on ANY platform engine is an engine failure:
  report it, never a blank capture. Tier-3 governance: the agent-reach adoption design.
