# Decisions

Why things are the way they are, so a new session does not relitigate them.
Each has a condition under which it should be revisited.

| # | Decision | Why | Revisit if |
|---|---|---|---|
| 1 | Primary runtime is Claude Code with file access, not the web app. | Review is only useful if roles can read the project's queries and data. | A chat surface gains project file access. |
| 2 | No API key needed; roles run as subagents on the subscription. | User does not want to manage keys; company laptops may not allow them. | Subscription limits make daily use impractical even after P2. |
| 3 | Consultant split into Coach (structure, every run) and Strategy Partner (market, situational). | Different jobs, different frequency. | P1/P3 shows either contributes nothing. |
| 4 | Panel outputs are structured JSON, not prose. | Report rendering and scoring need fields, not parsing. | Never, unless schemas become the bottleneck. |
| 5 | Practice answer keys are sealed (base64 + deny rules + redaction after grade). | Peeking voids the exercise; a convention alone was not enough. | — |
| 6 | Answer-key attributions are intervals with method and base months. | ~60 incremental accounts cannot support point estimates; rankings flip with base month. | Scenarios grow large enough for stable point estimates. |
| 7 | Quick review uses data/method, logic/decision, business/economics; risk only when customers are affected. | These map to where BA analysis fails; risk is situational. Judgment, not yet measured. | P3 numbers or real debriefs say otherwise. |
| 8 | Baseline before redesign, but reduced to two cases and ≤4 concurrent agents. | Need a "before" number; the full round burned the 5-hour limit. | — |
| 9 | Long sessions end in a written handoff, not compaction. | The things compaction drops (what was tried, why it failed, open decisions) are the ones needed. | — |
| 10 | Sessions and run outputs are never committed, except `tests/quality/results/`. | Work material must not leak; quality rounds use synthetic data and need to be compared later. | — |
