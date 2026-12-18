# Pharma Analytics

## Project Overview

This project analyzes pharmaceutical sales data for the years 1401 and 1402 using Python, PostgreSQL, SQL, and Streamlit.

The main objective is to build a data pipeline, design a relational data warehouse, perform business analysis, and present key findings through an interactive dashboard.

## Technologies Used

- **Python** – Data extraction, transformation, and loading
- **Pandas** – Data processing and analysis
- **PostgreSQL** – Relational database and data warehouse
- **SQL** – Business analysis and reporting
- **SQLAlchemy** – Database connectivity
- **Streamlit** – Dashboard development
- **Plotly** – Data visualization
- **uv** – Python dependency and environment management

## Business Questions

The analysis addresses the following business questions:

1. Compare total Sales Value and Sales Volume between 1401 and 1402.
2. Calculate Sales Value growth rate from 1401 to 1402.
3. Calculate Sales Volume growth rate from 1401 to 1402.
4. Identify the top 10 suppliers by Sales Value in 1402 and compare their performance with 1401.
5. Compare Sales Volume for the same top 10 suppliers.
6. Identify the top 10 distributors by Sales Volume in 1402 and compare their performance with 1401.
7. Compare Sales Value for the same top 10 distributors.
8. Analyze Sales Value and Sales Volume by ATC Level 1.
9. Analyze the percentage contribution of each ATC Level 1 category to total Sales Value and Sales Volume.
10. Compare Sales Value and Sales Volume between OTC and prescription products.

## Project Structure

```text
pharma-analytics/
│
├── dashboard/
│   ├── app.py
│   └── screenshots/
│       └── sales_overview.png
│
├── data/
│   └── raw/
│       ├── 1401.xlsx
│       └── 1402.xlsx
│
├── sql/
│   ├── DatabaseAndTables/
│   │   └── ddl.SQL
│   └── Questions/
│       ├── q1.sql
│       ├── q2.sql
│       ├── q3.sql
│       ├── q4.sql
│       ├── q5.sql
│       ├── q6.sql
│       ├── q7.sql
│       ├── q8.sql
│       ├── q9.sql
│       └── q10.sql
│
├── src/
│   └── pharma_analytics/
│       ├── extract.py
│       └── load_dimensions.py
│
├── .env.example
├── .gitignore
├── .python-version
├── pyproject.toml
├── uv.lock
└── README.md
```

## Data Pipeline

The project follows an ETL workflow:

1. **Extract:** Read pharmaceutical sales data from Excel files for 1401 and 1402.
2. **Transform:** Rename columns, add the year attribute, combine datasets, and perform data quality checks.
3. **Load:** Load the processed data into PostgreSQL staging and dimensional tables.
4. **Analyze:** Execute SQL queries to answer the business questions.
5. **Visualize:** Present key findings through a Streamlit dashboard.

## Database Design

The PostgreSQL database follows a dimensional modeling approach.

Main tables:

- `stg_pharma_sales` – Staging table containing the extracted sales records.
- `dim_year` – Year dimension.
- `dim_supplier` – Supplier dimension.
- `dim_distributor` – Distributor dimension.
- `dim_product` – Product dimension.
- `fact_pharma_sales` – Fact table containing sales measures and dimension keys.

The fact table stores Sales Value, Sales Volume, package sales, and units per package.

## Key Findings

| Metric | 1401 | 1402 | Growth |
|---|---:|---:|---:|
| Sales Value (IRR) | 1,062,507,886,955,704 | 1,634,538,034,537,490 | +53.84% |
| Sales Volume (Units) | 57,606,675,838 | 53,940,718,165 | -6.36% |

Key observations:

- Sales Value increased by approximately 53.84%.
- Sales Volume decreased by approximately 6.36%.
- The increase in sales value occurred despite a decline in sales volume.

## Dashboard

The project includes an interactive dashboard built with Streamlit and Plotly.

### Sales Overview

This page provides an overview of annual sales performance, including Sales Value and Sales Volume growth rates.

![Sales Overview Dashboard](dashboard/screenshots/sales_overview.png)

### Supplier Analysis

This page compares the Sales Value and Sales Volume of the top 10 suppliers in 1402 against their performance in 1401.

![Supplier Analysis Dashboard](dashboard/screenshots/Supplier_Analysis.png)

## How to Run

### 1. Clone the repository

```bash
git clone <repository-url>
cd pharma-analytics
```

### 2. Install dependencies

This project uses `uv`.

```bash
uv sync
```

### 3. Configure environment variables

Create a `.env` file based on `.env.example`.

```bash
cp .env.example .env
```

Update `DATABASE_URL` with your PostgreSQL connection details.

### 4. Prepare source data

The expected filenames are:

- `1401.xlsx`
- `1402.xlsx`


### 5. Create database tables

Create the PostgreSQL database and execute the DDL script located in:

```text
sql/DatabaseAndTables/ddl.SQL
```

### 6. Run the ETL scripts

```bash
uv run python src/pharma_analytics/extract.py
```

```bash
uv run python src/pharma_analytics/load_dimensions.py
```

### 7. Run the dashboard

```bash
uv run streamlit run dashboard/app.py
```

The dashboard will be available at:

```text
http://localhost:8501
```

## Assumptions and Data Handling

- Sales Volume is taken from the source column `فروش عددی`, representing units sold.
- Sales Value is taken from `فروش ریالی مصرف کننده`, representing consumer sales value in IRR.
- The year attribute is assigned based on the source Excel filename.
- Negative sales records are preserved.
- OTC = 1 is treated as OTC, and OTC = 0 is treated as prescription (Rx).
- ATC Level 1 is derived from the first character of the ATC code.
- Missing ATC classifications are categorized as `Unknown`.
