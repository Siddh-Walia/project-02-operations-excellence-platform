
-- ============================================================
-- BUSINESS PROCESS AUTOMATION & DATA QUALITY
-- Procurement database analysis
-- ============================================================


-- QUERY 1: Confirm which datasets are loaded
-- Purpose: Check the database ingestion record.

SELECT
    dataset_name,
    table_name,
    row_count,
    column_count,
    loaded_at_utc
FROM ingestion_metadata
ORDER BY dataset_name;


-- QUERY 2: Compare actual table row counts
-- Purpose: Independently verify the number of records loaded.

SELECT 'awards' AS table_name, COUNT(*) AS row_count
FROM awards

UNION ALL

SELECT 'award_series', COUNT(*)
FROM award_series

UNION ALL

SELECT 'awards_with_series', COUNT(*)
FROM awards_with_series

UNION ALL

SELECT 'company_events', COUNT(*)
FROM company_events

UNION ALL

SELECT 'licenses', COUNT(*)
FROM licenses

UNION ALL

SELECT 'programme_contracts', COUNT(*)
FROM programme_contracts

UNION ALL

SELECT 'programme_payees', COUNT(*)
FROM programme_payees;


-- QUERY 3: Procurement contract values by method
-- Purpose: Explore recorded contract amounts by procurement method.
-- Caution: These are recorded amounts, not automatically
-- verified final expenditure.

SELECT
    method,
    COUNT(*) AS contract_records,
    SUM(amount_yen) AS recorded_amount_yen,
    AVG(amount_yen) AS average_amount_yen
FROM programme_contracts
WHERE amount_yen IS NOT NULL
GROUP BY method
ORDER BY recorded_amount_yen DESC;


-- QUERY 4: Missing corporate identifiers
-- Purpose: Quantify records without a corporate identifier.

SELECT
    'programme_contracts' AS dataset,
    COUNT(*) AS total_records,
    SUM(
        CASE
            WHEN houjin_bangou IS NULL
              OR TRIM(houjin_bangou) = ''
            THEN 1 ELSE 0
        END
    ) AS missing_identifiers
FROM programme_contracts

UNION ALL

SELECT
    'programme_payees',
    COUNT(*),
    SUM(
        CASE
            WHEN houjin_bangou IS NULL
              OR TRIM(houjin_bangou) = ''
            THEN 1 ELSE 0
        END
    )
FROM programme_payees;


-- QUERY 5: Payee records by bureau
-- Purpose: Examine the distribution of payee records
-- across bureaus.
-- Note: bureau is a field in programme_payees.

SELECT
    bureau,
    COUNT(*) AS payee_records
FROM programme_payees
GROUP BY bureau
ORDER BY payee_records DESC;


-- QUERY 6: Missing values in procurement fields
-- Purpose: Assess completeness of selected contract fields.

SELECT
    COUNT(*) AS total_records,

    SUM(
        CASE WHEN method IS NULL OR TRIM(method) = ''
        THEN 1 ELSE 0 END
    ) AS missing_method,

    SUM(
        CASE WHEN amount_yen IS NULL
        THEN 1 ELSE 0 END
    ) AS missing_amount,

    SUM(
        CASE WHEN bidders IS NULL
        THEN 1 ELSE 0 END
    ) AS missing_bidders,

    SUM(
        CASE WHEN winning_ratio_pct IS NULL
        THEN 1 ELSE 0 END
    ) AS missing_winning_ratio

FROM programme_contracts;


-- QUERY 7: Procurement method and bidder availability
-- Purpose: Compare procurement methods with the
-- availability of bidder-count information.

SELECT
    method,
    COUNT(*) AS total_records,
    SUM(
        CASE WHEN bidders IS NOT NULL
        THEN 1 ELSE 0 END
    ) AS records_with_bidder_count,
    SUM(
        CASE WHEN bidders IS NULL
        THEN 1 ELSE 0 END
    ) AS records_without_bidder_count
FROM programme_contracts
GROUP BY method
ORDER BY total_records DESC;


-- QUERY 8: Payee records by prefecture
-- Purpose: Examine the geographic distribution of
-- recorded payee entries.

SELECT
    prefecture,
    COUNT(*) AS payee_records
FROM programme_payees
GROUP BY prefecture
ORDER BY payee_records DESC;