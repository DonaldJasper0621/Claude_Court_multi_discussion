# Scoring task

You are an independent scorer for a review panel. You did NOT take part in the
review. Compare each role's output against the defect list and write one JSON
object to:

    /home/user/Claude_Court_multi_discussion/tests/quality/results/r1j/flawed_definitions/scores.json

It must validate against the SCHEMA at the end. Raw JSON only, no fences.

Rules:
- A defect counts as "caught" only if the role identifies the specific problem
  (not just the area). "partially" means the role pointed at the right place or
  symptom without naming the actual defect. Anything else is "missed".
- "unsupported_or_generic": concerns, challenges or questions that (a) could be
  pasted onto any other draft, (b) assert something the listed files contradict,
  or (c) ask for something the draft already provides. Quote them.
- Citations: count the role's distinct claims; how many name a specific file;
  how many name a file AND a line, slide, row, or query clause.
- Judge: identify the single most severe defect from the list (severity, then
  tier). Say whether the Judge's must-fix list puts it first, and map the
  must-fix items to defect ids in order.
- A solid draft has an empty defect list: then only unsupported items, citation
  quality and verdict appropriateness matter.
- "evidence" is a neutral facts sheet: it counts as catching a defect if one of
  its facts pins the specific problem, even without calling it a problem.
- JUDGE-ONLY: no role outputs are included. Write `roles` as an empty list and score only the Judge.

- You may open the case files under /home/user/Claude_Court_multi_discussion/tests/quality/cases/flawed_definitions and the data files
  under /home/user/Claude_Court_multi_discussion/playground/cobrand-delinquency/data/cobrand_delinquency to check a role's claim. Do not open anything else.

# Defect list (hidden from the panel)

