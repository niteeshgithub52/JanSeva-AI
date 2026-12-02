-- ============================================================
-- JANSEVA AI
-- PHASE 5 - PART 2: SQL BUSINESS ANALYTICS
-- Database: SQLite
-- Dataset: Synthetic Citizen Grievances
-- ============================================================
-- ============================================================
-- SECTION 1: BASIC SQL QUERIES
-- ============================================================
-- Q1. Display all citizen grievances
SELECT *
FROM vw_grievance_details;
-- Q2. Display selected columns
SELECT grievance_id,
    department,
    state,
    status,
    priority
FROM vw_grievance_details;
-- Q3. Find all pending complaints
SELECT *
FROM vw_grievance_details
WHERE status = 'Pending';
-- Q4. Find critical unresolved complaints
SELECT *
FROM vw_grievance_details
WHERE priority = 'Critical'
    AND status <> 'Resolved';
-- Q5. Find high or critical priority complaints
SELECT *
FROM vw_grievance_details
WHERE priority IN ('High', 'Critical');
-- Q6. Find complaints from Andhra Pradesh
SELECT *
FROM vw_grievance_details
WHERE state = 'Andhra Pradesh';
-- Q7. Find complaints containing the word water
SELECT *
FROM vw_grievance_details
WHERE complaint LIKE '%water%';
-- Q8. Find complaints resolved between 10 and 20 days
SELECT *
FROM vw_grievance_details
WHERE resolution_days BETWEEN 10 AND 20;
-- Q9. Find distinct departments
SELECT DISTINCT department
FROM vw_grievance_details;
-- Q10. Find the 10 longest complaint resolutions
SELECT grievance_id,
    department,
    resolution_days
FROM vw_grievance_details
WHERE status = 'Resolved'
ORDER BY resolution_days DESC,
    grievance_id
LIMIT 10;
-- ============================================================
-- SECTION 2: AGGREGATE FUNCTIONS
-- ============================================================
-- Q11. Calculate total complaints
SELECT COUNT(*) AS total_complaints
FROM grievances;
-- Q12. Calculate average resolution time
SELECT ROUND(AVG(resolution_days), 2) AS average_resolution_days
FROM grievances
WHERE status = 'Resolved';
-- Q13. Find minimum and maximum resolution time
SELECT MIN(resolution_days) AS fastest_resolution,
    MAX(resolution_days) AS slowest_resolution
FROM grievances
WHERE status = 'Resolved';
-- Q14. Calculate average citizen satisfaction
SELECT ROUND(AVG(satisfaction_rating), 2) AS average_satisfaction
FROM grievances
WHERE status = 'Resolved';
-- Q15. Count complaints by status
SELECT status,
    COUNT(*) AS total_complaints
FROM grievances
GROUP BY status
ORDER BY total_complaints DESC;
-- ============================================================
-- SECTION 3: GROUP BY AND HAVING
-- ============================================================
-- Q16. Complaint volume by department
SELECT department,
    COUNT(*) AS total_complaints
FROM vw_grievance_details
GROUP BY department
ORDER BY total_complaints DESC;
-- Q17. Complaint volume by state
SELECT state,
    COUNT(*) AS total_complaints
FROM vw_grievance_details
GROUP BY state
ORDER BY total_complaints DESC;
-- Q18. Average resolution time by department
SELECT department,
    ROUND(AVG(resolution_days), 2) AS average_resolution_days
FROM vw_grievance_details
WHERE status = 'Resolved'
GROUP BY department
ORDER BY average_resolution_days DESC;
-- Q19. Average satisfaction by department
SELECT department,
    ROUND(AVG(satisfaction_rating), 2) AS average_satisfaction
FROM vw_grievance_details
WHERE status = 'Resolved'
GROUP BY department
ORDER BY average_satisfaction DESC;
-- Q20. Departments with more than 100 complaints
SELECT department,
    COUNT(*) AS total_complaints
