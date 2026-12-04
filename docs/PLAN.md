# Plan

Current phase is marked **NOW**. Each phase ends in a commit. A session ends
with a handoff in `docs/handoffs/` while it still has context to spare.

## P1. Reduced baseline on the current architecture — done (2026-12-04)

Why: we need a "before" number to know whether the cheaper architecture in P2
loses review quality.

Scope, deliberately small (the full round hit the 5-hour usage limit):
- Cases: `flawed_definitions` (7 defects across all three tiers) and
  `solid_draft` (false-alarm check). `flawed_causality` is dropped from the
  baseline and kept for P3.
- Reuse the 10 outputs already written and validated in
  `tests/quality/results/r1/`. Remaining work: 11 role agents, 2 scorers.
  - flawed_definitions: advocate, challenger, methodology_reviewer, finance,
    risk_compliance, cross_lob_ba, then judge.
  - solid_draft: challenger, methodology_reviewer, finance, then judge.
- At most 4 subagents at once. If a 5-hour window runs out, stop, write a
  handoff, resume in the next window.
- Run from a fresh session, not from a long one.

Done when: `python tests/quality/run_quality.py summarize r1` prints per-role
catch rates and unsupported counts for both cases, committed.

## P2. Cheaper architecture — **NOW**

- **Quick review** (default while working): one agent reads the files once and
  reviews from three angles: data and method; logic and decision; card-business
  sense and economics. A fourth angle, risk and compliance, joins only when a
  recommendation affects customers (pricing, limits, eligibility, segmentation).
  Every point cites file and line. One angle is assigned to argue against.
- **Full panel** (before an important meeting): one evidence agent reads files
  and runs queries once and writes a facts sheet; 3 stage-appropriate roles
  read only the material plus facts sheet, no file access; Judge synthesizes.
  Panel roles may run on a cheaper model; Judge on the strong one.
- Drop the Coach pre-pass from both; fold structure checks into the logic angle
  and keep the storyline post-pass as an option.

Done when: both paths run end to end through `/rehearse`, tests pass, and the
skill documents when to use which.

## P3. Same test on the new architecture

Same two cases plus `flawed_causality`, same scorer. Compare with P1 on catch
rate by tier, unsupported points, citation rate, Judge ranking, time, and
tokens per run.

Done when: a comparison table is committed and the defaults are set from it.

## P4. Handoff scaffolding for work projects

`rehearse init` creates `PLAN.md`, `DECISIONS.md`, `handoffs/` in a project,
and `/rehearse` includes `DECISIONS.md` and the latest handoff as context.

## Done earlier

- Package installable anywhere; `rehearse init`, in-project context, review and
  grade modes, practice case, sealed key with deny rules and redaction,
  criteria-based grading with intervals, `/scenario` requirements.
