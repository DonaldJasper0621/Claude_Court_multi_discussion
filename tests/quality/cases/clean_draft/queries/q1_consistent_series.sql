-- 30+ DPD rate on one definition for every month, reconciled to the published KPI pack.
-- Tables are views over the CSVs in data/cobrand_delinquency/ (same names as the files).
-- Definition used throughout the note: 30+ = dpd_bucket >= 30; rate = 30+ open accounts / open accounts,
-- open = status in ('active','open_no_balance'). This is the published v1 definition.
-- published_v1_match: the definition reproduces the published figure (v1 months).
-- published_v2_match: the published v2 figure equals the same 30+ count over active accounts only.
-- active_basis_pct: sensitivity, 30+ active accounts / active accounts (a consistent v2 basis).
WITH m AS (
  SELECT month,
         SUM(status IN ('active','open_no_balance'))                     AS open_accts,
         SUM(status = 'active')                                          AS active_accts,
         SUM(status IN ('active','open_no_balance') AND dpd_bucket >= 30) AS d30_open,
         SUM(status = 'active' AND dpd_bucket >= 30)                      AS d30_active
  FROM monthly_performance
  GROUP BY 1)
SELECT m.month,
       k.definition_version                                   AS ver,
       k.dpd30_plus_accounts                                  AS pub_num,
       k.denominator_accounts                                 AS pub_den,
       k.dpd30_plus_rate_pct                                  AS pub_pct,
       m.d30_open, m.open_accts,
       ROUND(100.0 * m.d30_open / m.open_accts, 2)            AS consistent_pct,
       m.d30_active, m.active_accts,
       ROUND(100.0 * m.d30_active / m.active_accts, 2)        AS active_basis_pct,
       m.d30_open - m.d30_active                              AS d30_open_no_balance,
       (k.dpd30_plus_accounts = m.d30_open)                   AS pub_num_match,
       (k.definition_version = 'v1' AND k.denominator_accounts = m.open_accts
        AND k.dpd30_plus_rate_pct = ROUND(100.0 * m.d30_open / m.open_accts, 2))   AS published_v1_match,
       (k.definition_version = 'v2' AND k.denominator_accounts = m.active_accts
        AND k.dpd30_plus_rate_pct = ROUND(100.0 * m.d30_open / m.active_accts, 2)) AS published_v2_match
FROM m JOIN kpi_report_as_published k USING (month)
ORDER BY 1;

-- Open accounts in May 2026 by months on book, spring 2026 openers vs the rest.
SELECT CASE WHEN a.open_month BETWEEN '2026-03' AND '2026-05' THEN 'opened_mar_may_2026' ELSE 'opened_before_mar_2026' END AS grp,
       MIN(p.months_on_book) AS min_mob, MAX(p.months_on_book) AS max_mob, COUNT(*) AS open_accts
FROM monthly_performance p JOIN accounts a USING (account_id)
WHERE p.month = '2026-05' AND p.status IN ('active','open_no_balance')
GROUP BY 1 ORDER BY 1;