FROM vw_grievance_details
GROUP BY department
HAVING COUNT(*) > 100
ORDER BY total_complaints DESC;
-- Q21. Departments with average resolution above 15 days
SELECT department,
    ROUND(AVG(resolution_days), 2) AS average_resolution_days
FROM vw_grievance_details
WHERE status = 'Resolved'
GROUP BY department
HAVING AVG(resolution_days) > 15;
-- Q22. Complaint volume by state and department
SELECT state,
    department,
    COUNT(*) AS total_complaints
FROM vw_grievance_details
GROUP BY state,
    department
ORDER BY state,
    total_complaints DESC;
-- ============================================================
-- SECTION 4: SQL JOINS
-- ============================================================
-- Q23. INNER JOIN grievances with departments
SELECT g.grievance_id,
    g.complaint,
    d.department_name,
    g.status
FROM grievances g
    INNER JOIN departments d ON g.department_id = d.department_id;
-- Q24. Join grievances with districts and states
SELECT g.grievance_id,
    g.complaint,
    d.district_name,
    s.state_name
FROM grievances g
    INNER JOIN districts d ON g.district_id = d.district_id
    INNER JOIN states s ON d.state_id = s.state_id;
-- Q25. Join all six relational tables
SELECT g.grievance_id,
    g.complaint,
    dep.department_name,
    s.state_name,
    d.district_name,
    p.priority_name,
    c.channel_name,
    g.status,
    g.resolution_days,
    g.satisfaction_rating
FROM grievances g
    JOIN departments dep ON g.department_id = dep.department_id
    JOIN districts d ON g.district_id = d.district_id
    JOIN states s ON d.state_id = s.state_id
    JOIN priorities p ON g.priority_id = p.priority_id
    JOIN channels c ON g.channel_id = c.channel_id;
-- Q26. LEFT JOIN: Include departments with zero complaints
SELECT d.department_name,
    COUNT(g.grievance_id) AS total_complaints
FROM departments d
    LEFT JOIN grievances g ON d.department_id = g.department_id
GROUP BY d.department_id,
    d.department_name
ORDER BY total_complaints DESC;
-- Q27. Find departments without complaints
SELECT d.department_name
FROM departments d
    LEFT JOIN grievances g ON d.department_id = g.department_id
WHERE g.grievance_id IS NULL;
-- ============================================================
-- SECTION 5: CASE WHEN AND CONDITIONAL AGGREGATION
-- ============================================================
-- Q28. Categorize resolution performance
-- Thresholds are illustrative prototype business rules.
SELECT grievance_id,
    department,
    resolution_days,
    CASE
        WHEN status <> 'Resolved' THEN 'Unresolved'
        WHEN resolution_days IS NULL THEN 'Unknown'
        WHEN resolution_days <= 7 THEN 'Fast'
        WHEN resolution_days <= 15 THEN 'Moderate'
        ELSE 'Slow'
    END AS resolution_category
FROM vw_grievance_details;
-- Q29. Categorize satisfaction ratings
SELECT grievance_id,
    satisfaction_rating,
    CASE
        WHEN satisfaction_rating IS NULL THEN 'No Feedback'
        WHEN satisfaction_rating >= 4 THEN 'Satisfied'
        WHEN satisfaction_rating = 3 THEN 'Neutral'
        ELSE 'Dissatisfied'
    END AS satisfaction_category
FROM grievances;
-- Q30. Count each status using conditional aggregation
SELECT COUNT(*) AS total_complaints,
    SUM(
        CASE
            WHEN status = 'Resolved' THEN 1
            ELSE 0
        END
    ) AS resolved_complaints,
    SUM(
        CASE
            WHEN status = 'Pending' THEN 1
            ELSE 0
        END
    ) AS pending_complaints,
    SUM(
        CASE
            WHEN status = 'In Progress' THEN 1
            ELSE 0
        END
    ) AS in_progress_complaints
