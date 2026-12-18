# Pharma Analytics

## Project Overview

This project analyzes pharmaceutical sales data for 1401 and 1402, using Python, PostgreSQL, SQL, and Streamlit.

The goal is to build a data analytics solution that transforms raw pharmaceutical sales data into a structured database, answers business questions using SQL, and presents the results through interactive dashboards.

## Technologies

- **Python** – Data extraction, cleaning, and transformation
- **Pandas** – Data manipulation and analysis
- **PostgreSQL** – Relational database and dimensional modeling
- **SQL** – Business analysis and reporting queries
- **SQLAlchemy** – Database connectivity
- **Streamlit** – Interactive dashboard development
- **Plotly** – Data visualization
- **uv** – Python package and environment management
- **Git & GitHub** – Version control

## Project Structure

```text
pharma-analytics/
│
├── dashboard/
│   ├── app.py
│   └── screenshots/
│       ├── sales_overview.png
│       ├── Supplier_Analysis.png
│       ├── Distributor_Analysis.png
│       ├── ATC_Analysis_1.png
│       ├── ATC_Analysis_2.png
│       ├── OTCvsRxAnalysis_1.png
│       └── OTCvsRxAnalysis_2.png
│
├── data/
│   ├── raw/
│       ├── 1401.xlsx
│       └── 1402.xlsx
│   
│
├── docs/
│
├── sql/
│   ├── DatabaseAndTables/
│   │   └── ddl.SQL
│   │
│   ├── PostgreSQL Dump/
│   │   └── pharma_analytics_dump.sql
│   │
│   ├── Questions/
│   │   ├── q1.sql
│   │   ├── q2.sql
│   │   ├── q3.sql
│   │   ├── q4.sql
│   │   ├── q5.sql
│   │   ├── q6.sql
│   │   ├── q7.sql
│   │   ├── q8.sql
│   │   ├── q9.sql
│   │   └── q10.sql
│   │
│   └── Validation/
│       └── data_validation.sql
│
├── src/
│   └── pharma_analytics/
│       ├── __init__.py
│       ├── extract.py
│       └── load_dimensions.py
│
├── .env.example
├── .gitignore
├── .python-version
├── README.md
├── pyproject.toml
└── uv.lock
```

### Directory Description

