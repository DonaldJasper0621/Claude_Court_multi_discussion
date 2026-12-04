-- Seasoned book (opened before Mar 2026), incident accounts (q2) excluded: where the May-to-Nov change sits.
-- Same 30+ definition as q1.
-- April line increase = credit_line higher in 2026-04 than in 2026-03 (the only month in the data with any line change).

-- (a) Line changes by month, whole book: confirms April 2026 is the only month with line increases.
WITH l AS (SELECT account_id, month, credit_line,
                  LAG(credit_line) OVER (PARTITION BY account_id ORDER BY month) AS prev_line
           FROM monthly_performance)
SELECT month, SUM(credit_line > prev_line) AS line_up, SUM(credit_line < prev_line) AS line_down
FROM l WHERE prev_line IS NOT NULL GROUP BY 1 ORDER BY 1;

-- (a2) Every account with the April increase: tier and March 2026 status.
WITH l AS (SELECT account_id, month, credit_line,
                  LAG(credit_line) OVER (PARTITION BY account_id ORDER BY month) AS prev_line
           FROM monthly_performance),
cli AS (SELECT DISTINCT account_id FROM l WHERE month = '2026-04' AND credit_line > prev_line)
SELECT a.credit_tier, m.status AS status_mar, m.dpd_bucket AS dpd_mar, COUNT(*) AS accounts
FROM cli JOIN accounts a USING (account_id)
LEFT JOIN monthly_performance m ON m.account_id = cli.account_id AND m.month = '2026-03'
GROUP BY ALL ORDER BY ALL;

-- (b) Seasoned book by tier and April-increase flag, May vs Nov 2026, with the March status of each cell.
WITH f AS (SELECT DISTINCT account_id FROM monthly_performance WHERE autopay_failed = 1),
l AS (SELECT account_id, month, credit_line,
             LAG(credit_line) OVER (PARTITION BY account_id ORDER BY month) AS prev_line
      FROM monthly_performance),
cli AS (SELECT DISTINCT account_id FROM l WHERE month = '2026-04' AND credit_line > prev_line),
mar AS (SELECT account_id, (dpd_bucket = 0) AS current_mar
        FROM monthly_performance WHERE month = '2026-03' AND status IN ('active','open_no_balance')),
p AS (
  SELECT p.month, p.dpd_bucket, a.credit_tier,
         (cli.account_id IS NOT NULL) AS april_increase,
         COALESCE(mar.current_mar, FALSE) AS current_mar
  FROM monthly_performance p
  JOIN accounts a USING (account_id)
  LEFT JOIN f USING (account_id)
  LEFT JOIN cli USING (account_id)
  LEFT JOIN mar USING (account_id)
  WHERE p.status IN ('active','open_no_balance') AND f.account_id IS NULL AND a.open_month < '2026-03')
SELECT credit_tier, april_increase,
       SUM(month = '2026-05') AS open_may, SUM(month = '2026-05' AND dpd_bucket >= 30) AS d30_may,
       ROUND(100.0 * SUM(month = '2026-05' AND dpd_bucket >= 30) / SUM(month = '2026-05'), 2) AS rate_may,
       SUM(month = '2026-11') AS open_nov, SUM(month = '2026-11' AND dpd_bucket >= 30) AS d30_nov,
       ROUND(100.0 * SUM(month = '2026-11' AND dpd_bucket >= 30) / SUM(month = '2026-11'), 2) AS rate_nov,
       SUM(month = '2026-11' AND dpd_bucket >= 30) - SUM(month = '2026-05' AND dpd_bucket >= 30) AS d30_change,
       SUM(month = '2026-11' AND NOT current_mar) AS open_nov_not_current_in_mar
FROM p
GROUP BY ROLLUP (credit_tier, april_increase)
ORDER BY credit_tier NULLS LAST, april_increase NULLS LAST;

-- (c) Tier B and C, current in March 2026: accounts with the April increase vs accounts without it.
--     Descriptive only: the program's eligibility rules are not in the dataset.
WITH f AS (SELECT DISTINCT account_id FROM monthly_performance WHERE autopay_failed = 1),
l AS (SELECT account_id, month, credit_line,
             LAG(credit_line) OVER (PARTITION BY account_id ORDER BY month) AS prev_line
      FROM monthly_performance),
cli AS (SELECT DISTINCT account_id FROM l WHERE month = '2026-04' AND credit_line > prev_line),
mar AS (SELECT account_id FROM monthly_performance
        WHERE month = '2026-03' AND status IN ('active','open_no_balance') AND dpd_bucket = 0),
p AS (
  SELECT p.month, p.dpd_bucket, a.credit_tier, (cli.account_id IS NOT NULL) AS april_increase
  FROM monthly_performance p
  JOIN accounts a USING (account_id)
  JOIN mar USING (account_id)
  LEFT JOIN f USING (account_id)
  LEFT JOIN cli USING (account_id)
  WHERE p.status IN ('active','open_no_balance') AND f.account_id IS NULL
    AND a.open_month < '2026-03' AND a.credit_tier IN ('B','C'))
SELECT credit_tier, april_increase,
       SUM(month = '2026-05') AS open_may, SUM(month = '2026-05' AND dpd_bucket >= 30) AS d30_may,
       ROUND(100.0 * SUM(month = '2026-05' AND dpd_bucket >= 30) / SUM(month = '2026-05'), 2) AS rate_may,
       SUM(month = '2026-11') AS open_nov, SUM(month = '2026-11' AND dpd_bucket >= 30) AS d30_nov,
       ROUND(100.0 * SUM(month = '2026-11' AND dpd_bucket >= 30) / SUM(month = '2026-11'), 2) AS rate_nov
FROM p GROUP BY 1, 2 ORDER BY 1, 2;

-- (d) Seasoned book in two parts: tier C accounts with the April increase vs everything else.
WITH f AS (SELECT DISTINCT account_id FROM monthly_performance WHERE autopay_failed = 1),
l AS (SELECT account_id, month, credit_line,
             LAG(credit_line) OVER (PARTITION BY account_id ORDER BY month) AS prev_line
      FROM monthly_performance),
cli AS (SELECT DISTINCT account_id FROM l WHERE month = '2026-04' AND credit_line > prev_line),
p AS (
  SELECT p.month, p.dpd_bucket,
         CASE WHEN a.credit_tier = 'C' AND cli.account_id IS NOT NULL THEN '1_tierC_april_increase'
              ELSE '2_rest_of_seasoned_book' END AS part
  FROM monthly_performance p
  JOIN accounts a USING (account_id)
  LEFT JOIN f USING (account_id)
  LEFT JOIN cli USING (account_id)
  WHERE p.status IN ('active','open_no_balance') AND f.account_id IS NULL AND a.open_month < '2026-03')
SELECT part,
       SUM(month = '2026-05') AS open_may, SUM(month = '2026-05' AND dpd_bucket >= 30) AS d30_may,
       ROUND(100.0 * SUM(month = '2026-05' AND dpd_bucket >= 30) / SUM(month = '2026-05'), 2) AS rate_may,
       SUM(month = '2026-11') AS open_nov, SUM(month = '2026-11' AND dpd_bucket >= 30) AS d30_nov,
       ROUND(100.0 * SUM(month = '2026-11' AND dpd_bucket >= 30) / SUM(month = '2026-11'), 2) AS rate_nov
FROM p GROUP BY 1 ORDER BY 1;