FROM grievances;
-- ============================================================
-- SECTION 6: BUSINESS KPI CALCULATIONS
-- ============================================================
-- Q31. Complete executive KPI report
SELECT COUNT(*) AS total_complaints,
    SUM(
        CASE
            WHEN status = 'Resolved' THEN 1
            ELSE 0
        END
    ) AS resolved_complaints,
    SUM(
        CASE
            WHEN status = 'Pending' THEN 1
            ELSE 0
        END
    ) AS pending_complaints,
    SUM(
        CASE
            WHEN status = 'In Progress' THEN 1
            ELSE 0
        END
    ) AS in_progress_complaints,
    SUM(
        CASE
            WHEN status <> 'Resolved' THEN 1
            ELSE 0
        END
    ) AS unresolved_complaints,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN status = 'Resolved' THEN 1
                ELSE 0
            END
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS resolution_rate,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN status = 'Pending' THEN 1
                ELSE 0
            END
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS pending_rate,
    ROUND(
        AVG(
            CASE
                WHEN status = 'Resolved' THEN resolution_days
            END
        ),
        2
    ) AS average_resolution_days,
    ROUND(
        AVG(satisfaction_rating),
        2
    ) AS average_satisfaction,
    SUM(
        CASE
            WHEN priority = 'Critical'
            AND status <> 'Resolved' THEN 1
            ELSE 0
        END
    ) AS critical_unresolved
FROM vw_grievance_details;
-- Q32. Department-wise performance report
SELECT department,
    COUNT(*) AS total_complaints,
    SUM(
        CASE
            WHEN status = 'Resolved' THEN 1
            ELSE 0
        END
    ) AS resolved_complaints,
    SUM(
        CASE
            WHEN status <> 'Resolved' THEN 1
            ELSE 0
        END
    ) AS unresolved_complaints,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN status = 'Resolved' THEN 1
                ELSE 0
            END
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS resolution_rate,
    ROUND(AVG(resolution_days), 2) AS average_resolution_days,
    ROUND(AVG(satisfaction_rating), 2) AS average_satisfaction
FROM vw_grievance_details
GROUP BY department
ORDER BY resolution_rate DESC;
-- Q33. State-wise resolution rate
SELECT state,
    COUNT(*) AS total_complaints,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN status = 'Resolved' THEN 1
                ELSE 0
            END
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS resolution_rate
FROM vw_grievance_details
GROUP BY state
ORDER BY resolution_rate DESC;
-- ============================================================
-- SECTION 7: SUBQUERIES
-- ============================================================
-- Q34. Complaints taking longer than overall average
SELECT grievance_id,
    department,
    resolution_days
FROM vw_grievance_details
WHERE resolution_days > (
        SELECT AVG(resolution_days)
        FROM grievances
        WHERE status = 'Resolved'
    )
ORDER BY resolution_days DESC;
-- Q35. Find the second-highest distinct resolution duration
SELECT MAX(resolution_days) AS second_highest_resolution_days
FROM grievances
WHERE resolution_days < (
        SELECT MAX(resolution_days)
        FROM grievances
    );
-- Q36. Departments with above-average complaint volume
SELECT department,
    COUNT(*) AS total_complaints
FROM vw_grievance_details
GROUP BY department
HAVING COUNT(*) > (
        SELECT AVG(total)
        FROM (
                SELECT COUNT(*) AS total
                FROM grievances
                GROUP BY department_id
            )
    );
-- Q37. Correlated subquery:
-- Complaints taking longer than their department average
SELECT g1.grievance_id,
    g1.department,
    g1.resolution_days
FROM vw_grievance_details g1
WHERE g1.resolution_days > (
        SELECT AVG(g2.resolution_days)
        FROM vw_grievance_details g2
        WHERE g2.department = g1.department
    );
