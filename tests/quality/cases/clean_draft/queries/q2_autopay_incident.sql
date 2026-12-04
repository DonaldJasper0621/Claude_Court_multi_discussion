-- September autopay incident (ops ticket PAY-4471): size, effect on the 30+ count, and the remediation population.
-- Same 30+ definition as q1 (dpd_bucket >= 30 among open accounts = status in ('active','open_no_balance')).
-- incident accounts = every account with autopay_failed = 1 in any month.

-- (a) Failed debits by month, all 18 months. Failures occur only in 2026-08 and 2026-09.
SELECT month,
       SUM(autopay_attempted)                                            AS debits_scheduled,
       SUM(autopay_failed)                                               AS debits_failed,
       SUM(autopay_failed = 1 AND payment_received = 0)                  AS failed_with_no_payment,
       SUM(autopay_failed = 1 AND payment_received < min_payment_due)    AS failed_minimum_unpaid
FROM monthly_performance
GROUP BY 1 ORDER BY 1;

-- (b) 30+ accounts each month: incident accounts vs all other accounts (rate of the other accounts on their own base).
WITH f AS (SELECT DISTINCT account_id FROM monthly_performance WHERE autopay_failed = 1)
SELECT p.month,
       COUNT(*)                                                            AS open_accts,
       SUM(p.dpd_bucket >= 30)                                             AS d30_all,
       ROUND(100.0 * SUM(p.dpd_bucket >= 30) / COUNT(*), 2)                AS rate_all_pct,
       SUM(f.account_id IS NOT NULL)                                       AS open_incident,
       SUM(f.account_id IS NOT NULL AND p.dpd_bucket >= 30)                AS d30_incident,
       SUM(f.account_id IS NULL)                                           AS open_other,
       SUM(f.account_id IS NULL AND p.dpd_bucket >= 30)                    AS d30_other,
       ROUND(100.0 * SUM(f.account_id IS NULL AND p.dpd_bucket >= 30) / SUM(f.account_id IS NULL), 2) AS rate_other_pct
FROM monthly_performance p LEFT JOIN f USING (account_id)
WHERE p.status IN ('active','open_no_balance') AND p.month BETWEEN '2026-05' AND '2026-11'
GROUP BY 1 ORDER BY 1;

-- (c) Remediation population: every incident account, by its status in July 2026 (the last cycle before the migration).
WITH f AS (SELECT account_id, COUNT(*) AS n_failed, MIN(month) AS first_fail FROM monthly_performance WHERE autopay_failed = 1 GROUP BY 1),
ev AS (
  SELECT p.account_id, f.n_failed,
         COALESCE(MAX(CASE WHEN p.month = '2026-07' THEN CASE WHEN p.dpd_bucket = 0 THEN '1_current_jul' ELSE '2_30plus_jul' END END),
                  '3_opened_aug_sep') AS jul_state,
         MAX(CASE WHEN p.month BETWEEN '2026-08' AND '2026-11' AND p.dpd_bucket >= 30 THEN 1 ELSE 0 END) AS ever_30plus_aug_nov,
         MAX(CASE WHEN p.status = 'charged_off' THEN 1 ELSE 0 END)                                       AS charged_off,
         SUM(CASE WHEN p.status = 'charged_off' THEN p.statement_balance ELSE 0 END)                     AS chargeoff_balance,
         MAX(CASE WHEN p.month = '2026-11' AND p.status IN ('active','open_no_balance') AND p.dpd_bucket >= 30 THEN 1 ELSE 0 END) AS d30_nov
  FROM monthly_performance p JOIN f USING (account_id)
  GROUP BY 1, 2)
SELECT jul_state,
       COUNT(*)                     AS accounts,
       SUM(n_failed)                AS failed_debits,
       SUM(n_failed = 2)            AS failed_both_months,
       SUM(ever_30plus_aug_nov)     AS ever_30plus_aug_nov,
       SUM(charged_off)             AS charged_off,
       ROUND(SUM(chargeoff_balance), 0) AS chargeoff_balance_usd,
       SUM(d30_nov)                 AS still_30plus_nov
FROM ev GROUP BY ROLLUP (jul_state) ORDER BY jul_state NULLS LAST;

-- (d) Charge-offs by month: all accounts vs incident accounts.
WITH f AS (SELECT DISTINCT account_id FROM monthly_performance WHERE autopay_failed = 1)
SELECT p.month, COUNT(*) AS charged_off_all, SUM(f.account_id IS NOT NULL) AS charged_off_incident
FROM monthly_performance p LEFT JOIN f USING (account_id)
WHERE p.status = 'charged_off' AND p.month BETWEEN '2026-05' AND '2026-11'
GROUP BY 1 ORDER BY 1;

-- (e) Check for a wider affected population: autopay-enrolled active accounts with a minimum due but no debit scheduled.
SELECT month,
       SUM(autopay_flag = 1 AND autopay_attempted = 0 AND status = 'active' AND min_payment_due > 0)  AS enrolled_due_not_scheduled,
       SUM(autopay_flag = 1 AND autopay_attempted = 0 AND status = 'active' AND min_payment_due > 0
           AND payment_received < min_payment_due)                                                   AS of_which_minimum_unpaid
FROM monthly_performance
WHERE month BETWEEN '2026-05' AND '2026-11'
GROUP BY 1 ORDER BY 1;
