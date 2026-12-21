-- =====================================================================
-- Analysis queries (SQLite). Each block answers one business question.
-- Run and check everything:  python src/run_checks.py --show
--
-- Definitions
--   Before / After    academic year 2024-25 / 2025-26. Kiosks started on 2025-09-01
--   Overdue loan      returned after the due date, or not returned and past due
--   Mature loan       due on or before 2026-08-24, so lateness can be judged
--   Kiosk share       loans made at a kiosk / all loans
-- =====================================================================

-- @setup ---------------------------------------------------------------
CREATE TEMP VIEW v AS
SELECT l.*, s.faculty, s.study_shift, b.category, b.title, b.loan_period_days,
       CASE WHEN l.borrowed_at < '2025-09-01' THEN '2024-25' ELSE '2025-26' END AS academic_year,
       substr(l.borrowed_at, 1, 7) AS month,
       CAST(substr(l.borrowed_at, 12, 2) AS INTEGER) AS hour,
       (r.loan_id IS NULL OR date(r.returned_at) > l.due_date) AS is_overdue,
       l.due_date <= '2026-08-24' AS is_mature
FROM loans l
JOIN students s ON s.student_id = l.student_id
JOIN books b    ON b.book_id = l.book_id
LEFT JOIN returns r ON r.loan_id = l.loan_id;

-- @Q01 Overview by academic year -------------------------------------------
-- Why: more loans can mean more borrowers or more loans per borrower. Show both.
SELECT academic_year, COUNT(*) AS loans, COUNT(DISTINCT student_id) AS active_borrowers,
       ROUND(1.0 * COUNT(*) / COUNT(DISTINCT student_id), 1) AS loans_per_borrower,
       ROUND(100.0 * AVG(channel = 'Kiosk'), 1) AS kiosk_share_pct
FROM v GROUP BY academic_year;

-- @Q02 Monthly loans compared with the year before -----------------------------
-- Why: the library follows the exam calendar, so compare each month with the same month last year.
WITH m AS (SELECT month, COUNT(*) AS loans FROM v GROUP BY month)
SELECT month, loans, LAG(loans, 12) OVER (ORDER BY month) AS last_year,
       ROUND(100.0 * loans / LAG(loans, 12) OVER (ORDER BY month) - 100, 1) AS yoy_pct
FROM m ORDER BY month;

-- @Q03 Busiest hours on weekdays --------------------------------------------------
-- Why: the counter closes at 17:00, so any loan after that could not happen before the kiosks.
SELECT hour,
       ROUND(100.0 * SUM(academic_year = '2024-25') / SUM(SUM(academic_year = '2024-25')) OVER (), 1) AS before_pct,
       ROUND(100.0 * SUM(academic_year = '2025-26') / SUM(SUM(academic_year = '2025-26')) OVER (), 1) AS after_pct,
       SUM(academic_year = '2025-26') AS after_loans
FROM v WHERE strftime('%w', borrowed_at) BETWEEN '1' AND '5'
GROUP BY hour ORDER BY hour;

-- @Q04 Popular categories and how they change ------------------------------------------
-- Why: shares remove overall growth, so a category can fall in share while loans rise.
SELECT category, SUM(academic_year = '2024-25') AS loans_2024_25, SUM(academic_year = '2025-26') AS loans_2025_26,
       ROUND(100.0 * SUM(academic_year = '2025-26') / SUM(academic_year = '2024-25') - 100, 1) AS change_pct,
       ROUND(100.0 * SUM(academic_year = '2025-26') / SUM(SUM(academic_year = '2025-26')) OVER (), 1) AS share_2025_26_pct
FROM v GROUP BY category ORDER BY loans_2025_26 DESC;

-- @Q05 Top 10 titles in 2025-26 -----------------------------------------------------------
SELECT title, category, COUNT(*) AS loans, COUNT(DISTINCT student_id) AS borrowers
FROM v WHERE academic_year = '2025-26'
GROUP BY book_id ORDER BY loans DESC, title LIMIT 10;

-- @Q06 Overdue rate by faculty ----------------------------------------------------------------
-- Why: the obvious cut. It points at one faculty, but read Q07 before blaming anyone.
SELECT faculty, COUNT(*) AS loans, ROUND(100.0 * AVG(is_overdue), 1) AS overdue_pct
FROM v WHERE is_mature GROUP BY faculty ORDER BY overdue_pct DESC;