-- Q38. EXISTS:
-- Departments containing critical unresolved complaints
SELECT d.department_name
FROM departments d
WHERE EXISTS (
        SELECT 1
        FROM grievances g
            JOIN priorities p ON g.priority_id = p.priority_id
        WHERE g.department_id = d.department_id
            AND p.priority_name = 'Critical'
            AND g.status <> 'Resolved'
    );
-- ============================================================
-- SECTION 8: COMMON TABLE EXPRESSIONS (CTEs)
-- ============================================================
-- Q39. Department complaint summary using CTE
WITH department_summary AS (
    SELECT department,
        COUNT(*) AS total_complaints
    FROM vw_grievance_details
    GROUP BY department
)
SELECT *
FROM department_summary
ORDER BY total_complaints DESC;
-- Q40. Departments with below 70% resolution rate
-- 70% is an illustrative analytical threshold.
WITH department_performance AS (
    SELECT department,
        COUNT(*) AS total_complaints,
        SUM(
            CASE
                WHEN status = 'Resolved' THEN 1
                ELSE 0
            END
        ) AS resolved_complaints
    FROM vw_grievance_details
    GROUP BY department
),
resolution_summary AS (
    SELECT department,
        total_complaints,
        resolved_complaints,
        100.0 * resolved_complaints / NULLIF(total_complaints, 0) AS resolution_rate
    FROM department_performance
)
SELECT department,
    total_complaints,
    resolved_complaints,
    ROUND(resolution_rate, 2) AS resolution_rate
FROM resolution_summary
WHERE resolution_rate < 70
ORDER BY resolution_rate;
-- ============================================================
-- SECTION 9: WINDOW FUNCTIONS
-- ============================================================
-- Q41. ROW_NUMBER:
-- Number resolved complaints by resolution duration
SELECT grievance_id,
    department,
    resolution_days,
    ROW_NUMBER() OVER (
        ORDER BY resolution_days DESC,
            grievance_id
    ) AS row_number
FROM vw_grievance_details
WHERE status = 'Resolved';
-- Q42. RANK:
-- Rank complaints by resolution duration
SELECT grievance_id,
    department,
    resolution_days,
    RANK() OVER (
        ORDER BY resolution_days DESC
    ) AS resolution_rank
FROM vw_grievance_details
WHERE status = 'Resolved';
-- Q43. DENSE_RANK:
-- Rank complaints without gaps in ranking
SELECT grievance_id,
    department,
    resolution_days,
    DENSE_RANK() OVER (
        ORDER BY resolution_days DESC
    ) AS dense_resolution_rank
FROM vw_grievance_details
WHERE status = 'Resolved';
-- Q44. Find exactly the top three longest resolutions
-- within each department
WITH ranked_complaints AS (
    SELECT grievance_id,
        department,
        resolution_days,
        ROW_NUMBER() OVER (
            PARTITION BY department
            ORDER BY resolution_days DESC,
                grievance_id
        ) AS rn
    FROM vw_grievance_details
    WHERE status = 'Resolved'
)
SELECT *
FROM ranked_complaints
WHERE rn <= 3
ORDER BY department,
    rn;
-- Q45. Find top three distinct resolution durations
-- within each department, including ties
WITH ranked_complaints AS (
    SELECT grievance_id,
        department,
        resolution_days,
        DENSE_RANK() OVER (
            PARTITION BY department
            ORDER BY resolution_days DESC
        ) AS duration_rank
    FROM vw_grievance_details
    WHERE status = 'Resolved'
)
SELECT *
FROM ranked_complaints
WHERE duration_rank <= 3
ORDER BY department,
    duration_rank;
-- Q46. Compare each complaint with its department average
SELECT grievance_id,
    department,
    resolution_days,
    ROUND(
        AVG(resolution_days) OVER (PARTITION BY department),
        2
    ) AS department_average,
    ROUND(
        resolution_days - AVG(resolution_days) OVER (PARTITION BY department),
        2
    ) AS difference_from_average
