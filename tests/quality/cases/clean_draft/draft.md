# Co-brand 30+ DPD: how much of the rise is real, and where it sits (day 6 working note)

**To:** Director, Co-brand Card Portfolio. **From:** BA. **Date:** 2026-11-26.
**Scope:** brief questions 2 and 3, plus the size of the September autopay incident. Question 1 (causes) and question 4 (costed actions) are not answered here; see section 5. Every table names its query in `queries/`; differences in pp are taken between the two-decimal rates shown.

## Headline

- **On one definition the rate rose from 1.79% (May) to 2.85% (November), +1.06 pp, not +1.45 pp.** The other 0.39 pp is the June reporting change. The pack's 30+ counts are right in every month; only the denominator changed.
- **Most of the September spike is our own payments incident.** 30+ accounts rose by 122 from July to September. 88 of that rise (from 5 to 93) is in accounts whose autopay debits failed during the payments migration. 416 customers were affected; all need remediation, and 17 have charged off.
- **The rise is not book-wide.** 42 of the 74 additional 30+ accounts (May to November) are accounts opened March to May 2026 that were not hit by the incident. Matched on tier and months on book, the organic spring accounts run in line with earlier vintages overall (98 account-months at 30+ against 101.7 expected) and the campaign accounts below them (73 against 100.8). The spring in-store campaign's higher rate comes from its tier mix (72% C/D, booked under our expanded pilot approval policy), not from weaker customers within a tier.
- **In accounts opened before March 2026, the change is in one place:** tier C accounts that received the April line increase (23 to 38 accounts 30+). The rest of that book went from 72 to 68. Whether the increase caused this is still open.

## 1. One definition, reconciled to the pack (`q1_consistent_series.sql`)

**Definition used throughout:** accounts at 30+ DPD (`dpd_bucket >= 30`) among open accounts (`active` + `open_no_balance`), divided by open accounts. This is the pack's v1 definition. I use it because it reproduces the published v1 figure exactly in all 12 v1 months. Its numerator also equals the published numerator in all 18 months. The published v2 figure is that same numerator divided by active accounts only, and q1 reproduces all six v2 months that way.

| Month | Published | Pub. definition | 30+ accts | Open accts | Consistent rate | Sensitivity: 30+ active / active |
|---|---|---|---|---|---|---|
| 2025-11 | 2.38 | v1 | 101 | 4,243 | 2.38 | 2.66 |
| 2026-02 | 2.28 | v1 | 105 | 4,597 | 2.28 | 2.42 |
| 2026-04 | 1.67 | v1 | 93 | 5,579 | 1.67 | 1.83 |
| 2026-05 | 1.79 | v1 | 107 | 5,966 | 1.79 | 1.94 |
| 2026-06 | 2.34 | v2 | 125 | 6,072 | 2.06 | 2.23 |
| 2026-07 | 2.53 | v2 | 138 | 6,201 | 2.23 | 2.33 |
| 2026-08 | 3.70 | v2 | 206 | 6,318 | 3.26 | 3.59 |
| 2026-09 | 4.58 | v2 | 260 | 6,452 | 4.03 | 4.37 |
| 2026-10 | 3.54 | v2 | 199 | 6,408 | 3.11 | 3.21 |
| 2026-11 | 3.24 | v2 | 181 | 6,358 | 2.85 | 2.95 |

- **Definition effect.** Published May to November is +1.45 pp. On the consistent basis it is +1.06 pp, so 0.39 pp is definitional. In June alone the pack shows +0.55 pp (1.79 to 2.34), but only +0.27 pp (to 2.06) is on a consistent basis.
- **The published v2 figure mixes two populations.** Its numerator includes 30+ accounts with a zero statement balance (16 in November), and its denominator excludes them. A fully active-only basis gives 1.94% to 2.95% (+1.01 pp), which tells the same story as the consistent column.
- **May is a low base.** In May, 1,455 of the 5,966 open accounts had been open 0 to 2 months, and few of them were 30+ (6 of 514 campaign and 5 of 865 organic accounts not hit by the incident; q3). The February-to-April dip (2.28% to 1.67%) comes from this growth plus a small fall in 30+ accounts: open accounts grew from 4,597 to 5,579, while 30+ accounts went from 105 to 93. Against the same month last year the change is 2.38% to 2.85% (+0.47 pp).