- **dashboard/** – Streamlit dashboard application and screenshots of the visualizations.
- **data/raw/** – Original Excel source files for 1401 and 1402.
- **data/processed/** – Processed datasets generated during the ETL workflow.
- **docs/** – Project documentation and supporting diagrams.
- **sql/DatabaseAndTables/** – SQL scripts for creating the database and tables.
- **sql/PostgreSQL Dump/** – Full PostgreSQL database dump, including schema and data.
- **sql/Questions/** – SQL queries addressing the ten business questions in the assignment.
- **sql/Validation/** – SQL queries for data quality, integrity, and ETL validation.
- **src/pharma_analytics/** – Python scripts for data extraction and loading dimension tables.
## Data Pipeline

The data pipeline consists of the following steps:

1. **Extract:** Read the Excel source files for 1401 and 1402.
2. **Transform:** Clean the data, standardize column names, and combine both years into a single dataset.
3. **Load:** Load the transformed data into the PostgreSQL staging table.
4. **Build Dimensions:** Populate dimension tables for years, suppliers, distributors, and products.
5. **Load Fact Table:** Populate the pharmaceutical sales fact table using the dimension keys.
6. **Analyze:** Execute SQL queries to answer the business questions.
7. **Visualize:** Present the results through interactive Streamlit dashboards.
## Data Extraction and Preparation

The data extraction and preparation process is implemented in `src/pharma_analytics/extract.py` using Pandas and SQLAlchemy.

### 1. Data Extraction

The original Excel files for 1401 and 1402 are read using Pandas:

- `1401.xlsx`
- `1402.xlsx`

The year is added to each dataset based on its source file, and both datasets are combined into a single DataFrame.

The resulting dataset contains **121,397 records and 21 columns**, with a memory usage of approximately 58.3 MB.

### 2. Data Cleaning and Standardization

The preparation process includes:

- Renaming Persian column names to standardized English column names.
- Preserving important identifiers, such as IRC and generic codes, as string data types.
- Converting Sales Value to a nullable integer type to preserve missing values.
- Combining both years into a unified dataset.
- Preserving negative sales records without modifying the original values.

### 3. Data Quality Assessment

Several checks were performed to evaluate data completeness, consistency, and validity before loading the data into PostgreSQL.

#### Dataset Completeness

| Column | Missing Values | 
|---|---:|
| manufacturer | 294 |
| brand_owner | 244 |
| manufacturer_country | 3 |
| sales_value | 1 |
| atc_code | 832 |
| All other columns | 0 |

The missing ATC codes were found exclusively in 1401 (832 records).

#### Duplicate Records

Duplicate records were checked using the following combination of columns:

`IRC`, `supplier`, `distributor`, and `year`.

**Result: 0 duplicate records.**

#### Negative Sales Records

Negative sales values were retained because they exist in the original source data.

| Metric | 1401 | 1402 |
|---|---:|---:|
| Negative Sales Value records | 1 | 0 |
| Negative Sales Volume records | 4 | 0 |

These records were not removed or converted to positive values.

#### Product Classification

The distribution of OTC and Biological products was checked:

| Classification | Flag | Records |
|---|---:|---:|
| Rx | 0 | 100,061 |
| OTC | 1 | 21,336 |
| Non-Biological | 0 | 119,101 |
| Biological | 1 | 2,296 |

No missing or unexpected flag values were found.

### 4. Sales Volume Consistency Check

Sales Volume was compared against the calculated package-based volume:

`Calculated Volume = package_sales × units_per_package`

The comparison identified **380 records** where the calculated volume differed from the reported Sales Volume.

| Year | Inconsistent Records | Total Volume Difference |
|---|---:|---:|
| 1401 | 23 | -16,834,940 |
| 1402 | 357 | -790,180,243 |
| Total | 380 | -807,015,183 |

The reported Sales Volume from the source files was retained as the authoritative measure. No corrections were applied based on package quantities because the source data contains inconsistencies in this calculation.

### 5. Yearly Data Summary

| Metric | 1401 | 1402 |
|---|---:|---:|
| Total Records | 56,627 | 64,770 |
| Unique Products (IRC) | 10,907 | 10,558 |
| Unique Suppliers | 307 | 309 |
| Unique Distributors | 42 | 39 |
| Total Sales Volume | 57,606,675,838 | 53,940,718,165 |
| Total Sales Value (IRR) | 1,062,507,886,955,704 | 1,634,538,034,537,490 |

### 6. Loading into PostgreSQL Staging

After extraction and preparation, the combined dataset is loaded into the `stg_pharma_sales` table.

The previous staging data is truncated before each load to ensure that the staging table contains the latest complete source dataset.

Data is inserted in batches of 2,000 records using Pandas and SQLAlchemy.

The staging table serves as the source for loading the dimension and fact tables.

### 7. Source Data Limitations

The source Excel files contain data quality limitations that were identified during the preparation process:

- **Sales Value:** The Sales Value column in the source data is not reliably calculated or populated. One record contains a missing value. Original values were retained without attempting to recalculate or estimate them.
- **Sales Volume:** 380 records have discrepancies between the reported Sales Volume and the package-based calculation. The reported Sales Volume was retained.
- **Missing ATC Codes:** 832 records in 1401 have no ATC code. These records are categorized as `Unknown` in the ATC analysis.
- **Negative Sales:** Negative Sales Value and Sales Volume records were preserved as provided in the source files.

These limitations were documented rather than corrected through assumptions, ensuring that the analysis remains traceable to the original source data.

## Database Design

The PostgreSQL database uses a dimensional model consisting of the following tables:

**Staging Table**
- `stg_pharma_sales`

**Dimension Tables**
- `dim_year`
- `dim_supplier`
- `dim_distributor`
- `dim_product`

**Fact Table**
- `fact_pharma_sales`

The fact table stores sales transactions and references the corresponding dimension tables through foreign keys.

## Data Model

The database follows a Star Schema design, consisting of one fact table and four dimension tables. A separate staging table is used during the ETL process.

![Pharma Analytics Data Model](docs/data_model.png)

## Data Validation

Several validation checks were performed to verify data completeness, consistency, referential integrity, and the accuracy of the ETL process.

### Validation Checks

| Validation | Result | Status |
|---|---:|---|
| Record counts across all tables | 121,397 fact records and 121,397 staging records | Passed |
| NULL values in fact table key columns | 0 | Passed |
| NULL values in Sales Volume | 0 | Passed |
| Duplicate fact records | 0 | Passed |
| Invalid foreign key references | 0 | Passed |
| Sales reconciliation between Staging and Fact | No differences | Passed |
| Business rule validation | 0 violations | Passed |

### Sales Reconciliation

Sales totals and record counts were compared between the staging and fact tables for both years.

| Year | Staging Records | Fact Records | Sales Volume Difference | Sales Value Difference |
|---|---:|---:|---:|---:|
| 1401 | 56,627 | 56,627 | 0 | 0 |
| 1402 | 64,770 | 64,770 | 0 | 0 |

All record counts and sales totals matched exactly, confirming that the ETL process transferred the data without discrepancies.

### Data Quality Note

One record in the source Excel file had a NULL value in the `sales_value` column. This indicates that the Sales Value field was not correctly calculated or populated in the source data.

The same NULL value was found in the staging and fact tables, confirming that the ETL process preserved the original source data.

This value was intentionally not replaced with zero, since a missing sales value should not be interpreted as zero sales.

**Note:** The original source data was preserved without modifying or estimating missing sales values.

## Dashboard

The interactive dashboard is developed using Streamlit and Plotly.

It includes the following analytical sections:

### 1. Sales Overview

Provides an overview of total Sales Value and Sales Volume for both years, including year-over-year growth rates.

![Sales Overview](dashboard/screenshots/sales_overview.png)

### 2. Supplier Analysis

Identifies the Top 10 Suppliers ranked by Sales Value in 1402 and compares their Sales Value and Sales Volume across both years.

![Supplier Analysis](dashboard/screenshots/Supplier_Analysis.png)

### 3. Distributor Analysis

Identifies the Top 10 Distributors ranked by Sales Volume in 1402 and compares their Sales Volume and Sales Value across both years.

![Distributor Analysis](dashboard/screenshots/Distributor_Analysis.png)

### 4. ATC Analysis

Analyzes pharmaceutical sales by ATC Level 1, comparing sales performance and category contributions between 1401 and 1402.

The dashboard includes four visualizations:

- Sales Value by ATC Level 1 (Billion IRR)
- Sales Volume by ATC Level 1 (Billion Units)
- Sales Value Contribution by ATC Level 1 (%)
- Sales Volume Contribution by ATC Level 1 (%)

The contribution charts use 100% stacked columns to compare the distribution of sales across ATC categories in both years.

**Sales Value and Sales Volume by ATC Level 1**

![ATC Analysis - Sales](dashboard/screenshots/ATC_Analysis_1.png)

**ATC Level 1 Contribution**

![ATC Analysis - Contribution](dashboard/screenshots/ATC_Analysis_2.png)

### 5. OTC vs. Rx Analysis

Compares pharmaceutical sales between OTC (Over-the-Counter) and Rx (Prescription) products across 1401 and 1402.

The dashboard includes four visualizations:

- Sales Value by OTC Status (Billion IRR)
- Sales Volume by OTC Status (Billion Units)
- Sales Value Contribution by OTC Status (%)
- Sales Volume Contribution by OTC Status (%)

The contribution charts use 100% stacked columns to compare the share of OTC and Rx products in total sales value and sales volume for each year.

**Sales Value and Sales Volume by OTC Status**

![OTC vs Rx Analysis - Sales](dashboard/screenshots/OTCvsRxAnalysis_1.png)

**OTC vs Rx Contribution**

![OTC vs Rx Analysis - Contribution](dashboard/screenshots/OTCvsRxAnalysis_2.png)
## Key Findings

### Sales Performance

| Metric | 1401 | 1402 | Growth Rate |
|---|---:|---:|---:|
| Sales Value (IRR) | 1,062,507,886,955,704 | 1,634,538,034,537,490 | +53.84% |
| Sales Volume (Units) | 57,606,675,838 | 53,940,718,165 | -6.36% |

Key observations:

- Total Sales Value increased by approximately 53.84% in 1402 compared with 1401.
- Total Sales Volume decreased by approximately 6.36%.
- Sales Value increased despite a decline in Sales Volume.

### Supplier Performance

The analysis of the top 10 suppliers by Sales Value in 1402 reveals the following insights:

- **Dr. Abidi Pharmaceutical** ranked first with approximately 103.1 trillion IRR in Sales Value, followed by **Actoverco** with 91.6 trillion IRR.
- **Behestan Darou** recorded the highest Sales Value growth among the listed suppliers with sales in both years, increasing by 194.41%.
- **Sina Gene** entered the top 10 in 1402 with approximately 71.5 trillion IRR in Sales Value, while no sales were recorded for this supplier in 1401. Therefore, its percentage growth is not defined.
- **Darou Pakhsh** was the only supplier in the top 10 with a decline in Sales Value, decreasing by 1.58%.

Regarding Sales Volume:

- **Dr. Abidi Pharmaceutical** had the highest Sales Volume among the top 10 suppliers, with approximately 3.95 billion units in 1402.
- **Actoverco** ranked second with approximately 3.61 billion units.
- **Behestan Darou** recorded the highest Sales Volume growth among suppliers with sales in both years, increasing by 124.41%.
- Sales Volume declined for Exir, Darou Pakhsh, Alborz Darou, and Tehran Shimi.

These results show that Sales Value and Sales Volume do not always move in the same direction. For example, Exir recorded a 44.78% increase in Sales Value despite a 22.69% decrease in Sales Volume.

### Distributor Performance

The top 10 distributors were selected based on Sales Volume in 1402.

Key observations:

- **Darou Pakhsh Distribution** ranked first with approximately 5.00 billion units, followed by **Hejrat Distribution** with 4.66 billion units.
- **Alborz Distribution** ranked third with approximately 4.11 billion units.
- **Elite Darou** recorded the highest Sales Volume growth among distributors with sales in both years, increasing by 16.58%.
- **Razi Distribution** and **Exir Pharmaceutical Distribution** entered the top 10 in 1402, with no sales recorded for either distributor in 1401.

Regarding Sales Value:

- All distributors with sales in both years recorded positive Sales Value growth.
- **Elite Darou** achieved the highest Sales Value growth among these distributors, increasing by 61.09%.
- Darou Pakhsh Distribution recorded a 29.75% increase in Sales Value despite a 19.97% decline in Sales Volume.
- Hejrat Distribution and Alborz Distribution also experienced declining Sales Volume while their Sales Value increased.

These findings highlight the difference between distributor performance measured by Sales Value and Sales Volume.

### ATC Level 1 Analysis

The ATC analysis compares pharmaceutical sales across therapeutic categories using the first character of each ATC code.

Key observations for 1402:

- **Group A** recorded the highest Sales Value, accounting for 17.08% of total Sales Value.
- **Group J** ranked second in Sales Value with a 14.96% contribution.
- **Group L** recorded the highest Sales Value growth among categories with data in both years, increasing by 108.72%.
- **Group N** accounted for the largest share of Sales Volume at 22.40%, followed by Groups A and C with 20.58% and 18.68%, respectively.
- **Group V** recorded the highest Sales Volume growth, increasing by 43.37%, although its contribution to total Sales Volume remained below 1%.
- Groups L and S also experienced Sales Volume growth, while the other categories with data in both years recorded declines.

The results show that the leading categories differ depending on whether performance is measured by Sales Value or Sales Volume. For example, Group L accounted for 12.19% of total Sales Value but only 0.66% of Sales Volume in 1402.

The `Unknown` category appears only in 1401 because some products did not have an ATC code. Therefore, a direct year-over-year comparison is not available for this category.

### OTC vs. Rx Analysis

The analysis compares sales performance between over-the-counter (OTC) and prescription (Rx) products.

Key observations:

- Rx products accounted for approximately 89.17% of total Sales Value in 1402, while OTC products represented 10.83%.
- Rx products contributed 79.17% of total Sales Volume, compared with 20.83% for OTC products.
- Sales Value increased by 57.37% for Rx products and 29.87% for OTC products.
- Sales Volume declined for both categories, decreasing by 6.18% for Rx and 7.05% for OTC products.

These results indicate that Rx products represent the largest share of the pharmaceutical market in terms of both Sales Value and Sales Volume. Both categories experienced higher Sales Value despite lower Sales Volume.

## Data Assumptions and Business Rules

- The year is derived from the source Excel filename.
- `sales_volume` represents the number of units sold and is extracted from the Persian source column `فروش عددی`.
- `sales_value` represents consumer sales value in IRR and is extracted from `فروش ریالی مصرف کننده`.
- Negative sales records are preserved.
- Inconsistencies in `units_per_package` are not used to recalculate sales volume; the original sales volume is treated as authoritative.
- The product dimension uses a combination of IRC and year as its business key.
- OTC values are interpreted as follows:
  - `1` = OTC
  - `0` = Prescription (Rx)
- ATC Level 1 is derived from the first character of the ATC code.
- Missing ATC codes are categorized as `Unknown`.

## How to Run the Project

### 1. Clone the Repository

```bash
git clone https://github.com/nadernazari/pharma-analytics.git
cd pharma-analytics
```

### 2. Install Dependencies

```bash
uv sync
```

### 3. Configure the Database Connection

Create a `.env` file in the project root based on `.env.example`.

```env
DATABASE_URL=postgresql+psycopg://pharma_user:YOUR_PASSWORD@localhost:5432/pharma_analytics
```

Replace `YOUR_PASSWORD` with your PostgreSQL user's password.

### 4. Create the Database

Create a PostgreSQL database named `pharma_analytics`.

Then execute the SQL script:

```text
sql/DatabaseAndTables/ddl.SQL
```

### 5. Run the ETL Scripts

Run the extraction and loading scripts:

```bash
uv run python src/pharma_analytics/extract.py
uv run python src/pharma_analytics/load_dimensions.py
```

### 6. Run the Dashboard

```bash
uv run streamlit run dashboard/app.py
```

The dashboard will be available at:

```text
http://localhost:8501
```

## Repository

GitHub: https://github.com/nadernazari/pharma-analytics