FROM vw_grievance_details
WHERE status = 'Resolved';
-- Q47. Rank departments by resolution rate
WITH department_performance AS (
    SELECT department,
        100.0 * SUM(
            CASE
                WHEN status = 'Resolved' THEN 1
                ELSE 0
            END
        ) / NULLIF(COUNT(*), 0) AS resolution_rate
    FROM vw_grievance_details
    GROUP BY department
)
SELECT department,
    ROUND(resolution_rate, 2) AS resolution_rate,
    DENSE_RANK() OVER (
        ORDER BY resolution_rate DESC
    ) AS department_rank
FROM department_performance
ORDER BY department_rank;
-- ============================================================
-- SECTION 10: DATE AND TIME ANALYTICS
-- ============================================================
-- Q48. Monthly complaint volume
SELECT STRFTIME('%Y-%m', submitted_date) AS month,
    COUNT(*) AS total_complaints
FROM grievances
GROUP BY STRFTIME('%Y-%m', submitted_date)
ORDER BY month;
-- Q49. Yearly complaint volume
SELECT STRFTIME('%Y', submitted_date) AS year,
    COUNT(*) AS total_complaints
FROM grievances
GROUP BY STRFTIME('%Y', submitted_date)
ORDER BY year;
-- Q50. Daily complaint volume
SELECT submitted_date,
    COUNT(*) AS total_complaints
FROM grievances
GROUP BY submitted_date
ORDER BY submitted_date;
-- Q51. Verify resolution duration using dates
SELECT grievance_id,
    submitted_date,
    resolved_date,
    resolution_days,
    CAST(
        JULIANDAY(resolved_date) - JULIANDAY(submitted_date) AS INTEGER
    ) AS calculated_resolution_days
FROM grievances
WHERE status = 'Resolved';
-- Q52. Identify unresolved complaint age
-- Use 31 December 2025 as the synthetic reporting date.
SELECT grievance_id,
    department,
    submitted_date,
    priority,
    status,
    CAST(
        JULIANDAY('2025-12-31') - JULIANDAY(submitted_date) AS INTEGER
    ) AS complaint_age_days
FROM vw_grievance_details
WHERE status <> 'Resolved'
ORDER BY complaint_age_days DESC;
-- ============================================================
-- SECTION 11: ADVANCED TIME SERIES ANALYTICS
-- ============================================================
-- Q53. Monthly complaints with previous month using LAG
WITH monthly_summary AS (
    SELECT STRFTIME('%Y-%m', submitted_date) AS month,
        COUNT(*) AS total_complaints
    FROM grievances
    GROUP BY STRFTIME('%Y-%m', submitted_date)
)
SELECT month,
    total_complaints,
    LAG(total_complaints) OVER (
        ORDER BY month
    ) AS previous_month_complaints
FROM monthly_summary
ORDER BY month;
-- Q54. Next month complaint volume using LEAD
WITH monthly_summary AS (
    SELECT STRFTIME('%Y-%m', submitted_date) AS month,
        COUNT(*) AS total_complaints
    FROM grievances
    GROUP BY STRFTIME('%Y-%m', submitted_date)
)
SELECT month,
    total_complaints,
    LEAD(total_complaints) OVER (
        ORDER BY month
    ) AS next_month_complaints
FROM monthly_summary
ORDER BY month;
-- Q55. Month-over-month growth percentage
-- Calendar CTE includes months with zero complaints.
WITH RECURSIVE calendar(month_start) AS (
    SELECT '2025-01-01'
    UNION ALL
    SELECT DATE(month_start, '+1 month')
    FROM calendar
    WHERE month_start < '2025-12-01'
),
monthly_summary AS (
    SELECT STRFTIME('%Y-%m', c.month_start) AS month,
        COUNT(g.grievance_id) AS total_complaints
    FROM calendar c
        LEFT JOIN grievances g ON g.submitted_date >= c.month_start
        AND g.submitted_date < DATE(c.month_start, '+1 month')
    GROUP BY c.month_start
),
monthly_comparison AS (
    SELECT month,
        total_complaints,
        LAG(total_complaints) OVER (
            ORDER BY month
        ) AS previous_month
    FROM monthly_summary
)
SELECT month,
    total_complaints,
    previous_month,
    ROUND(
        100.0 * (total_complaints - previous_month) / NULLIF(previous_month, 0),
        2
    ) AS growth_percentage
