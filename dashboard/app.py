import streamlit as st
import plotly.express as px
import pandas as pd
import os

from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text


st.set_page_config(
    page_title="Pharma Analytics",
    layout="wide"
)
st.markdown("""
<style>
    .block-container {
        padding-top: 1rem;
        padding-bottom: 0.5rem;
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
</style>
""", unsafe_allow_html=True)

st.title("Pharma Analytics Dashboard")
st.subheader("Sales Overview | 1401 vs 1402")


# Database connection
project_path = Path(__file__).resolve().parents[1]
load_dotenv(project_path / ".env")

engine = create_engine(os.getenv("DATABASE_URL"))


# Read data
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


# Calculate growth
sales_value_growth = (
    (df.iloc[1]["sales_value"] - df.iloc[0]["sales_value"])
    / df.iloc[0]["sales_value"]
) * 100

sales_volume_growth = (
    (df.iloc[1]["sales_volume"] - df.iloc[0]["sales_volume"])
    / df.iloc[0]["sales_volume"]
) * 100


# Prepare data
df["year"] = df["year"].astype(str)
df["sales_value_billion"] = df["sales_value"] / 1_000_000_000
df["sales_volume_billion"] = df["sales_volume"] / 1_000_000_000


# KPI Cards
col1, col2 = st.columns(2)

col1.metric(
    "Sales Value Growth",
    f"{sales_value_growth:+.2f}%"
)

col2.metric(
    "Sales Volume Growth",
    f"{sales_volume_growth:+.2f}%"
)


st.divider()

# Charts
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

    engine.dispose()