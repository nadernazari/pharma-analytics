CREATE DATABASE pharma_analytics;
/************************************************************************/
CREATE TABLE dim_year (
    year SMALLINT PRIMARY KEY,
    year_description TEXT);

INSERT INTO dim_year (year, year_description)
VALUES
(1401, 'Year 1401'),
(1402, 'Year 1402');
/************************************************************************/
CREATE TABLE 
dim_supplier (supplier_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
              supplier_name TEXT NOT NULL UNIQUE);
/************************************************************************/
CREATE TABLE 
dim_distributor (distributor_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                 distributor_name TEXT NOT NULL UNIQUE);
/************************************************************************/
CREATE TABLE public.dim_product (
    product_key bigint NOT NULL GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    "IRC" character varying(50) NOT NULL,
    brand_name text,
    brand_name_english text,
    brand_owner text,
    generic_name text,
    active_ingredient text,
    generic_code character varying(50),
    manufacturer_country text,
    atc_code character varying(50),
    "OTC" smallint,
    biological_flag smallint,
    registration_type text,
    product_origin text,
    year smallint,
    CONSTRAINT "dim_product_OTC_check" CHECK (("OTC" = ANY (ARRAY[0, 1]))),
    CONSTRAINT dim_product_biological_flag_check CHECK ((biological_flag = ANY (ARRAY[0, 1]))));
/************************************************************************/
CREATE TABLE stg_pharma_sales (
    manufacturer TEXT,
    supplier TEXT,
    brand_owner TEXT,
    distributor TEXT,
    "IRC" VARCHAR(50),
    manufacturer_country TEXT,
    brand_name TEXT,
    brand_name_english TEXT,
    generic_name TEXT,
    active_ingredient TEXT,
    package_sales BIGINT,
    units_per_package INTEGER,
    sales_volume BIGINT,
    sales_value NUMERIC(20, 0),
    generic_code VARCHAR(50),
    "OTC" SMALLINT,
    biological_flag SMALLINT,
    registration_type TEXT,
    product_origin TEXT,
    atc_code VARCHAR(50),
    year SMALLINT);
/************************************************************************/
CREATE TABLE public.fact_pharma_sales (
    product_key bigint NOT NULL,
    supplier_key bigint NOT NULL,
    distributor_key bigint NOT NULL,
    year smallint NOT NULL,
    package_sales bigint,
    units_per_package integer,
    sales_volume bigint,
    sales_value numeric(20,0));
/************************************************************************/
SELECT table_schema, table_name
FROM information_schema.tables
WHERE table_type = 'BASE TABLE'
  AND table_schema NOT IN ('pg_catalog', 'information_schema')
ORDER BY table_schema, table_name;