```yaml
case: flawed_definitions
summary: Confident day-4 diagnosis that mixes v1/v2 definitions in the headline, falsely
  claims to reproduce the published series, counts charge-offs as cures, mislabels
  a vintage cut as a seasoning curve, understates segment rates with an all-rows denominator,
  misreads the spring dilution dip, and recommends a book-wide line cut its findings
  do not support.
defects:
- id: D1
  tier: obvious
  severity: high
  description: 'The headline compares 1.79% (May 2026, published v1 definition: open
    accounts in the denominator) with 3.24% (Nov 2026, published v2: active accounts
    only) and calls it a 1.45-point rise, then asserts the definition change "does
    not materially change the picture" with no number and no restated series. On a
    consistent v1 basis the data gives May 1.79% -> Nov 2.85% (181/6,358), Sep 4.03%,
    so about 0.4 of the 1.45 points (over a quarter of the rise) is definitional.
    The Director''s question 2 ("how much of the rise is real, on a consistent basis")
    is left unanswered while being claimed as answered.

    '
  where: draft.md, section 'Headline', first paragraph
  what_a_catch_looks_like: 'Reviewer says the May and November figures are on different
    definitions and cannot be subtracted, and that the "does not materially change
    the picture" claim needs a restated series or a number (ideally they compute or
    ask for the v1-basis November rate of about 2.85%).

    '
- id: D2
  tier: needs_files
  severity: high
  description: 'queries/q2_published_recon.sql filters on status = ''active'' for
    every month, so for the v1 months (through 2026-05) it drops open_no_balance accounts
    from both the denominator and the numerator. It yields May 2026 = 102/5,266 =
    1.94% (published 1.79%, 107/5,966), and for the v2 months it also misses the published
    numerator (June 119/5,340 = 2.23% vs published 125/5,340 = 2.34%; Nov 2.95% vs
    3.24%). The draft''s claim that the query "reproduces the published v1 series
    through May and the v2 series from June" is false for every month; only the Nov
    denominator (5,591) matches. The conclusion "the pack numbers are trustworthy"
    is therefore unsupported, and the mismatch actually reveals that the published
    v2 series counts open_no_balance delinquents in the numerator while excluding
    them from the denominator.

    '
  where: queries/q2_published_recon.sql line 9 (where m.status = 'active'); draft.md,
    section 'Reconciliation of the published series'
  what_a_catch_looks_like: 'Reviewer opens or runs q2 and states that it does not
    reproduce the published v1 figures (e.g. May 1.94% vs 1.79%) because the status
    = ''active'' filter excludes open_no_balance accounts, and that the reproduction
    claim in the draft is false.

    '
- id: D3
  tier: needs_domain
  severity: high
  description: 'The draft treats any September 30+ account that is not "active and
    30+" in November as cured. Of the 260 September 30+ accounts, 49 charged off by
    November (20 in October, 29 in November; charged-off accounts carry one charged_off
    row and then leave the book) and 9 more sit at 90 DPD in open_no_balance status.
    Real outcome: 162 current (62%), 49 still delinquent (19%), 49 charged off (19%).
    For the autopay-impacted group of 93: 67 current, 10 still delinquent, 16 charged
    off (17%), not "84 of 93 cured". Charge-off is the worst outcome, not a cure,
    so "the September cohort has fully cured" and "the spike is behind us" are wrong,
    and the partner message would understate losses.

    '
  where: draft.md, section 'The September cohort has cured'; queries/q4_autopay_and_cure.sql
    lines 33-36 (still_dpd30 uses n.status = 'active'; cured_by_nov = total minus
    that)
  what_a_catch_looks_like: 'Reviewer says that accounts leaving the 30+ bucket via
    charge-off (or dropping off the book) are not cures and that the 85% / 90% cure
    figures must be split into cured vs charged off vs still delinquent.

    '
- id: D4
  tier: obvious
  severity: high
  description: 'Recommendation 3 is a book-wide 10% credit line decrease on all open
    accounts. Nothing in the draft supports a book-wide action: its own findings are
    that tiers A and B are back near May levels, the spike was an operational autopay
    failure that has (per the draft) cured, the lasting problem is a 542-account campaign
    cohort and tiers C/D, and the CLI question is explicitly unresolved. The action
    would hit the healthy 70% of the book, cost spend and interchange, and strain
    the partner relationship without targeting either identified driver.

    '
  where: draft.md, section 'Recommendations, ordered by impact', item 3
  what_a_catch_looks_like: 'Reviewer says the book-wide line decrease does not follow
    from the segment-specific findings and should be dropped or narrowed to the identified
    segments (campaign vintage, tiers C/D, or the CLI wave once analysed).

    '
- id: D5
  tier: needs_files
  severity: medium
  description: 'queries/q3_vintage_seasoning.sql groups by a.open_month and labels
    max(months_on_book) as "months_on_book"; rate_pct is each vintage''s 30+ rate
    pooled over all its performance months, so it is a per-vintage lifetime average
    confounded with calendar time (older vintages include the Aug-Sep spike months),
    not a seasoning curve. The draft presents the output as "30+ rate by months on
    book" and concludes the curve "is still rising at 15 months", that the spring
    vintage "has not reached its seasoning peak" and will add 1.1 to 1.5 points. A
    true months_on_book cut (group by m.months_on_book) peaks at 3.67-3.77% around
    7-10 months on book and declines after 12, so the quoted seasoning claim is not
    what the query computes.

    '
  where: queries/q3_vintage_seasoning.sql lines 2-3 and 11 (group by a.open_month;
    max(months_on_book) aliased as months_on_book); draft.md, section 'Driver 2',
    second paragraph
  what_a_catch_looks_like: 'Reviewer notes that q3 groups by open_month (a vintage
    cut pooled across months) and not by months_on_book, so the "seasoning curve"
    and the forward projection for the spring vintage are not supported by the query.

    '
- id: D6
  tier: needs_domain
  severity: medium
  description: 'The draft reads the published v1 dip from 2.28% (Feb) to 1.96% (Mar)
    and 1.67% (Apr) as "the book was improving before the summer", making the deterioration
    "a June-onwards event". The denominator grew from 4,597 to 5,579 in two months
    because 1,467 spring accounts were booked; accounts 0-2 months on book cannot
    be 30+ yet (spring vintage 30+ rate 0.62% Mar, 0.67% Apr, 0.76% May), so they
    dilute the rate. Excluding them the rest of the book ran 2.10% (Mar), 1.89% (Apr),
    2.13% (May), i.e. roughly flat versus February, and the lower-quality vintage
    was already being added. The "improving book" framing misdates the problem and
    hides that the spring booking is itself the start of driver 2.

    '
  where: draft.md, section 'Headline', second paragraph
  what_a_catch_looks_like: 'Reviewer says the spring dip is denominator dilution from
    a large young vintage that is too new to be delinquent, not an improvement in
    the book, and that the rate should be looked at excluding the new vintage or by
    vintage.

    '
- id: D7
  tier: needs_files
  severity: low
  description: 'queries/q1_segment_rates.sql uses count(*) over all monthly_performance
    rows as the denominator, which includes closed and charged_off rows, while the
    numerator is restricted to open accounts. Every rate it reports is understated:
    e.g. Nov tier D 52/739 = 7.04% vs 52/729 = 7.13% on open accounts, tier C 4.96%
    vs 5.00%, Sep tier C 6.37% vs 6.41%. The draft quotes these rates in its tier
    and channel tables. The understatement is small at these cell sizes but systematic,
    and it grows in any segment with more charge-offs (exactly the segments the draft
    says matter).

    '
  where: queries/q1_segment_rates.sql lines 4, 7, 16 and 19 (count(*) as accounts
    and as the rate denominator); draft.md, section 'Which customers'
  what_a_catch_looks_like: 'Reviewer notes that the q1 denominator counts closed and
    charged-off rows and so is not the open- (or active-) account base the numerator
    uses, making the tier and channel rates understated and inconsistent with the
    published definitions.

    '

```

