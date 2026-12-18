# %%
import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# %%
# project path
project_path = Path(__file__).resolve().parents[2]

# load database configuration
load_dotenv(project_path / ".env")

engine = create_engine(os.getenv("DATABASE_URL"))

# load dimension tables
with engine.begin() as connection:

    # dim_year
    connection.execute(text("""
        INSERT INTO dim_year (year, year_description)
        VALUES
            (1401, 'Year 1401'),
            (1402, 'Year 1402')
        ON CONFLICT (year) DO NOTHING;
    """))

    # dim_supplier
    connection.execute(text("""
        INSERT INTO dim_supplier (supplier_name)
        SELECT DISTINCT supplier
        FROM stg_pharma_sales
        WHERE supplier IS NOT NULL
        ON CONFLICT (supplier_name) DO NOTHING;
    """))

    # dim_distributor
    connection.execute(text("""
        INSERT INTO dim_distributor (distributor_name)
        SELECT DISTINCT distributor
        FROM stg_pharma_sales
        WHERE distributor IS NOT NULL
        ON CONFLICT (distributor_name) DO NOTHING;
    """))

    connection.execute(text("""
            INSERT INTO dim_product (
                "IRC",
                year,
                brand_name,
                brand_name_english,
                brand_owner,
                generic_name,
                active_ingredient,
                generic_code,
                manufacturer_country,
                atc_code,
                "OTC",
                biological_flag,
                registration_type,
                product_origin
            )
    
            SELECT DISTINCT
                "IRC",
                year,
                brand_name,
                brand_name_english,
                brand_owner,
                generic_name,
                active_ingredient,
                generic_code,
                manufacturer_country,
                atc_code,
                "OTC",
                biological_flag,
                registration_type,
                product_origin
    
            FROM stg_pharma_sales
            WHERE "IRC" IS NOT NULL
            ON CONFLICT ("IRC", year) DO NOTHING;
        """))

print("Dimension tables loaded successfully.")

# validation
with engine.connect() as connection:

    # count dimension records
    result = connection.execute(text("""
        SELECT 'dim_year' AS table_name, COUNT(*) AS total_records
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
    """))

    for row in result:
        print(row.table_name, row.total_records)

    # count products by year
    result = connection.execute(text("""
        SELECT year, COUNT(*) AS total_products
        FROM dim_product
        GROUP BY year
        ORDER BY year;
    """))

    for row in result:
        print(row.year, row.total_products)

engine.dispose()
# %%

# project path
#project_path = Path(__file__).resolve().parents[2]

# load database configuration
#load_dotenv(project_path / ".env")

#engine = create_engine(os.getenv("DATABASE_URL"))

# load fact table
with engine.begin() as connection:

    connection.execute(text("""
        INSERT INTO fact_pharma_sales (
            product_key,
            supplier_key,
            distributor_key,
            year,
            package_sales,
            units_per_package,
            sales_volume,
            sales_value
        )

        SELECT
            p.product_key,
            s.supplier_key,
            d.distributor_key,
            stg.year,
            stg.package_sales,
            stg.units_per_package,
            stg.sales_volume,
            stg.sales_value

        FROM stg_pharma_sales AS stg

        JOIN dim_product AS p
            ON p."IRC" = stg."IRC"
            AND p.year = stg.year

        JOIN dim_supplier AS s
            ON s.supplier_name = stg.supplier

        JOIN dim_distributor AS d
            ON d.distributor_name = stg.distributor

        ON CONFLICT (
            product_key,
            supplier_key,
            distributor_key,
            year
        ) DO NOTHING;
    """))

print("Fact table loaded successfully.")

# validation
with engine.connect() as connection:

    result = connection.execute(text("""
        SELECT
            year,
            COUNT(*) AS total_records,
            SUM(sales_volume) AS total_sales_volume,
            SUM(sales_value) AS total_sales_value
        FROM fact_pharma_sales
        GROUP BY year
        ORDER BY year;
    """))

    for row in result:
        print(
            row.year,
            row.total_records,
            row.total_sales_volume,
            row.total_sales_value
        )

engine.dispose()
# %%
