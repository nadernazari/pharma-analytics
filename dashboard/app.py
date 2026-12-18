import streamlit as st
import plotly.express as px
import pandas as pd
import os

from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text


# Page configuration
st.set_page_config(
    page_title="Pharma Analytics",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .block-container {
        padding-top: 1rem;
        padding-bottom: 0.5rem;
        padding-left: 1.5rem;
        padding-right: 1.5rem;
    }

    h1 {
        font-size: 1.6rem !important;
        padding-bottom: 0;
    }

    h2 {
        font-size: 0.8rem !important;
    }

    [data-testid="stMetric"] {
        padding: 2px 5px !important;
        min-height: 30px !important;
    }

    [data-testid="stMetricLabel"] {
        font-size: 0.8rem !important;
        margin-bottom: 0 !important;
    }

    [data-testid="stMetricValue"] {
        font-size: 1.3rem !important;
        line-height: 1 !important;
    }

    div[data-testid="column"] {
        padding-left: 0.3rem;
        padding-right: 0.3rem;
    }

    div[data-testid="stHorizontalBlock"] {
        gap: 0.5rem;
    }

    hr {
        margin-top: 0px !important;
        margin-bottom: 0px !important;
    }

    .chart-title {
        font-size: 18px !important;
        font-weight: 600;
        text-align: center;
        margin-top: 10px !important;
        margin-bottom: 15px !important;
        padding: 5px 0;
        line-height: 1.5;
        color: inherit;
    }

    div[data-testid="stPlotlyChart"] {
        padding-top: 0px !important;
        margin-top: 0px !important;
    }

    div[data-testid="stVerticalBlock"] {
        gap: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# Database connection
project_path = Path(__file__).resolve().parents[1]
load_dotenv(project_path / ".env")

engine = create_engine(os.getenv("DATABASE_URL"))


# Sidebar navigation
st.sidebar.title("Pharma Analytics")

page = st.sidebar.radio(
    "Navigation",
    [
        "Sales Overview",
        "Supplier Analysis",
        "Distributor Analysis",
        "ATC Analysis",
        "OTC vs. RX Analysis"
    ]
)

def format_number(value):
    return f"{value:,.0f}"

# Calculate growth
def calculate_growth(value_1401, value_1402):

    if value_1401 == 0:
        return None

    return ((value_1402 - value_1401) / value_1401) * 100


# --------------------------------------------------
# Sales Overview
# --------------------------------------------------

def show_sales_overview():

    st.title("Pharma Analytics Dashboard")
    st.subheader("Sales Overview | 1401 vs 1402")

    query = """
    SELECT
        year,
        SUM(sales_value) AS sales_value,
        SUM(sales_volume) AS sales_volume
    FROM fact_pharma_sales
    GROUP BY year
    ORDER BY year;
    """

    with engine.connect() as connection:
        df = pd.read_sql(text(query), connection)

    sales_value_growth = calculate_growth(
        df.iloc[0]["sales_value"],
        df.iloc[1]["sales_value"]
    )

    sales_volume_growth = calculate_growth(
        df.iloc[0]["sales_volume"],
        df.iloc[1]["sales_volume"]
    )

    df["year"] = df["year"].astype(str)
    df["sales_value_billion"] = df["sales_value"] / 1_000_000_000
    df["sales_volume_billion"] = df["sales_volume"] / 1_000_000_000

    col1, col2 = st.columns(2)

    col1.metric(
        "Sales Value Growth",
        f"{sales_value_growth:+.2f}%"
    )

    col2.metric(
        "Sales Volume Growth",
        f"{sales_volume_growth:+.2f}%"
    )

    st.markdown("""
    <style>
        hr {
            margin-top: -15px !important;
            margin-bottom: -15px !important;
        }

        div[data-testid="stPlotlyChart"] {
            margin-top: -10px !important;
        }
    </style>
    <hr>
""", unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:

        fig1 = px.bar(
            df,
            x="year",
            y="sales_value_billion",
            title="Sales Value (Billion IRR)",
            text="sales_value_billion"
        )

        fig1.update_traces(
            texttemplate="%{y:,.0f}",
            textposition="outside"
        )

        fig1.update_layout(
            height=350,
            margin=dict(l=20, r=20, t=60, b=30),
            xaxis_title="Year",
            yaxis_title="Billion IRR",
            xaxis=dict(type="category"),
            showlegend=False
        )

        st.plotly_chart(fig1, use_container_width=True)

    with col2:

        fig2 = px.bar(
            df,
            x="year",
            y="sales_volume_billion",
            title="Sales Volume (Billion Units)",
            text="sales_volume_billion"
        )

        fig2.update_traces(
            texttemplate="%{y:,.2f}",
            textposition="outside"
        )

        fig2.update_layout(
            height=350,
            margin=dict(l=20, r=20, t=60, b=30),
            xaxis_title="Year",
            yaxis_title="Billion Units",
            xaxis=dict(type="category"),
            showlegend=False
        )

        st.plotly_chart(fig2, use_container_width=True)


# --------------------------------------------------
# Supplier Analysis
# --------------------------------------------------

def show_supplier_analysis():

    st.title("Supplier Analysis")
    st.subheader("Top 10 Suppliers by Sales Value | 1402")

    query = """
    WITH T1 AS (
        SELECT
            supplier_key,
            SUM(sales_value) AS sales_value_1402
        FROM fact_pharma_sales
        WHERE year = 1402
        GROUP BY supplier_key
        ORDER BY sales_value_1402 DESC
        LIMIT 10
    )

    SELECT
        ds.supplier_name,
        fps.supplier_key,

        SUM(CASE
            WHEN fps.year = 1401
            THEN fps.sales_value ELSE 0
        END) AS sales_value_1401,

        SUM(CASE
            WHEN fps.year = 1402
            THEN fps.sales_value ELSE 0
        END) AS sales_value_1402,

        SUM(CASE
            WHEN fps.year = 1401
            THEN fps.sales_volume ELSE 0
        END) AS sales_volume_1401,

        SUM(CASE
            WHEN fps.year = 1402
            THEN fps.sales_volume ELSE 0
        END) AS sales_volume_1402

    FROM fact_pharma_sales fps

    INNER JOIN dim_supplier ds
        ON fps.supplier_key = ds.supplier_key

    INNER JOIN T1
        ON T1.supplier_key = fps.supplier_key

    GROUP BY
        ds.supplier_name,
        fps.supplier_key

    ORDER BY MAX(T1.sales_value_1402) DESC;
    """

    with engine.connect() as connection:
        df = pd.read_sql(text(query), connection)

    # Calculate total values
    total_value_1401 = df["sales_value_1401"].sum()
    total_value_1402 = df["sales_value_1402"].sum()

    total_volume_1401 = df["sales_volume_1401"].sum()
    total_volume_1402 = df["sales_volume_1402"].sum()

    value_growth = calculate_growth(
        total_value_1401,
        total_value_1402
    )

    volume_growth = calculate_growth(
        total_volume_1401,
        total_volume_1402
    )

    # KPI Cards
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Sales Value (Billion IRR)",
        f"{total_value_1402 / 1_000_000_000:,.2f}"
    )

    col2.metric(
        "Sales Value Growth",
        f"{value_growth:+.2f}%" if value_growth is not None else "N/A"
    )

    col3.metric(
        "Sales Volume (Billion Units)",
        f"{total_volume_1402 / 1_000_000_000:,.2f}"
    )

    col4.metric(
        "Sales Volume Growth",
        f"{volume_growth:+.2f}%" if volume_growth is not None else "N/A"
    )

    st.divider()

    # Prepare Sales Value chart
    df["sales_value_1401_billion"] = (
        df["sales_value_1401"] / 1_000_000_000
    )

    df["sales_value_1402_billion"] = (
        df["sales_value_1402"] / 1_000_000_000
    )

    value_df = df.melt(
        id_vars="supplier_name",
        value_vars=[
            "sales_value_1401_billion",
            "sales_value_1402_billion"
        ],
        var_name="year",
        value_name="sales_value"
    )

    value_df["year"] = value_df["year"].map({
        "sales_value_1401_billion": "1401",
        "sales_value_1402_billion": "1402"
    })

    # Prepare Sales Volume chart
    df["sales_volume_1401_billion"] = (
        df["sales_volume_1401"] / 1_000_000_000
    )

    df["sales_volume_1402_billion"] = (
        df["sales_volume_1402"] / 1_000_000_000
    )

    volume_df = df.melt(
        id_vars="supplier_name",
        value_vars=[
            "sales_volume_1401_billion",
            "sales_volume_1402_billion"
        ],
        var_name="year",
        value_name="sales_volume"
    )

    volume_df["year"] = volume_df["year"].map({
        "sales_volume_1401_billion": "1401",
        "sales_volume_1402_billion": "1402"
    })

    # Charts
    col1, col2 = st.columns(2)

    with col1:

        fig1 = px.bar(
            value_df,
            x="sales_value",
            y="supplier_name",
            color="year",
            barmode="group",
            orientation="h",
            title="Sales Value per Supplier (Billion IRR)"
        )

        fig1.update_layout(
            height=500,
            margin=dict(l=20, r=20, t=60, b=30),
            xaxis_title="Billion IRR",
            yaxis_title="Supplier",
            legend_title="Year",
            yaxis=dict(categoryorder="array", categoryarray=df["supplier_name"].tolist()[::-1])
        )

        st.plotly_chart(fig1, use_container_width=True)

    with col2:

        fig2 = px.bar(
            volume_df,
            x="sales_volume",
            y="supplier_name",
            color="year",
            barmode="group",
            orientation="h",
            title="Sales Volume per Supplier (Billion Units)"
        )

        fig2.update_layout(
            height=500,
            margin=dict(l=20, r=20, t=60, b=30),
            xaxis_title="Billion Units",
            yaxis_title="Supplier",
            legend_title="Year",
            yaxis=dict(categoryorder="array", categoryarray=df["supplier_name"].tolist()[::-1])
        )

        st.plotly_chart(fig2, use_container_width=True)

# --------------------------------------------------
# Distributor Analysis
# --------------------------------------------------
def show_distributor_analysis():
    st.title("Distributor Analysis")
    st.caption("Top 10 distributors ranked by Sales Volume in 1402")

    query = text("""
        WITH T1 AS (
            SELECT
                distributor_key,
                SUM(sales_volume) AS rank_sales_volume
            FROM fact_pharma_sales
            WHERE year = 1402
            GROUP BY distributor_key
            ORDER BY rank_sales_volume DESC
            LIMIT 10
        ),
        T2 AS (
            SELECT
                dd.distributor_key,
                dd.distributor_name,
                T1.rank_sales_volume,

                SUM(CASE WHEN fps.year = 1401
                    THEN fps.sales_volume ELSE 0 END) AS sales_volume_1401,

                SUM(CASE WHEN fps.year = 1402
                    THEN fps.sales_volume ELSE 0 END) AS sales_volume_1402,

                SUM(CASE WHEN fps.year = 1401
                    THEN fps.sales_value ELSE 0 END) AS sales_value_1401,

                SUM(CASE WHEN fps.year = 1402
                    THEN fps.sales_value ELSE 0 END) AS sales_value_1402

            FROM fact_pharma_sales fps
            INNER JOIN dim_distributor dd
                ON fps.distributor_key = dd.distributor_key
            INNER JOIN T1
                ON fps.distributor_key = T1.distributor_key
            GROUP BY
                dd.distributor_key,
                dd.distributor_name,
                T1.rank_sales_volume
        )
        SELECT
            *,
            ROUND(
                (sales_volume_1402 - sales_volume_1401) * 100.0
                / NULLIF(sales_volume_1401, 0), 2
            ) AS sales_volume_growth,

            ROUND(
                (sales_value_1402 - sales_value_1401) * 100.0
                / NULLIF(sales_value_1401, 0), 2
            ) AS sales_value_growth

        FROM T2
        ORDER BY rank_sales_volume DESC
    """)

    df = pd.read_sql(query, engine)

    # KPI Metrics
    total_volume_1401 = df["sales_volume_1401"].sum()
    total_volume_1402 = df["sales_volume_1402"].sum()

    total_value_1401 = df["sales_value_1401"].sum()
    total_value_1402 = df["sales_value_1402"].sum()

    volume_growth = (
        (total_volume_1402 - total_volume_1401)
        / total_volume_1401 * 100
    )

    value_growth = (
        (total_value_1402 - total_value_1401)
        / total_value_1401 * 100
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Sales Volume (1402)",
        f"{total_volume_1402 / 1e9:,.2f} Billion",
        f"{volume_growth:,.2f}%"
    )

    col2.metric(
        "Sales Value (1402)",
        f"{total_value_1402 / 1e9:,.2f} Billion",
        f"{value_growth:.2f}%"
    )

    col3.metric(
        "Volume Growth",
        f"{volume_growth:.2f}%"
    )

    col4.metric(
        "Value Growth",
        f"{value_growth:.2f}%"
    )

    st.divider()

    # Sales Volume Chart
    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            "<p style='font-size: 20px; font-weight: 600;'>"
            "Sales Volume – Top 10 Distributors</p>",
            unsafe_allow_html=True
        )

        volume_df = df.melt(
            id_vars="distributor_name",
            value_vars=["sales_volume_1401", "sales_volume_1402"],
            var_name="Year",
            value_name="Sales Volume"
        )

        volume_df["Year"] = volume_df["Year"].map({
            "sales_volume_1401": "1401",
            "sales_volume_1402": "1402"
        })

        volume_df["Sales Volume"] = volume_df["Sales Volume"] / 1e9

        fig_volume = px.bar(
            volume_df,
            x="Sales Volume",
            y="distributor_name",
            color="Year",
            barmode="group",
            orientation="h",
            labels={
                "distributor_name": "Distributor",
                "Sales Volume": "Sales Volume (Billion)"
            }
        )

        fig_volume.update_layout(
            yaxis={
                "categoryorder": "array",
                "categoryarray": df["distributor_name"].tolist()[::-1]
            },
            height=550,
            yaxis_title=None
        )

        fig_volume.update_xaxes(tickformat=",.0f")

        st.plotly_chart(fig_volume, use_container_width=True)


    with col2:
        st.markdown(
            "<p style='font-size: 20px; font-weight: 600;'>"
            "Sales Value – Same Top 10 Distributors</p>",
            unsafe_allow_html=True
        )

        value_df = df.melt(
            id_vars="distributor_name",
            value_vars=["sales_value_1401", "sales_value_1402"],
            var_name="Year",
            value_name="Sales Value"
        )

        value_df["Year"] = value_df["Year"].map({
            "sales_value_1401": "1401",
            "sales_value_1402": "1402"
        })

        value_df["Sales Value"] = value_df["Sales Value"] / 1e9

        fig_value = px.bar(
            value_df,
            x="Sales Value",
            y="distributor_name",
            color="Year",
            barmode="group",
            orientation="h",
            labels={
                "distributor_name": "Distributor",
                "Sales Value": "Sales Value (Billion IRR)"
            }
        )

        fig_value.update_layout(
            yaxis={
                "categoryorder": "array",
                "categoryarray": df["distributor_name"].tolist()[::-1]
            },
            height=550,
            yaxis_title=None
        )

        fig_value.update_xaxes(tickformat=",.0f")

        st.plotly_chart(fig_value, use_container_width=True)
# --------------------------------------------------
# ATC Analysis
# --------------------------------------------------

def show_atc_analysis():

    st.title("ATC Analysis")
    st.subheader("Sales Performance by ATC Level 1 | 1401 vs 1402")

    query = """
    WITH T AS (
        SELECT
            fps.year,
            COALESCE(UPPER(LEFT(dp.atc_code, 1)), 'Unknown') AS atc_level1,
            SUM(fps.sales_value)::NUMERIC AS sales_value,
            SUM(fps.sales_volume)::NUMERIC AS sales_volume
        FROM fact_pharma_sales fps
        INNER JOIN dim_product dp
            ON fps.product_key = dp.product_key
        GROUP BY
            fps.year,
            COALESCE(UPPER(LEFT(dp.atc_code, 1)), 'Unknown')
    )

    SELECT
        year,
        atc_level1,
        sales_value,
        sales_volume,

        sales_value /
            NULLIF(SUM(sales_value) OVER (PARTITION BY year), 0) * 100
            AS sales_value_percentage,

        sales_volume /
            NULLIF(SUM(sales_volume) OVER (PARTITION BY year), 0) * 100
            AS sales_volume_percentage

    FROM T
    ORDER BY atc_level1, year;
    """

    with engine.connect() as connection:
        df = pd.read_sql(text(query), connection)

    df["year"] = df["year"].astype(str)

    # Convert sales measures to billions
    df["sales_value_billion"] = df["sales_value"] / 1e9
    df["sales_volume_billion"] = df["sales_volume"] / 1e9

    # --------------------------------------------------
    # Row 1: Sales Value and Sales Volume
    # --------------------------------------------------

    col1, col2 = st.columns(2)

    with col1:

        st.markdown(
            '<p class="chart-title">Sales Value by ATC Level 1 (Billion IRR)</p>',
            unsafe_allow_html=True
        )

        fig_value = px.bar(
            df,
            x="atc_level1",
            y="sales_value_billion",
            color="year",
            barmode="group",
            labels={
                "atc_level1": "ATC Level 1",
                "sales_value_billion": "Sales Value (Billion IRR)",
                "year": "Year"
            }
        )

        fig_value.update_layout(
            height=400,
            margin=dict(l=20, r=20, t=20, b=30),
            xaxis_title="ATC Level 1",
            yaxis_title="Billion IRR",
            legend_title="Year"
        )

        fig_value.update_yaxes(tickformat=",.0f")

        st.plotly_chart(fig_value, use_container_width=True)

    with col2:

        st.markdown(
            '<p class="chart-title">Sales Volume by ATC Level 1 (Billion Units)</p>',
            unsafe_allow_html=True
        )

        fig_volume = px.bar(
            df,
            x="atc_level1",
            y="sales_volume_billion",
            color="year",
            barmode="group",
            labels={
                "atc_level1": "ATC Level 1",
                "sales_volume_billion": "Sales Volume (Billion Units)",
                "year": "Year"
            }
        )

        fig_volume.update_layout(
            height=400,
            margin=dict(l=20, r=20, t=20, b=30),
            xaxis_title="ATC Level 1",
            yaxis_title="Billion Units",
            legend_title="Year"
        )

        fig_volume.update_yaxes(tickformat=",.0f")

        st.plotly_chart(fig_volume, use_container_width=True)

    st.divider()

# --------------------------------------------------
# Row 2: Sales Value and Sales Volume Contribution
# --------------------------------------------------

    col1, col2 = st.columns(2)

    with col1:

        st.markdown(
            '<p class="chart-title">Sales Value Contribution by ATC Level 1 (%)</p>',
            unsafe_allow_html=True
        )
        
        fig_value_pct = px.bar(
            df,
            x="year",
            y="sales_value_percentage",
            color="atc_level1",
            barmode="relative",
            labels={
                "year": "Year",
                "sales_value_percentage": "Contribution (%)",
                "atc_level1": "ATC Level 1"
            }
        )

        fig_value_pct.update_layout(
            height=400,
            margin=dict(l=20, r=20, t=20, b=30),
            xaxis_title="Year",
            yaxis_title="Contribution (%)",
            legend_title="ATC Level 1"
        )

        fig_value_pct.update_yaxes(
            range=[0, 100],
            ticksuffix="%",
            tickformat=".0f"
        )

        st.plotly_chart(fig_value_pct, use_container_width=True)

    with col2:

        st.markdown(
            '<p class="chart-title">Sales Volume Contribution by ATC Level 1 (%)</p>',
            unsafe_allow_html=True
        )

        fig_volume_pct = px.bar(
            df,
            x="year",
            y="sales_volume_percentage",
            color="atc_level1",
            barmode="relative",
            labels={
                "year": "Year",
                "sales_volume_percentage": "Contribution (%)",
                "atc_level1": "ATC Level 1"
            }
        )

        fig_volume_pct.update_layout(
            height=400,
            margin=dict(l=20, r=20, t=20, b=30),
            xaxis_title="Year",
            yaxis_title="Contribution (%)",
            legend_title="ATC Level 1"
        )

        fig_volume_pct.update_yaxes(
            range=[0, 100],
            ticksuffix="%",
            tickformat=".0f"
        )

        st.plotly_chart(fig_volume_pct, use_container_width=True)
# --------------------------------------------------
# OTC vs. RX Analysis
# --------------------------------------------------
def show_otc_analysis():

    st.title("OTC vs. Rx Analysis")

    query = """
        SELECT
            dp."OTC",
            fps.year,
            SUM(fps.sales_value) AS sales_value,
            SUM(fps.sales_volume) AS sales_volume
        FROM fact_pharma_sales fps
        INNER JOIN dim_product dp
            ON fps.product_key = dp.product_key
        GROUP BY
            dp."OTC",
            fps.year
        ORDER BY
            dp."OTC",
            fps.year
    """

    df = pd.read_sql(query, engine)

    # Replace OTC flag with category names
    df["category"] = df["OTC"].map({
        0: "Rx",
        1: "OTC"
    })

    # Convert values to billions
    df["sales_value_billion"] = df["sales_value"] / 1_000_000_000
    df["sales_volume_billion"] = df["sales_volume"] / 1_000_000_000

    # Calculate contribution percentages
    df["sales_value_percentage"] = (
        df["sales_value"]
        / df.groupby("year")["sales_value"].transform("sum")
        * 100
    )

    df["sales_volume_percentage"] = (
        df["sales_volume"]
        / df.groupby("year")["sales_volume"].transform("sum")
        * 100
    )
    # Treat year as a categorical variable
    df["year"] = df["year"].astype(str)
    
    # First row: Sales Value and Sales Volume
    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            '<div class="chart-title">Sales Value by OTC Status (Billion IRR)</div>',
            unsafe_allow_html=True
        )

        fig = px.bar(
            df,
            x="category",
            y="sales_value_billion",
            color="year",
            barmode="group",
            text_auto=",.2f",
            labels={
                "category": "Product Type",
                "sales_value_billion": "Sales Value (Billion IRR)",
                "year": "Year"
            }
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown(
            '<div class="chart-title">Sales Volume by OTC Status (Billion Units)</div>',
            unsafe_allow_html=True
        )

        fig = px.bar(
            df,
            x="category",
            y="sales_volume_billion",
            color="year",
            barmode="group",
            text_auto=".2f",
            labels={
                "category": "Product Type",
                "sales_volume_billion": "Sales Volume (Billion Units)",
                "year": "Year"
            }
        )

        st.plotly_chart(fig, use_container_width=True)

    # Second row: Contribution
    col3, col4 = st.columns(2)

    with col3:
        st.markdown(
            '<div class="chart-title">Sales Value Contribution by OTC Status (%)</div>',
            unsafe_allow_html=True
        )

        fig = px.bar(
            df,
            x="year",
            y="sales_value_percentage",
            color="category",
            barmode="relative",
            text_auto=".1f",
            labels={
                "year": "Year",
                "sales_value_percentage": "Sales Value Contribution (%)",
                "category": "Product Type"
            }
        )

        fig.update_layout(
            yaxis=dict(range=[0, 100], ticksuffix="%")
        )

        st.plotly_chart(fig, use_container_width=True)

    with col4:
        st.markdown(
            '<div class="chart-title">Sales Volume Contribution by OTC Status (%)</div>',
            unsafe_allow_html=True
        )

        fig = px.bar(
            df,
            x="year",
            y="sales_volume_percentage",
            color="category",
            barmode="relative",
            text_auto=".1f",
            labels={
                "year": "Year",
                "sales_volume_percentage": "Sales Volume Contribution (%)",
                "category": "Product Type"
            }
        )

        fig.update_layout(
            yaxis=dict(range=[0, 100], ticksuffix="%")
        )

        st.plotly_chart(fig, use_container_width=True)
# --------------------------------------------------
# Page navigation
# --------------------------------------------------

if page == "Sales Overview":
    show_sales_overview()

elif page == "Supplier Analysis":
    show_supplier_analysis()

elif page == "Distributor Analysis":
    show_distributor_analysis()

elif page == "ATC Analysis":
    show_atc_analysis()

elif page == "OTC vs. RX Analysis":
    show_otc_analysis()