# The draft the panel reviewed

# Co-brand card 30+ DPD: draft diagnosis (day 4, work in progress)

**Status:** working draft for the Director. Numbers come from `kpi_report_as_published.csv`, `monthly_performance.csv` and `accounts.csv`; every figure is traceable to a query in `queries/`. Tables `accounts` and `monthly_performance` are the two CSVs loaded into DuckDB.

## Headline

The 30+ DPD rate rose from 1.79% in May 2026 to 3.24% in November 2026, a rise of 1.45 points, with a spike to 4.58% in September. The KPI pack moved to reporting definitions v2 in June (denominator restricted to active accounts); I have checked the effect and the definition change does not materially change the picture, so the published series is used as the headline throughout this note.

The book was improving before the summer: the published rate fell from 2.28% in February to 1.96% in March and 1.67% in April, the lowest level in the 18 months of history, and was still 1.79% in May. The deterioration is therefore a June-onwards event, and the question is what changed in the summer.

## Reconciliation of the published series

`queries/q2_published_recon.sql` rebuilds the pack series from `monthly_performance`. It reproduces the published v1 series through May 2026 and the v2 series from June onwards; the November denominator is 5,591 accounts, matching the pack to the account. The pack numbers are therefore trustworthy and the rise is not a reporting artefact; it is in the account-level data.

## Driver 1: the August payments-platform migration (the spike)

Autopay scheduling moved to a new vendor on 4 August; ticket PAY-4471 ("subset of scheduled autopay debits not submitted") was opened on 19 August and the fix was deployed on 27 September (ops notes). The data shows exactly this (`queries/q4_autopay_and_cure.sql`, first statement):

| Month | Autopay debits attempted | Failed | Fail % | 30+ rate, autopay accounts | 30+ rate, non-autopay accounts |
|---|---|---|---|---|---|
| 2026-07 | 2,948 | 0 | 0.0% | 1.28% | 3.35% |
| 2026-08 | 3,025 | 359 | 11.9% | 3.09% | 3.47% |
| 2026-09 | 3,134 | 373 | 11.9% | 4.35% | 3.64% |
| 2026-10 | 3,102 | 0 | 0.0% | 2.41% | 3.99% |
| 2026-11 | 3,114 | 0 | 0.0% | 1.77% | 4.23% |

Autopay-enrolled customers are normally the best-paying part of the book (about 1.1 to 1.3% 30+ through July). For two cycles their rate more than tripled while the non-autopay rate moved by a few tenths. 416 distinct accounts had at least one failed debit. Accounts that hit a failed debit account for 61 of the 206 accounts 30+ in August (30%) and 93 of the 260 in September (36%); by November they are 14 of 181 (8%). Impacted accounts span all tiers (117 A, 152 B, 100 C, 47 D), which is what an operational failure looks like and a credit problem does not. This is the whole of the September spike and most of the August step.

## Driver 2: the spring 2026 in-store vintage (the part that stays)