## 2. The September autopay incident (`q2_autopay_incident.sql`)

There were 732 failed autopay debits: 359 in August and 373 in September. In the other 16 months there were none. They fell on 416 accounts, and 316 of those failed in both months. Every one of the 732 had `payment_received = 0`, so the minimum went unpaid. The timing matches ops ticket PAY-4471 (migration on 4 Aug, fix on 27 Sep). The data cannot tell a debit that was not submitted from one that was rejected. But there were no failures in any other month, so I treat all 416 accounts as affected.

| Month | 30+ accts, all | of which incident accounts | Other accounts: 30+ / open | Other accounts' rate |
|---|---|---|---|---|
| 2026-05 | 107 | 1 | 106 / 5,581 | 1.90 |
| 2026-07 | 138 | 5 | 133 / 5,801 | 2.29 |
| 2026-08 | 206 | 61 | 145 / 5,907 | 2.45 |
| 2026-09 | 260 | 93 | 167 / 6,038 | 2.77 |
| 2026-10 | 199 | 38 | 161 / 5,996 | 2.69 |
| 2026-11 | 181 | 14 | 167 / 5,961 | 2.80 |

- From July to September, 30+ accounts rose by 122. Incident accounts were 88 of those (5 to 93) and all other accounts 34 (133 to 167). In September, incident accounts held 93 of the 260 30+ accounts.
- The November count understates the harm. Charged-off accounts leave the 30+ count, and 15 of November's 29 charge-offs were incident accounts.
- **Who was harmed.** All 416 accounts missed a payment that we failed to collect, so all 416 are in scope for reversing fees and interest, not only those that reached 30+. Of the 416:
  - 130 reached 30+ between August and November (126 were current in July, 2 were already 30+ in July, and 2 opened in August or September). These are the accounts to check for bureau reporting.
  - 17 have charged off: 1 in August, 1 in October and 15 in November. 15 of the 17 were current in July, with $40,031 of balance at charge-off.
  - 14 are still 30+ in November.
- **No sign of a wider affected group.** In every month from May to November, between 23 and 42 autopay-enrolled accounts had a minimum due but no debit scheduled. There was no rise in August or September, and only 0 to 3 of them a month left the minimum unpaid.

## 3. Where the rise sits (`q3_where_the_rise_sits.sql`)

The five groups below do not overlap and together cover every open account. Their counts add up to the q1 totals in each month shown.

| Group | May: 30+ / open | May rate | Sep 30+ | Nov: 30+ / open | Nov rate | Change in 30+ accts |
|---|---|---|---|---|---|---|
| 1 Incident accounts (any vintage) | 1 / 385 | 0.26 | 93 | 14 / 397 | 3.53 | +13 |
| 2 Opened Mar-May 2026, spring in-store campaign | 6 / 514 | 1.17 | 15 | 27 / 500 | 5.40 | +21 |
| 3 Opened Mar-May 2026, organic | 5 / 865 | 0.58 | 27 | 26 / 838 | 3.10 | +21 |
| 4 Opened before Mar 2026 | 95 / 4,202 | 2.26 | 117 | 106 / 4,030 | 2.63 | +11 |
| 5 Opened Jun-Sep 2026 | 0 / 0 | n/a | 8 | 8 / 593 | 1.35 | +8 |
| Total | 107 / 5,966 | 1.79 | 260 | 181 / 6,358 | 2.85 | +74 |

**The spring vintage is ageing in line with its tier mix** (`q4_spring_vintage_by_tier.sql`). The campaign booked 392 of its 542 accounts in tiers C/D (72%), compared with 293 of 925 organic spring accounts (32%). Within each tier, average origination FICO differs by at most 4 points between the two (C is 673 for both; D is 638 for the campaign against 639 for organic). In-store accounts booked outside the campaign were 31.0% C/D before March 2026 and 33.7% from June to September 2026. The table below gives the 30+ rate at 4 to 6 months on book, the ages every spring account has reached by November, counted over account-months, with incident accounts excluded.

| Tier | Spring campaign | Spring organic | Opened Jun 2025-Feb 2026 |
|---|---|---|---|
| A | 0.00 (0 / 90) | 1.19 (8 / 675) | 0.55 (6 / 1,088) |
| B | 1.45 (5 / 345) | 1.60 (17 / 1,064) | 2.31 (30 / 1,299) |
| C | 2.99 (17 / 568) | 4.36 (23 / 527) | 3.39 (26 / 768) |
| D | 4.68 (24 / 513) | 8.07 (23 / 285) | 7.76 (27 / 348) |

