/* ============================================================
   1. Row Count Validation
   ============================================================ */

SELECT
    'stg_pharma_sales' AS table_name,
    COUNT(*) AS total_records
FROM stg_pharma_sales

UNION ALL

SELECT 'fact_pharma_sales', COUNT(*)
FROM fact_pharma_sales

UNION ALL

SELECT 'dim_year', COUNT(*)
FROM dim_year

UNION ALL

SELECT 'dim_supplier', COUNT(*)
FROM dim_supplier

UNION ALL

SELECT 'dim_distributor', COUNT(*)
FROM dim_distributor

UNION ALL

SELECT 'dim_product', COUNT(*)
FROM dim_product;


/* ============================================================
   2. NULL Validation - Fact Table
   ============================================================ */

SELECT
    COUNT(*) FILTER (WHERE product_key IS NULL) AS null_product_key,
    COUNT(*) FILTER (WHERE supplier_key IS NULL) AS null_supplier_key,
    COUNT(*) FILTER (WHERE distributor_key IS NULL) AS null_distributor_key,
    COUNT(*) FILTER (WHERE year IS NULL) AS null_year,
    COUNT(*) FILTER (WHERE sales_volume IS NULL) AS null_sales_volume,
    COUNT(*) FILTER (WHERE sales_value IS NULL) AS null_sales_value
FROM fact_pharma_sales;


/* ============================================================
   3. Duplicate Validation - Fact Table
   ============================================================ */

SELECT
    product_key,
    supplier_key,
    distributor_key,
    year,
    COUNT(*) AS duplicate_count
FROM fact_pharma_sales
GROUP BY
    product_key,
    supplier_key,
    distributor_key,
    year
HAVING COUNT(*) > 1;


/* ============================================================
   4. Referential Integrity Validation
   ============================================================ */

SELECT COUNT(*) AS invalid_product_keys
FROM fact_pharma_sales f
LEFT JOIN dim_product d
    ON f.product_key = d.product_key
WHERE d.product_key IS NULL;


SELECT COUNT(*) AS invalid_supplier_keys
FROM fact_pharma_sales f
LEFT JOIN dim_supplier d
    ON f.supplier_key = d.supplier_key
WHERE d.supplier_key IS NULL;


SELECT COUNT(*) AS invalid_distributor_keys
FROM fact_pharma_sales f
LEFT JOIN dim_distributor d
    ON f.distributor_key = d.distributor_key
WHERE d.distributor_key IS NULL;


SELECT COUNT(*) AS invalid_year_keys
FROM fact_pharma_sales f
LEFT JOIN dim_year d
    ON f.year = d.year
WHERE d.year IS NULL;


/* ============================================================
   5. Sales Reconciliation
   Compare Staging and Fact totals by year
   ============================================================ */

WITH staging_summary AS (
    SELECT
        year,
        COUNT(*) AS total_records,
        SUM(sales_volume) AS total_sales_volume,
        SUM(sales_value) AS total_sales_value
    FROM stg_pharma_sales
    GROUP BY year
),

fact_summary AS (
    SELECT
        year,
        COUNT(*) AS total_records,
        SUM(sales_volume) AS total_sales_volume,
        SUM(sales_value) AS total_sales_value
    FROM fact_pharma_sales
    GROUP BY year
)

SELECT
    COALESCE(s.year, f.year) AS year,

    s.total_records AS staging_records,
    f.total_records AS fact_records,

    s.total_sales_volume AS staging_sales_volume,
    f.total_sales_volume AS fact_sales_volume,

    s.total_sales_value AS staging_sales_value,
    f.total_sales_value AS fact_sales_value,

    COALESCE(s.total_records, 0)
        - COALESCE(f.total_records, 0) AS record_difference,

    COALESCE(s.total_sales_volume, 0)
        - COALESCE(f.total_sales_volume, 0) AS volume_difference,

    COALESCE(s.total_sales_value, 0)
        - COALESCE(f.total_sales_value, 0) AS value_difference

FROM staging_summary s
FULL OUTER JOIN fact_summary f
    ON s.year = f.year
ORDER BY year;


/* ============================================================
   6. Business Rule Validation
   ============================================================ */

-- OTC values
SELECT
    "OTC",
    COUNT(*) AS total_records
FROM dim_product
GROUP BY "OTC"
ORDER BY "OTC";


-- Biological flag values
SELECT
    biological_flag,
    COUNT(*) AS total_records
FROM dim_product
GROUP BY biological_flag
ORDER BY biological_flag;


-- Unexpected year values
SELECT *
FROM dim_year
WHERE year NOT IN (1401, 1402);


-- Invalid OTC values
SELECT COUNT(*) AS invalid_otc_records
FROM dim_product
WHERE "OTC" NOT IN (0, 1)
   OR "OTC" IS NULL;


-- Invalid biological flag values
SELECT COUNT(*) AS invalid_biological_records
FROM dim_product
WHERE biological_flag NOT IN (0, 1)
   OR biological_flag IS NULL;