---
name: project-paper-research
description: Find and synthesize academic papers for a project's research question or method decision.
metadata:
  category: research
  owner: crimama
  status: experimental
  version: "0.1.0"
---

# Project literature

Use the nearest relevant project index or existing bibliography when it can answer
the question. Read CLAUDE.md or LLM_WIKI.md only when the project points there for
research context; do not preload them for every request.

Prefer primary, citable papers and verify the method or evaluation beyond the title.
Use scholarly indexes for discovery. Prefer a published version when available and
label preprints. Capture title, year, venue/status, link, and relevance to the decision.

Compare actual problem settings, data, evaluation, assumptions, and evidence.
Flag limits that affect transfer to this project, such as synthetic-only evaluation,
unclear labels, or missing relevant baselines. For trajectory anomaly work, check
temporal/spatial signals, segment-level evaluation, and POI assumptions when relevant.

Give a concise synthesis for a narrow question; use a comparison table or taxonomy
for a broader survey. Distinguish paper evidence from proposed adaptations and
unverified hypotheses. Match the user's language and requested output format.
