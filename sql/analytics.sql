-- =====================================================
-- FURNISHKA CRM LIFECYCLE ETL
-- BUSINESS ANALYTICS
-- Reference Date: 2026-11-16
-- =====================================================


-- 1. LEADS IN EACH LIFECYCLE STAGE

SELECT
    lifecycle_stage,
    COUNT(*) AS total_leads
FROM leads
GROUP BY lifecycle_stage
ORDER BY total_leads DESC;


-- 2. WORKLOAD PER TEAM AND PRIORITY

SELECT
    assigned_team,
    priority,
    COUNT(*) AS lead_count
FROM leads
GROUP BY assigned_team, priority
ORDER BY assigned_team, priority;


-- 3. CUSTOMER LIFETIME VALUE IN RENEWAL WINDOW
-- Renewal window: 90 days
-- CLV proxy: total historical order value

WITH renewal_customers AS (
    SELECT DISTINCT lead_id
    FROM orders
    WHERE contract_end_date BETWEEN
        '2026-11-16' AND '2027-02-14'
),

customer_value AS (
    SELECT
        lead_id,
        SUM(amount) AS lifetime_value
    FROM orders
    GROUP BY lead_id
)

SELECT
    l.lead_id,
    l.first_name,
    l.last_name,
    cv.lifetime_value AS customer_lifetime_value

FROM renewal_customers rc

JOIN leads l
    ON rc.lead_id = l.lead_id

JOIN customer_value cv
    ON rc.lead_id = cv.lead_id

ORDER BY customer_lifetime_value DESC;

-- 4. LEAD SOURCE WITH BEST SHARE OF SQL-OR-BETTER LEADS
-- SQL-or-better: Sales Qualified or Opportunity

SELECT
    source,
    COUNT(*) AS total_leads,
    SUM(
        CASE
            WHEN lifecycle_stage IN (
                'Sales Qualified',
                'Opportunity',
                'Active Customer',
                'New Customer',
                'Renewal Due',
                'Support Required'
            )
            THEN 1
            ELSE 0
        END
    ) AS sql_or_better_leads,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN lifecycle_stage IN (
                    'Sales Qualified',
                    'Opportunity',
                    'Active Customer',
                    'New Customer',
                    'Renewal Due',
                    'Support Required'
                )
                THEN 1
                ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS conversion_percentage

FROM leads
GROUP BY source
ORDER BY conversion_percentage DESC;


-- 5. HIGH-SEVERITY OPEN SUPPORT TICKETS
-- Rank customers by total historical order value

WITH customer_value AS (
    SELECT
        lead_id,
        SUM(amount) AS total_customer_value
    FROM orders
    GROUP BY lead_id
)

SELECT
    l.lead_id,
    l.first_name,
    l.last_name,
    t.ticket_id,
    t.status,
    t.severity,
    COALESCE(cv.total_customer_value, 0) AS customer_value

FROM leads l

JOIN tickets t
    ON l.lead_id = t.lead_id

LEFT JOIN customer_value cv
    ON l.lead_id = cv.lead_id

WHERE LOWER(t.severity) = 'high'
  AND LOWER(t.status) IN ('open', 'pending', 'escalated')

ORDER BY customer_value DESC;