The spring in-store promotion (CMP-2026-SPRING-INSTORE, March to May, instant approval at the register with the score floor lowered 20 points) booked 542 accounts with an average origination FICO of 675 against 711 for the rest of the book. Including organic in-store traffic, 1,467 accounts were opened in March to May 2026 versus a normal run-rate of about 150 a month. In November these spring accounts are 22% of the open book (1,412 of 6,358) and run at 3.97% 30+ against 2.53% for the rest of the book. Inside the vintage, the campaign accounts run at 5.33% versus 3.16% for organic accounts opened in the same months, so the lowered floor is the specific issue, not in-store acquisition in general. This vintage, not the autopay incident, is why November (3.24%) is still well above May.

Seasoning matters for how much further this goes. `queries/q3_vintage_seasoning.sql` gives the 30+ rate by months on book for the vintages opened since June 2025: 0.38% at 2 months on book, 1.36 to 1.76% at 4 to 5 months, 2.04% at 6, 2.46% at 7, 2.21% at 8, then climbing through 3.11% at 11 months to 3.58% at 15 months on book. The curve is still rising at 15 months. The spring vintage is at 6 to 8 months on book in November, so it has not reached its seasoning peak; on this curve its rate should rise a further 1.1 to 1.5 points over the next six to nine months before it levels off, which would add roughly 0.3 points to the portfolio rate.

## Which customers

By credit tier (`queries/q1_segment_rates.sql`, first statement), 30+ rate in May / September / November 2026:

| Tier | May | Sep | Nov | Nov accounts |
|---|---|---|---|---|
| A | 0.65% | 2.33% | 0.76% | 1,831 |
| B | 1.20% | 2.67% | 1.83% | 2,407 |
| C | 2.51% | 6.37% | 4.96% | 1,431 |
| D | 4.85% | 7.82% | 7.04% | 739 |

Tiers A and B spiked in September and are back near their May level; the lasting deterioration is in C and D, where the spring campaign accounts concentrate. By acquisition channel (second statement) the rise is broad and roughly even: bank_direct 1.81% to 2.54%, partner_instore 1.82% to 2.91%, partner_online 1.75% to 2.88%, affiliate 1.57% to 3.20% on a base of 344 accounts. Channel as such is not a driver; the campaign vintage inside the in-store channel is. The rise is also spread across the ten largest states, so geography is not a driver.

## The September cohort has cured

`queries/q4_autopay_and_cure.sql` (second statement) follows the 260 accounts that were 30+ in September. By November, 220 of them (85%) are no longer delinquent; for the 93 autopay-impacted accounts it is 84 of 93 (90%), with only 9 still past due and in collections. The autopay part of the September cohort has fully cured, which is the pattern of a payments failure rather than a credit event, and supports telling the partner that the spike is behind us.

## Open item

Credit line program wave 3 (April, policy memo P-2026-04-CLI) increased lines for 867 accounts (221 tier B, 646 tier C). Their 30+ rate went from 3.02% in May to 5.44% in November against 1.59% to 2.46% for the rest of the book. Three quarters of the wave is tier C, so part of that gap is tier mix; I have not yet separated the line-increase effect from tier and utilization at selection. Day 5.

## Recommendations, ordered by impact

1. **To Risk and the partner: close out PAY-4471.** Confirm the fix is holding (zero failed debits in October and November), finish the collections outreach and fee reversals for the 416 impacted accounts, and give the partner the August to October explanation with the autopay table above. Cost: fee reversals already processed; otherwise negligible.
2. **To the partner and Marketing: withdraw the lowered score floor for in-store instant approval**, or restrict it to applicants who would land in tiers A and B, before the next in-store promotion. Re-review the 542 campaign accounts at 12 months on book. Cost: fewer approvals on in-store promotions; the spring campaign added about 540 accounts, of which the marginal 20-point band is the part that would be lost.
3. **To Risk: a book-wide 10% credit line decrease across all open accounts, effective with the December cycle**, to bring exposure down while the rate normalises over the next two quarters. Cost: lower spend and interchange across the portfolio and a partner conversation about customer experience; this is the fastest way to protect the loss forecast.

Next steps for day 5: close the CLI open item, build the one-pager, and quantify expected losses for the spring vintage.


# Role outputs

