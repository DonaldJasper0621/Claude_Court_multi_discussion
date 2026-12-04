-- Spring 2026 vintage: tier mix at origination, and 30+ rate within tier at the same age as earlier vintages.

-- (a) Tier mix and origination FICO, accounts opened Mar-May 2026, campaign vs organic (all accounts, from accounts.csv).
SELECT CASE WHEN campaign_id = 'CMP-2026-SPRING-INSTORE' THEN 'spring26_campaign' ELSE 'spring26_organic' END AS grp,
       credit_tier, COUNT(*) AS accounts, ROUND(AVG(fico_at_origination), 0) AS avg_fico
FROM accounts
WHERE open_month BETWEEN '2026-03' AND '2026-05'
GROUP BY ROLLUP (1, 2) ORDER BY 1 NULLS LAST, 2 NULLS LAST;

-- (b) Same age, same tier: 30+ rate over account-months at 4-6 months on book,
--     spring 2026 campaign / spring 2026 organic / accounts opened Jun 2025-Feb 2026.
--     MOB 4-6 is the range every spring account has reached by 2026-11 (May openers reach MOB 6),
--     so no group is weighted toward older, higher-risk ages. Same 30+ definition as q1;
--     incident accounts (q2) excluded from all three groups. One row per account per month open at MOB 4-6.
WITH f AS (SELECT DISTINCT account_id FROM monthly_performance WHERE autopay_failed = 1),
p AS (
  SELECT p.month, p.dpd_bucket, a.credit_tier,
         CASE WHEN a.open_month BETWEEN '2026-03' AND '2026-05' AND a.campaign_id = 'CMP-2026-SPRING-INSTORE' THEN '1_spring26_campaign'
              WHEN a.open_month BETWEEN '2026-03' AND '2026-05'                                             THEN '2_spring26_organic'
              WHEN a.open_month BETWEEN '2025-06' AND '2026-02'                                             THEN '3_opened_jun25_feb26' END AS grp
  FROM monthly_performance p JOIN accounts a USING (account_id) LEFT JOIN f USING (account_id)
  WHERE p.status IN ('active','open_no_balance') AND f.account_id IS NULL AND p.months_on_book BETWEEN 4 AND 6)
SELECT credit_tier, grp,
       COUNT(*) AS account_months, SUM(dpd_bucket >= 30) AS d30_account_months,
       ROUND(100.0 * SUM(dpd_bucket >= 30) / COUNT(*), 2) AS rate_pct,
       MIN(month) AS first_month, MAX(month) AS last_month
FROM p WHERE grp IS NOT NULL
GROUP BY 1, 2 ORDER BY 1, 2;

-- (b2) Expected vs actual over every observed month at MOB 4-8: each spring account-month is given the
--      earlier vintages' 30+ rate for the same tier and the same month on book, so age is matched month by month.
WITH f AS (SELECT DISTINCT account_id FROM monthly_performance WHERE autopay_failed = 1),
p AS (
  SELECT p.dpd_bucket, p.months_on_book AS mob, a.credit_tier,
         CASE WHEN a.open_month BETWEEN '2026-03' AND '2026-05' AND a.campaign_id = 'CMP-2026-SPRING-INSTORE' THEN '1_spring26_campaign'
              WHEN a.open_month BETWEEN '2026-03' AND '2026-05'                                             THEN '2_spring26_organic'
              WHEN a.open_month BETWEEN '2025-06' AND '2026-02'                                             THEN '3_opened_jun25_feb26' END AS grp
  FROM monthly_performance p JOIN accounts a USING (account_id) LEFT JOIN f USING (account_id)
  WHERE p.status IN ('active','open_no_balance') AND f.account_id IS NULL AND p.months_on_book BETWEEN 4 AND 8),
ref AS (SELECT credit_tier, mob, AVG((dpd_bucket >= 30)::INT) AS r FROM p WHERE grp = '3_opened_jun25_feb26' GROUP BY 1, 2)
SELECT p.grp, p.credit_tier, COUNT(*) AS account_months, SUM(p.dpd_bucket >= 30) AS actual_d30,
       ROUND(SUM(ref.r), 1) AS expected_d30_at_earlier_vintage_rates
FROM p JOIN ref USING (credit_tier, mob)
WHERE p.grp IN ('1_spring26_campaign','2_spring26_organic')
GROUP BY ROLLUP (1, 2) ORDER BY 1 NULLS LAST, 2 NULLS LAST;

-- (c) November 2026 cross-section, spring 2026 accounts (incident accounts excluded): campaign vs organic by tier,
--     and the campaign's expected 30+ count if each of its tiers ran at the organic rate for that tier.
WITH f AS (SELECT DISTINCT account_id FROM monthly_performance WHERE autopay_failed = 1),
p AS (
  SELECT a.credit_tier, (a.campaign_id = 'CMP-2026-SPRING-INSTORE') AS campaign, p.dpd_bucket
  FROM monthly_performance p JOIN accounts a USING (account_id) LEFT JOIN f USING (account_id)
  WHERE p.month = '2026-11' AND p.status IN ('active','open_no_balance') AND f.account_id IS NULL
    AND a.open_month BETWEEN '2026-03' AND '2026-05'),
t AS (
  SELECT credit_tier,
         SUM(campaign) AS camp_open, SUM(campaign AND dpd_bucket >= 30) AS camp_d30,
         SUM(NOT campaign) AS org_open, SUM(NOT campaign AND dpd_bucket >= 30) AS org_d30
  FROM p GROUP BY 1)
SELECT credit_tier, camp_d30, camp_open, ROUND(100.0 * camp_d30 / camp_open, 2) AS camp_rate,
       org_d30, org_open, ROUND(100.0 * org_d30 / org_open, 2) AS org_rate,
       ROUND(camp_open * org_d30 / org_open, 1) AS camp_expected_at_org_rate
FROM t
UNION ALL
SELECT 'total', SUM(camp_d30), SUM(camp_open), ROUND(100.0 * SUM(camp_d30) / SUM(camp_open), 2),
       SUM(org_d30), SUM(org_open), ROUND(100.0 * SUM(org_d30) / SUM(org_open), 2),
       ROUND(SUM(camp_open * org_d30 / org_open), 1)
FROM t
ORDER BY 1;

-- (d) In-store accounts: tier C/D share and FICO at origination by when and how they were booked.
SELECT CASE WHEN campaign_id = 'CMP-2026-SPRING-INSTORE' THEN '2_spring26_campaign'
            WHEN open_month < '2026-03' THEN '1_opened_before_mar26'
            WHEN open_month BETWEEN '2026-03' AND '2026-05' THEN '3_spring26_organic_instore'
            ELSE '4_opened_jun_sep26' END AS grp,
       COUNT(*) AS accounts, SUM(credit_tier IN ('C','D')) AS tier_cd,
       ROUND(100.0 * SUM(credit_tier IN ('C','D')) / COUNT(*), 1) AS tier_cd_pct,
       ROUND(AVG(fico_at_origination), 0) AS avg_fico
FROM accounts
WHERE acquisition_channel = 'partner_instore'
GROUP BY 1 ORDER BY 1;