The campaign is below both comparison groups in every tier. The organic spring accounts are above the earlier vintages in tiers A (+0.64 pp, 8 against 6 events), C (+0.97 pp) and D (+0.31 pp) and below them in B. To use all observed months without favouring younger ages, q4 (b2) gives each spring account-month the earlier vintages' rate for its tier and exact month on book: organic spring has 98 account-months at 30+ against 101.7 expected (A 10 vs 6.7, B 23 vs 33.2, C 30 vs 28.1, D 35 vs 33.6), the campaign 73 against 100.8, below in every tier. Event counts per cell run from 0 to 40, and the calendar windows differ. So the spring vintage as a whole is not running worse than its tier at its age; the organic tier A and C cells are slightly above and too small to read either way. It does not show that the campaign is better.

The same holds in the November cross-section (q4, third statement). If each campaign tier ran at the organic rate for that tier, the campaign would have 28.7 accounts at 30+; it has 27. The one tier where the campaign is above organic is C, at 10 of 187 against 8 of 173. The campaign's 5.40% against 3.10% for organic accounts is therefore a difference in tier mix. That mix was booked under our own expanded approval policy (`campaigns.csv`: score floor lowered 20 points for in-store applicants).

**Accounts opened before March 2026** (`q5_seasoned_book_tier_cli.sql`, incident accounts excluded). The +11 net change splits by tier as follows: A −3, B +6, C +15, D −7. All of tier C's +15 is in the tier C accounts that received the April line increase (594 open in May). These went from 23 to 38 30+ accounts (3.87% to 6.69%). The rest of this book went from 72 to 68 (2.00% to 1.96%). No other line change appears anywhere in the data. That split is by an event: the increase went only to tier B and C accounts that were current in March (q5, statement a2). So it locates the change but does not measure an effect of the program. Tier C accounts that were current in March and did not get the increase went from 3 to 8 (1.15% to 3.21%). That comparison rests on 8 events, and the program's eligibility rules are not in the dataset. By acquisition channel, the change in this book is between −1 accounts (in-store) and +8 (online) per channel (q3, second table).

## 4. Recommendations

1. **Report the consistent series** from June 2025, with a definition footnote, and use 1.79% to 2.85% with the partner rather than 3.24%. Ask reporting to make the v2 numerator and denominator match. *Owner:* portfolio reporting. *Cost:* reporting effort only.
2. **Remediate all 416 incident accounts:**
   - Reverse the fees and interest that arose from the August and September missed payments.
   - Correct bureau reporting for the 130 that reached 30+. The 2 that were already 30+ in July need a month-by-month check.
   - Review the 17 charge-offs, starting with the 15 that were current in July.
   - Keep incident-period delinquency out of line management and behaviour scores for these accounts.
   - Reconcile all of this against the October fee reversals in the ops notes.

   *Owner:* Operations with Compliance. *Cost:* needs the fee ledger, which is not in this dataset.
3. **Partner message, as far as this note goes:**
   - Most of the September spike (88 of the 122-account rise) was our payments incident. It has been fixed and is being remediated.
   - The spring in-store campaign accounts perform at or better than their tier at their age. Their higher rate reflects the tier mix we approved under our pilot policy.
   - Nothing here supports saying the partner's customers are weaker.
4. **No book-wide credit action on this evidence.** Outside the incident accounts and the 2026 vintages, the only concentration is in tier C accounts that received the April increase. Hold any action on them until the driver note tests the program effect. Give Risk the tier-mix finding for any decision on continuing the in-store pilot.

## 5. Not answered yet

- **Question 1 (causes).** This note does not say why the tier C April-increase accounts rose, or whether the program caused it. It needs the eligibility rules from policy memo P-2026-04-CLI to build a matched comparison group. That analysis is due in the driver note on 2026-11-30.
- **Question 4 (costed actions) and question 5 (one-pager)** are due on 2026-12-02.

## 6. Open questions

- Can operations share the October remediation list, so it can be matched against the 416 accounts?
- What was actually reported to the bureaus for the 130 accounts? The data has DPD buckets but not the reporting.
- Why do 16 accounts with a zero statement balance show 30+ in November? They are counted in both the numerator and the denominator of my definition.