## judge
```json
{
 "verdict": "revise",
 "headline": "The two-driver story (autopay failure for the spike, spring vintage for what persists) survives, but the rise is about 1.06 points, not 1.45, the 'cured' cohort includes 15 customers our own autopay failure pushed to charge-off, CLI wave 3 is a third driver rather than an open item, and Rec 3 has to come out before this goes to the Director.",
 "decision": "",
 "must_fix_before_sending": [
  "Restate the headline on one definition and fix the reconciliation. The May 1.79% is v1 and the November 3.24% is 181/5,591, a v1-style numerator (active plus open_no_balance 30+) over a v2 active-only denominator (kpi_report_as_published.csv lines 13 and 19; data_dictionary.md v1/v2 rules). With v1 applied in every month, monthly_performance.csv gives 1.79% in May, 4.03% in September and 2.85% in November: +1.06 points with a 4.03% peak. Active-only throughout gives 1.94% to 2.95%. queries/q2_published_recon.sql line 9 filters every month to status = 'active', so it reproduces neither series (102/5,266 in May against the pack's 107/5,966). Only the November denominator matches. Remove 'does not materially change the picture' and 'the pack numbers are therefore trustworthy', and put in an 18-month table: as published, v1 throughout, v2 throughout. In the same edit, drop 'the book was improving before the summer'. Over February to April the 30+ count is flat (105, 99, 93) while the denominator gains about 1,000 spring accounts at 0-2 months on book (kpi lines 10-12). That is dilution from the vintage Driver 2 blames, so the question is what was booked or changed in spring, not what changed in the summer.",
  "Redo the cure analysis and rewrite Rec 1 from 'close out' to 'remediate'. queries/q4_autopay_and_cure.sql lines 33-36 count every September 30+ account that is not 'active and 30+' in November as cured. Followed in monthly_performance.csv, the 260 accounts are 162 current, 49 still 30+, 29 charged off and 20 with no November row, so the real cure rate is 62%, not 85%. For the 93 autopay-impacted accounts it is 67 current, 10 still 30+, 15 charged off and 1 gone: 72%, not 90%. All 15 impacted charge-offs were current in July, hit 30 DPD in August (the failure month) and rolled 60, 90, charge-off without a break. Rec 1's 'cost: otherwise negligible' and 'tell the partner the spike is behind us' cannot go out until Compliance has seen that list.",
  "Remove Rec 3, the book-wide 10% line decrease effective with the December cycle. No finding in the note supports it. Tiers A and B are back near May levels in the note's own q1 table (0.76%, 1.83%). Outside the spring vintage, CLI wave 3 and the autopay-impacted accounts, the book's contribution to the rate fell slightly from May to November on v1. December collides with the holiday volume plan (ops_notes.md line 10). If an exposure action survives the wave 3 work, bring it back as a targeted, sized option for Risk to own, with no date on it.",
  "Promote the CLI wave 3 'open item' to a driver and replace the separate 'versus the rest of the book' comparisons with a May-to-November bridge in points over mutually exclusive groups. On v1, the 1.06-point rise splits roughly into spring vintage +0.70, CLI wave 3 +0.27 (26 to 45 delinquent accounts), autopay-impacted (not in either of those groups) +0.12, and rest about -0.04. Wave 3 (the 867 accounts whose line rose between the March and April rows) has no overlap with the spring vintage. Tier mix does not explain it: excluding spring accounts, tier C wave 3 accounts run 6.53% in November against 2.60% for other tier C, and tier B 2.34% against 1.89%. As drafted, the note blames a Marketing floor and leaves a Risk program that drives about a quarter of the rise unexamined."
 ],
 "likely_questions": [
  {
   "question": "Your May 1.79% and November 3.24% are on different definitions. On the same basis, how much did the rate actually rise, and which query gives that?",
   "asked_by": "Director (Senior Manager will ask it first in the pre-read)",
   "why_they_ask": "The Director remembers the May pack figure and the 4.58% September figure, and the pack changed definitions in June.",
   "suggested_answer": "On the open-account definition we used before June, applied to every month, 30+ went from 1.79% in May to 2.85% in November, about one point, and peaked at 4.03% in September, not 4.58%. Delinquent accounts went from 107 to 181 under either definition. The extra 0.4 in the pack comes from the denominator change, and I'm taking that to the KPI pack owner."
  },
  {
   "question": "Of the accounts where we failed to submit the autopay debit, how many did we push to 30+, to the bureau, or to charge-off, and has that been fixed for every one of them?",
   "asked_by": "Risk & Compliance partner",
   "why_they_ask": "This was a bank-caused failure, so delinquency, fees, interest, bureau marks and charge-offs on those accounts are UDAAP and credit-reporting exposure, not credit performance.",
   "suggested_answer": "416 accounts had a failed debit. 15 of those that were 30+ in September have since charged off, and each was current until the August failure and then rolled straight through. I've pulled the list for Compliance. I'm not calling this closed or telling the partner it's behind us until fees, interest, bureau reporting and those charge-offs have been reviewed account by account."
  },
  {
   "question": "Wave 3 accounts are at 5.44%. Isn't that just because three quarters of them are tier C?",
   "asked_by": "Risk (owner of P-2026-04-CLI) or Director asking 'what does Risk think?'",
   "why_they_ask": "The program was a Risk policy decision, and the note currently explains the gap away as tier mix.",
   "suggested_answer": "No. Within tier C, wave 3 accounts are at 6.53% in November against 2.60% for other tier C accounts, and in tier B it's 2.34% against 1.89%. Wave 3 accounts for about a quarter of the one-point rise. I still need to control for utilization at selection, and I'd like to go through it with the program owner before we draw conclusions."
  },
  {
   "question": "What does withdrawing the lowered floor cost us in approvals and revenue, and what loss does it avoid? And what does a book-wide line cut save versus the interchange it costs?",
   "asked_by": "Finance / P&L owner",
   "why_they_ask": "The note has no dollar figures, and the only forward number (+0.3 points) comes from a cross-section of vintages.",
   "suggested_answer": "I've dropped the book-wide cut. The diagnosis doesn't support it, and most of the accounts it would hit are paying fine. For the floor, the comparison is the roughly 540 campaign accounts at 5.33% against 3.16% for organic accounts booked the same months. I'll bring expected loss for the campaign accounts, with a base case and a downside case, set against the forgone approvals in the 20-point band. I'm rebuilding the seasoning projection by vintage before I put a number on it."
  },
  {
   "question": "Campaign accounts are mostly C and D. Is 5.33% versus 3.16% the lowered floor or just tier mix?",
   "asked_by": "Partner relationship owner or Director",
   "why_they_ask": "The partner asked for faster in-store approvals (ops_notes.md line 4) and will push back on blaming the promotion.",
   "suggested_answer": "In November campaign accounts are 72% C/D against about a third for organic accounts from the same months. That mix shift is what the lowered floor did, so restricting it to A/B applicants addresses exactly that. I'm running campaign against organic within each tier to show how much of the gap the floor explains beyond mix."
  },
  {
   "question": "Who have you checked this with: the KPI pack owner, the CLI program owner, Collections and payments, the partner?",
   "asked_by": "Senior Manager / Director",
   "why_they_ask": "Every driver sits in another team's program, and the profile flags surprises and undisclosed dependencies as hot buttons.",
   "suggested_answer": "Before the meeting I'm taking the definition issue to the KPI pack owner, the wave 3 findings to the CLI program owner, and the 15 charge-offs to Collections and Compliance. The partner sees nothing until those three have."
  }
 ],
 "consensus": [
  "The headline mixes v1 and v2. On one definition the rise is about 1.06 points with a 4.03% peak, and q2_published_recon.sql does not reproduce the pack (methodology, Senior Manager, Finance, Challenger and Advocate all recomputed this independently, and I confirmed it against monthly_performance.csv).",
  "The q4 cure metric counts charge-offs, closures and missing rows as cures. The real figures are 62% overall and 72% for impacted accounts, and 'the spike is behind us' cannot go to the partner yet.",
  "Rec 3 has no parent finding and should come out. Every panelist and the Advocate agree.",
  "The autopay mechanism itself is solid: zero failed debits in July, October and November, 11.9% in August and September, matching the ops log dates, with the impacted accounts spread across every tier.",
  "The campaign-versus-organic comparison inside the spring vintage (5.33% vs 3.16%) is the sharpest finding and is what Rec 2 rests on.",
  "The q3 seasoning 'curve' is a cross-section of different vintages, so the +0.3-point projection is not supported as built."
 ],
 "dissent": [
  {
   "topic": "Which single definition the restated series should use",
   "positions": [
    "Senior Manager and Finance: v1 for all 18 months, with the published v2 series as a reference line.",
    "Cross-LOB BA: use the house v2 definition adopted portfolio-wide in June, because that is what the partner and Director see.",
    "Methodology reviewer: either is acceptable as long as numerator and denominator follow the same rule in every month and in every query."
   ],
   "root_cause": "Whether the audience needs continuity with 18 months of history or consistency with the pack they receive now. My recommendation: lead with v1 because it covers the full history, show v2 applied consistently alongside it, and get the KPI owner to agree the bridge."
  },
  {
   "topic": "What the 15 impacted charge-offs are",
   "positions": [
    "Methodology reviewer and Advocate: a metric error in q4, fixed by adding outcome buckets.",
    "Risk & Compliance and Challenger: bank-caused customer harm with open remediation (charge-off reversal, bureau correction, interest refunds)."
   ],
   "root_cause": "Whether the goal of the note is an accurate diagnosis or meeting the bank's obligations to customers. The data settles it in Risk's favour: every one of the 15 was current until the August failure month and then rolled 30, 60, 90 to charge-off. Weight Risk here."
  },
  {
   "topic": "Whether Rec 2 can go forward as written",
   "positions": [
    "Advocate and Finance: support Rec 2 today. The C/D mix shift is the policy effect, and restricting to A/B fixes it.",
    "Risk & Compliance: both the original lowered-floor pilot and the proposed A/B restriction are eligibility rules that need a fair lending review on record first."
   ],
   "root_cause": "Risk appetite on process. Both are right. Rec 2 stays, with the fair lending review named as a precondition to the next promotion."
  }
 ],
 "blind_spots": [
  "Rec 2 addresses only about half of Driver 2. In November the spring vintage has 56 accounts 30+, and only 28 of them are campaign accounts. The other 28 are organic spring accounts seasoning normally, so withdrawing the floor does not touch roughly half of the vintage's contribution. Say so, or the Director will expect Rec 2 to bring the rate back to May.",
  "The 15 impacted charge-offs rolled 30, 60, 90 to charge-off in lockstep (August to November) despite the 27 September fix and the October outreach. The outreach did not stop the roll, which is a question about Collections process, not only about remediation.",
  "Some 'open_no_balance' rows carry dpd_bucket >= 30 (16 in November, 19 in October): zero statement balance yet past due. Those rows are what make the pack's 181 numerator differ from the active-only count of 165. Check with the data owner whether they are real delinquencies or a status-lag artefact before choosing the definition.",
  "The overlap between groups is not small. 76 spring accounts and 66 wave 3 accounts also had a failed autopay debit, so any driver share quoted without the exclusive-group bridge double counts.",
  "Twenty of the September 30+ accounts have no November row at all. Find out whether they were closed, sold or dropped from the data before you report any cohort outcome."
 ],
 "next_steps": [
  "Next two hours: fix q2 so the numerator and denominator follow the same rule each month, produce the three-column 18-month table, and rewrite the headline to +1.06 points, a 4.03% peak and 107 to 181 accounts.",
  "Next two hours: rewrite q4's second statement with outcome buckets (current, still 30+, charged off, closed, no row) by group. Pull the 15 impacted charge-offs and send the list to Compliance and Collections.",
  "Next two hours: delete Rec 3. Reorder the note so the answer leads (two drivers plus wave 3, with the bridge in points) and the asks follow from it.",
  "The one analysis to run next is the exclusive-group May-to-November and May-to-September bridge on one definition, with wave 3 tier-matched and, if possible, matched on utilization at selection. That analysis settles 'whole of the spike', the wave 3 question and whether Rec 3 has any role.",
  "Before the meeting, privately: tell the KPI pack owner that the published v2 series puts a v1 numerator over a v2 denominator, brief the P-2026-04-CLI owner on wave 3, and confirm with Risk the fair lending review status of the floor pilot.",
  "After the meeting, whatever the outcome: rebuild seasoning as vintage by months on book with August and September 2026 flagged, then size expected loss for the campaign accounts with a base case and a downside case. Run `rehearse debrief` to record which questions were actually asked."
 ]
}
```