-- @Q07 Overdue rate by faculty and loan period ---------------------------------------------------
-- Why: hold the loan period constant. Inside each period the faculties are almost equal, so
-- the gap in Q06 comes from which books they borrow, not from how students behave.
SELECT faculty,
       ROUND(100.0 * AVG(loan_period_days = 7), 1) AS pct_7_day_loans,
       ROUND(100.0 * AVG(CASE WHEN loan_period_days = 7  THEN is_overdue END), 1) AS overdue_7_day_pct,
       ROUND(100.0 * AVG(CASE WHEN loan_period_days = 14 THEN is_overdue END), 1) AS overdue_14_day_pct
FROM v WHERE is_mature GROUP BY faculty ORDER BY pct_7_day_loans DESC;

-- @Q08 Counter queue at peak hours, before and after --------------------------------------------------
-- Why: an average hides bad experiences, so add the share of people waiting over 5 minutes.
-- Only the counter is measured here: did kiosks also help people who do not use them?
SELECT academic_year, COUNT(*) AS counter_loans,
       ROUND(AVG(wait_seconds) / 60.0, 1) AS avg_wait_min,
       ROUND(100.0 * AVG(wait_seconds > 300), 1) AS over_5_min_pct
FROM v WHERE channel = 'Counter' AND hour IN (12, 13, 16)
GROUP BY academic_year;

-- @Q09 Kiosk share by month ------------------------------------------------------------------------------
-- Why: one yearly average mixes the start-up phase with normal use. The monthly line shows
-- when adoption stopped growing.
SELECT month, COUNT(*) AS loans, SUM(channel = 'Kiosk') AS kiosk_loans,
       ROUND(100.0 * AVG(channel = 'Kiosk'), 1) AS kiosk_share_pct
FROM v WHERE academic_year = '2025-26' GROUP BY month ORDER BY month;

-- @Q10 Kiosk share by faculty, March to June 2026 -----------------------------------------------------------
-- Why: using the months after adoption levelled off compares habits, not launch speed.
SELECT faculty, COUNT(*) AS loans, ROUND(100.0 * AVG(channel = 'Kiosk'), 1) AS kiosk_share_pct
FROM v WHERE month BETWEEN '2026-03' AND '2026-06'
GROUP BY faculty ORDER BY kiosk_share_pct DESC;

-- @Q11 Kiosk reliability -----------------------------------------------------------------------------------------
-- Why: the rate finds the problem kiosk, and the main error type says what to repair.
SELECT kiosk_id, COUNT(*) AS sessions,
       ROUND(100.0 * AVG(outcome = 'Failed'), 1) AS failed_pct,
       ROUND(100.0 * AVG(outcome = 'Abandoned'), 1) AS abandoned_pct,
       SUM(error_type = 'Barcode not read') AS barcode_errors,
       SUM(error_type = 'Card not read') AS card_errors,
       SUM(error_type = 'Network timeout') AS network_errors
FROM kiosk_sessions GROUP BY kiosk_id ORDER BY kiosk_id;

-- @Q12 Who gained access? ---------------------------------------------------------------------------------------------
-- Why: total growth hides who benefits. Loans per active student allow for group size. Students
-- who started in 2025 are left out, because they were not there the year before.
SELECT v.study_shift,
       ROUND(1.0 * SUM(academic_year = '2024-25') / COUNT(DISTINCT CASE WHEN academic_year = '2024-25' THEN v.student_id END), 1) AS loans_per_borrower_before,
       ROUND(1.0 * SUM(academic_year = '2025-26') / COUNT(DISTINCT CASE WHEN academic_year = '2025-26' THEN v.student_id END), 1) AS loans_per_borrower_after,
       ROUND(100.0 * AVG(CASE WHEN academic_year = '2025-26' THEN hour >= 17 END), 1) AS after_17h_pct
FROM v JOIN students s ON s.student_id = v.student_id
WHERE s.entry_year BETWEEN 2022 AND 2024
GROUP BY v.study_shift ORDER BY v.study_shift;
