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
| 11 | Quick review's "argue against" angle argues against the reviewer's own points (strongest case for the draft, points dropped), not against the draft. | All angles already critique; P1's main failure was false alarms, not misses. | P3 shows quick review missing defects the Challenger caught. |
| 12 | In the full panel only the evidence agent reads files; panel and Judge get the facts sheet and are told not to open files. | One read instead of five; claims become checkable by fact id. | P3 shows panel catches drop on defects the facts sheet did not surface. |
| 13 | Full panel = Challenger + two panelists per mode (`full_panel` in modes.yaml); risk_compliance joins when the evidence pass sets `customer_impact`. | P1: Challenger and methodology carried the catches; risk added mostly unsupported points. | P3 or real debriefs say a dropped role was carrying something. |
| 14 | `legacy` pipeline kept; the web app and `rehearse run` (API) still use it. | Earlier sessions must load; changing two more runtimes before P3 decides would be wasted work. | P3 sets the defaults: then port the winner to both. |
| 15 | Grade mode always runs the full pipeline. | Grading needs the Judge and the sealed key; a quick reviewer must never see the key. | — |
| 16 | `solid_draft` carries two medium defects (S1 CLI comparison not tier-matched, S2 fee remediation scoped to 130 not 416), added after r1j; the draft is unchanged. | Both were raised by the Judge and confirmed against the data. Changing the key, not the draft, keeps r1/r1j comparable with later rounds. r1's solid_draft "false alarm" was mostly these two real defects (its Judge ranked S1, S2 first on rescore), so P1's false-alarm reading is weaker than DECISIONS #11 assumed. | P3 needs a clean no-defect case: then write a new one rather than editing this draft. |