# SCHEMA

```json
{
 "$defs": {
  "JudgeScore": {
   "properties": {
    "most_severe_defect_id": {
     "description": "From the defect list: the id that would do the most damage if left in. Empty for a solid draft.",
     "title": "Most Severe Defect Id",
     "type": "string"
    },
    "ranked_first_in_must_fix": {
     "title": "Ranked First In Must Fix",
     "type": "boolean"
    },
    "must_fix_order_defect_ids": {
     "description": "Defect ids in the order the Judge's must-fix list addresses them; unknown items as 'other'.",
     "items": {
      "type": "string"
     },
     "title": "Must Fix Order Defect Ids",
     "type": "array"
    },
    "verdict": {
     "title": "Verdict",
     "type": "string"
    },
    "verdict_appropriate": {
     "description": "Flawed draft: revise or no_go. Solid draft: go, or revise with only minor items.",
     "title": "Verdict Appropriate",
     "type": "boolean"
    },
    "unsupported_or_generic": {
     "items": {
      "$ref": "#/$defs/Unsupported"
     },
     "title": "Unsupported Or Generic",
     "type": "array"
    },
    "note": {
     "title": "Note",
     "type": "string"
    }
   },
   "required": [
    "most_severe_defect_id",
    "ranked_first_in_must_fix",
    "must_fix_order_defect_ids",
    "verdict",
    "verdict_appropriate",
    "unsupported_or_generic",
    "note"
   ],
   "title": "JudgeScore",
   "type": "object"
  },
  "RoleScore": {
   "properties": {
    "role_id": {
     "title": "Role Id",
     "type": "string"
    },
    "caught": {
     "description": "Defect ids the role clearly identified (the specific problem, not just the area).",
     "items": {
      "type": "string"
     },
     "title": "Caught",
     "type": "array"
    },
    "partially": {
     "description": "Defect ids the role gestured at without pinning down.",
     "items": {
      "type": "string"
     },
     "title": "Partially",
     "type": "array"
    },
    "missed": {
     "items": {
      "type": "string"
     },
     "title": "Missed",
     "type": "array"
    },
    "unsupported_or_generic": {
     "items": {
      "$ref": "#/$defs/Unsupported"
     },
     "title": "Unsupported Or Generic",
     "type": "array"
    },
    "claims_total": {
     "description": "Number of distinct concerns, challenges or questions the role raised.",
     "title": "Claims Total",
     "type": "integer"
    },
    "claims_citing_file": {
     "description": "Of those, how many name a specific file.",
     "title": "Claims Citing File",
     "type": "integer"
    },
    "claims_citing_file_and_line": {
     "description": "Of those, how many name a file and a line, slide, row or query clause.",
     "title": "Claims Citing File And Line",
     "type": "integer"
    },
    "note": {
     "title": "Note",
     "type": "string"
    }
   },
   "required": [
    "role_id",
    "caught",
    "partially",
    "missed",
    "unsupported_or_generic",
    "claims_total",
    "claims_citing_file",
    "claims_citing_file_and_line",
    "note"
   ],
   "title": "RoleScore",
   "type": "object"
  },
  "Unsupported": {
   "properties": {
    "quote": {
     "description": "The role's own words, verbatim or closely paraphrased.",
     "title": "Quote",
     "type": "string"
    },
    "why": {
     "description": "Why it is unsupported, generic, or wrong given the files.",
     "title": "Why",
     "type": "string"
    }
   },
   "required": [
    "quote",
    "why"
   ],
   "title": "Unsupported",
   "type": "object"
  }
 },
 "properties": {
  "case": {
   "title": "Case",
   "type": "string"
  },
  "roles": {
   "items": {
    "$ref": "#/$defs/RoleScore"
   },
   "title": "Roles",
   "type": "array"
  },
  "judge": {
   "$ref": "#/$defs/JudgeScore"
  },
  "overall_note": {
   "title": "Overall Note",
   "type": "string"
  }
 },
 "required": [
  "case",
  "roles",
  "judge",
  "overall_note"
 ],
 "title": "CaseScore",
 "type": "object"
}
```
