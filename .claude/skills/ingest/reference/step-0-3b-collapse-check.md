# Ingest skill, Step 0, 3b: the conversion-quality check
3b. **Conversion-quality check (converted files only).** *3b and 3c never contradict: a `COLLAPSED` here is
   authoritative on its own, a `suspect` from 3c (scope `pdf`) is authoritative on its own, and either one
   raises the `flagged:` line on the source page — 3c's line records the five measures and names `3b COLLAPSED`
   beside them when 3b fired, so the line says which check spoke; a 3c `clean` never clears a 3b `COLLAPSED`.
   Probe (b) locates the damage.* Some PDFs convert with the inter-word spaces
   stripped, so the body reads `ProximalPolicyOptimizationAlgorithms…`. The text is still readable but
   has **no word boundaries to quote**, which silently defeats research depth's verbatim-quote contract
   and makes every word-count metric wrong. One arithmetic check, no LLM read:
   ```bash
   python3 -c "
   t=open('raw/<stem>.md',encoding='utf-8',errors='replace').read()
   w=len(t.split()) or 1; c=len(t); cjk=sum(1 for ch in t if '一'<=ch<='鿿')
   print(('COLLAPSED' if c/w>50 and cjk/max(c,1)<0.10 else 'ok'), round(c/w), 'chars/word')"
   ```
   **The whole-file mean clears a partially collapsed file.** MarkItDown's table padding, reference lists
   and prompt blocks restore enough whitespace to pull the ratio back under 50 while the running prose
   stays space-stripped.
   So every converted file also takes probe (a) below, which decides; where the mean or (a) fires, run probe (b)
   for the locators:
   ```bash
   # (a) run-word probe: letter runs of 25+ with no space in them, per 1,000 words.
   python3 -c "
   import re,sys
   t=open(sys.argv[1],encoding='utf-8',errors='replace').read()
   r=len(re.findall(r'[A-Za-z]{25,}',t)); w=len(t.split()) or 1
   print(('COLLAPSED' if r>=10 and r*1000.0/w>5 else 'ok'), r, 'runs', round(r*1000.0/w,1), 'per 1k words')" "raw/<stem>.md"
   # Positive control on the same run: compare with a known-clean capture.
   # `-c` counts matching lines, not runs; confirm that the control is below the suspect input.
   grep -coE '[A-Za-z]{25,}' "raw/<a clean capture>.md"
   # (b) per-line ratio over PROSE lines only — fences, |-rows, quotes, embeds and numbered
   #     reference entries dropped, since their markup is what dilutes the whole-file mean.
   #     (Both counts sit in their own variables: a `/` straight after `)` reads as a path to the lane
   #     shell fence, which denies the whole command.)
   python3 -c "
   import re,sys
   fence=False; bt=chr(96)*3
   for n,l in enumerate(open(sys.argv[1],encoding='utf-8',errors='replace'),1):
       s=l.strip()
       if s.startswith(bt) or s.startswith('~~~'): fence = not fence; continue
       if fence or len(s)<60 or s[:1] in '|>' or s.startswith('![') or re.match(r'^\[\d+\]',s): continue
       c=len(s); w=len(s.split()) or 1
       if c/w>50: print(n, round(c/w), s[:60])" "raw/<stem>.md"
   ```
   `COLLAPSED` from **either** the mean or probe (a) → the source **cannot be research** (Depth override):
   compile at standard, say so in the Step 8 report, and offer `--agent-convert` or a different capture
   route if the owner wants it quotable.
   A high ratio with ≥10% CJK is **not** a collapse — Chinese and Japanese have no inter-word spaces, so
   word counts are meaningless there while quoting works fine. The compatibility thresholds are
   set by judgement, unmeasured for a new corpus. Review them with known clean and damaged captures.
   Probe (b) is read, never counted: glyph padding and data-URI blobs can create false positives.
