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

## Business Questions

The analysis addresses the following business questions:

1. Compare Sales Value and Sales Volume between 1401 and 1402.
2. Calculate Sales Value Growth Rate from 1401 to 1402.
3. Calculate Sales Volume Growth Rate from 1401 to 1402.
4. Identify the Top 10 Suppliers by Sales Value in 1402 and compare their performance with 1401.
5. Compare Sales Volume for the same Top 10 Suppliers.
6. Identify the Top 10 Distributors by Sales Volume in 1402 and compare their performance with 1401.
7. Compare Sales Value for the same Top 10 Distributors.
8. Analyze Sales Value and Sales Volume by ATC Level 1.
9. Analyze the percentage contribution of each ATC Level 1 category to total Sales Value and Sales Volume.
10. Compare Sales Value and Sales Volume between OTC and prescription (Rx) products.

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
│   │   ├── 1401.xlsx
│   │   └── 1402.xlsx
│   └── processed/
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

- **dashboard/**: Contains the Streamlit application and dashboard screenshots.
- **data/raw/**: Contains the original pharmaceutical sales Excel files for 1401 and 1402.
- **data/processed/**: Reserved for processed data generated during the ETL process.
- **sql/DatabaseAndTables/**: Contains SQL scripts for database and table creation.
- **sql/Questions/**: Contains SQL queries answering the ten business questions in the assignment.
- **src/pharma_analytics/**: Contains Python scripts for data extraction and dimension loading.
- **pyproject.toml**: Defines project dependencies and configuration.
- **uv.lock**: Locks dependency versions for reproducible environments.
- **.env.example**: Provides an example of the required environment variables.
- **.gitignore**: Specifies files and directories excluded from Git.

## Data Pipeline

The data pipeline consists of the following steps:

1. **Extract:** Read the Excel source files for 1401 and 1402.
2. **Transform:** Clean the data, standardize column names, and combine both years into a single dataset.
3. **Load:** Load the transformed data into the PostgreSQL staging table.
4. **Build Dimensions:** Populate dimension tables for years, suppliers, distributors, and products.
5. **Load Fact Table:** Populate the pharmaceutical sales fact table using the dimension keys.
6. **Analyze:** Execute SQL queries to answer the business questions.
7. **Visualize:** Present the results through interactive Streamlit dashboards.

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