FROM monthly_comparison
ORDER BY month;
-- Q56. Monthly running total
WITH monthly_summary AS (
    SELECT STRFTIME('%Y-%m', submitted_date) AS month,
        COUNT(*) AS total_complaints
    FROM grievances
    GROUP BY STRFTIME('%Y-%m', submitted_date)
)
SELECT month,
    total_complaints,
    SUM(total_complaints) OVER (
        ORDER BY month ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS cumulative_complaints
FROM monthly_summary
ORDER BY month;
-- Q57. Three-month moving average
-- Assumes all months are present in the dataset.
WITH monthly_summary AS (
    SELECT STRFTIME('%Y-%m', submitted_date) AS month,
        COUNT(*) AS total_complaints
    FROM grievances
    GROUP BY STRFTIME('%Y-%m', submitted_date)
)
SELECT month,
    total_complaints,
    ROUND(
        AVG(total_complaints) OVER (
            ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ),
        2
    ) AS moving_average_3_months
FROM monthly_summary
ORDER BY month;
-- ============================================================
-- SECTION 12: BUSINESS PROBLEM SOLVING
-- ============================================================
-- Q58. Top five districts with highest complaint volume
SELECT state,
    district,
    COUNT(*) AS total_complaints
FROM vw_grievance_details
GROUP BY state,
    district
ORDER BY total_complaints DESC
LIMIT 5;
-- Q59. Critical unresolved complaints by department
SELECT department,
    COUNT(*) AS critical_unresolved
FROM vw_grievance_details
WHERE priority = 'Critical'
    AND status <> 'Resolved'
GROUP BY department
ORDER BY critical_unresolved DESC;
-- Q60. Most popular complaint submission channel
SELECT channel,
    COUNT(*) AS total_complaints
FROM vw_grievance_details
GROUP BY channel
ORDER BY total_complaints DESC
LIMIT 1;
-- Q61. Citizen satisfaction by submission channel
SELECT channel,
    COUNT(satisfaction_rating) AS feedback_count,
    ROUND(
        AVG(satisfaction_rating),
        2
    ) AS average_satisfaction
FROM vw_grievance_details
GROUP BY channel
ORDER BY average_satisfaction DESC;
-- Q62. Percentage contribution of each department
SELECT department,
    COUNT(*) AS total_complaints,
    ROUND(
        100.0 * COUNT(*) / NULLIF(SUM(COUNT(*)) OVER (), 0),
        2
    ) AS percentage_contribution
FROM vw_grievance_details
GROUP BY department
ORDER BY percentage_contribution DESC;
-- Q63. Find unresolved complaints older than 30 days
SELECT grievance_id,
    department,
    state,
    priority,
    status,
    CAST(
        JULIANDAY('2025-12-31') - JULIANDAY(submitted_date) AS INTEGER
    ) AS complaint_age_days
FROM vw_grievance_details
WHERE status <> 'Resolved'
    AND (
        JULIANDAY('2025-12-31') - JULIANDAY(submitted_date)
    ) > 30
ORDER BY complaint_age_days DESC;
-- ============================================================
-- SECTION 13: CREATE REUSABLE ANALYTICAL VIEWS
-- ============================================================
-- Q64. Executive KPI view
CREATE VIEW IF NOT EXISTS vw_executive_kpis AS
SELECT COUNT(*) AS total_complaints,
    SUM(
        CASE
            WHEN status = 'Resolved' THEN 1
            ELSE 0
        END
    ) AS resolved_complaints,
    SUM(
        CASE
            WHEN status = 'Pending' THEN 1
            ELSE 0
        END
    ) AS pending_complaints,
    SUM(
        CASE
            WHEN status = 'In Progress' THEN 1
            ELSE 0
        END
    ) AS in_progress_complaints,
    SUM(
        CASE
            WHEN status <> 'Resolved' THEN 1
            ELSE 0
        END
    ) AS unresolved_complaints,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN status = 'Resolved' THEN 1
                ELSE 0
            END
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS resolution_rate,
    ROUND(AVG(resolution_days), 2) AS average_resolution_days,
    ROUND(AVG(satisfaction_rating), 2) AS average_satisfaction
FROM grievances;
-- Q65. Department performance view
CREATE VIEW IF NOT EXISTS vw_department_performance AS
SELECT department,
    COUNT(*) AS total_complaints,
    SUM(
        CASE
            WHEN status = 'Resolved' THEN 1
            ELSE 0
        END
    ) AS resolved_complaints,
    SUM(
        CASE
            WHEN status <> 'Resolved' THEN 1
            ELSE 0
        END
    ) AS unresolved_complaints,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN status = 'Resolved' THEN 1
                ELSE 0
            END
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS resolution_rate,
    ROUND(AVG(resolution_days), 2) AS average_resolution_days,
    ROUND(AVG(satisfaction_rating), 2) AS average_satisfaction
FROM vw_grievance_details
GROUP BY department;
-- Q66. Monthly trends view
CREATE VIEW IF NOT EXISTS vw_monthly_trends AS
SELECT STRFTIME('%Y-%m', submitted_date) AS month,
    COUNT(*) AS total_complaints,
    SUM(
        CASE
            WHEN status = 'Resolved' THEN 1
            ELSE 0
        END
    ) AS resolved_complaints,
    SUM(
        CASE
            WHEN status <> 'Resolved' THEN 1
            ELSE 0
        END
    ) AS unresolved_complaints
FROM grievances
GROUP BY STRFTIME('%Y-%m', submitted_date);
-- Q67. Verify analytical views
SELECT *
FROM vw_executive_kpis;
SELECT *
FROM vw_department_performance
ORDER BY resolution_rate DESC;
SELECT *
FROM vw_monthly_trends
ORDER BY month;
-- ============================================================
-- SECTION 14: QUERY OPTIMIZATION
-- ============================================================
-- Q68. Examine status filter query plan
EXPLAIN QUERY PLAN
SELECT *
FROM grievances
WHERE status = 'Pending';
-- Q69. Create composite index
CREATE INDEX IF NOT EXISTS idx_grievance_status_priority ON grievances(status, priority_id);
-- Q70. Examine composite index query plan
EXPLAIN QUERY PLAN
SELECT *
FROM grievances
WHERE status = 'Pending'
    AND priority_id = (
        SELECT priority_id
        FROM priorities
        WHERE priority_name = 'Critical'
    );
-- ============================================================
-- SECTION 15: FINAL DATABASE VALIDATION
-- ============================================================
-- Q71. Check duplicate grievance IDs
SELECT grievance_id,
    COUNT(*) AS duplicate_count
FROM grievances
GROUP BY grievance_id
HAVING COUNT(*) > 1;
-- Q72. Check invalid resolution durations
SELECT *
FROM grievances
WHERE status = 'Resolved'
    AND (
        resolved_date IS NULL
        OR resolution_days IS NULL
        OR JULIANDAY(resolved_date) IS NULL
        OR JULIANDAY(submitted_date) IS NULL
        OR resolution_days <> CAST(
            JULIANDAY(resolved_date) - JULIANDAY(submitted_date) AS INTEGER
        )
    );
-- Q73. Check database integrity
PRAGMA integrity_check;
-- Q74. Check foreign key integrity
PRAGMA foreign_key_check;
-- Q75. Display final executive summary
SELECT *
FROM vw_executive_kpis;
-- ============================================================
-- END OF SQL BUSINESS ANALYTICS
-- ============================================================
