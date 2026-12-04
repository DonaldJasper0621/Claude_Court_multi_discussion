-- Where the 30+ accounts sit: five mutually exclusive groups covering every open account.
-- Same 30+ definition as q1. Groups are assigned in this order:
--   1 incident: any autopay_failed = 1 (see q2)
--   2 spring 2026 campaign: opened 2026-03..2026-05, campaign_id = 'CMP-2026-SPRING-INSTORE'
--   3 spring 2026 organic: opened 2026-03..2026-05, campaign_id = 'ORGANIC'
--   4 opened before Mar 2026 (the seasoned book)
--   5 opened Jun-Sep 2026 (no accounts opened in Oct-Nov 2026)
-- Group 30+ counts add up to the q1 numerator and group open counts to the q1 denominator in every month.
WITH f AS (SELECT DISTINCT account_id FROM monthly_performance WHERE autopay_failed = 1),
p AS (
  SELECT p.month, p.dpd_bucket,
         CASE WHEN f.account_id IS NOT NULL                       THEN '1_incident'
              WHEN a.open_month BETWEEN '2026-03' AND '2026-05'
                   AND a.campaign_id = 'CMP-2026-SPRING-INSTORE'   THEN '2_spring26_campaign'
              WHEN a.open_month BETWEEN '2026-03' AND '2026-05'    THEN '3_spring26_organic'
              WHEN a.open_month < '2026-03'                        THEN '4_opened_before_mar26'
              ELSE                                                      '5_opened_jun_sep26' END AS grp
  FROM monthly_performance p
  JOIN accounts a USING (account_id)
  LEFT JOIN f USING (account_id)
  WHERE p.status IN ('active','open_no_balance'))
SELECT grp,
       SUM(month = '2026-05')                                   AS open_may,
       SUM(month = '2026-05' AND dpd_bucket >= 30)              AS d30_may,
       ROUND(100.0 * SUM(month = '2026-05' AND dpd_bucket >= 30) / NULLIF(SUM(month = '2026-05'), 0), 2) AS rate_may,
       SUM(month = '2026-09')                                   AS open_sep,
       SUM(month = '2026-09' AND dpd_bucket >= 30)              AS d30_sep,
       ROUND(100.0 * SUM(month = '2026-09' AND dpd_bucket >= 30) / NULLIF(SUM(month = '2026-09'), 0), 2) AS rate_sep,
       SUM(month = '2026-11')                                   AS open_nov,
       SUM(month = '2026-11' AND dpd_bucket >= 30)              AS d30_nov,
       ROUND(100.0 * SUM(month = '2026-11' AND dpd_bucket >= 30) / NULLIF(SUM(month = '2026-11'), 0), 2) AS rate_nov,
       SUM(month = '2026-11' AND dpd_bucket >= 30) - SUM(month = '2026-05' AND dpd_bucket >= 30)          AS d30_change_may_nov
FROM p
GROUP BY ROLLUP (grp)
ORDER BY grp NULLS LAST;

-- Seasoned book (opened before Mar 2026, not incident) by acquisition channel, May vs Nov 2026.
WITH f AS (SELECT DISTINCT account_id FROM monthly_performance WHERE autopay_failed = 1)
SELECT a.acquisition_channel,
       SUM(p.month = '2026-05') AS open_may, SUM(p.month = '2026-05' AND p.dpd_bucket >= 30) AS d30_may,
       ROUND(100.0 * SUM(p.month = '2026-05' AND p.dpd_bucket >= 30) / SUM(p.month = '2026-05'), 2) AS rate_may,
       SUM(p.month = '2026-11') AS open_nov, SUM(p.month = '2026-11' AND p.dpd_bucket >= 30) AS d30_nov,
       ROUND(100.0 * SUM(p.month = '2026-11' AND p.dpd_bucket >= 30) / SUM(p.month = '2026-11'), 2) AS rate_nov
FROM monthly_performance p JOIN accounts a USING (account_id) LEFT JOIN f USING (account_id)
WHERE p.status IN ('active','open_no_balance') AND f.account_id IS NULL AND a.open_month < '2026-03'
GROUP BY 1 ORDER BY 1;
