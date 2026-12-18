# %%
# import libaries
import pandas as pd
from pathlib import Path
import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
#####################################################################
# %%
# read data
project_path = Path(__file__).resolve().parents[2]

data_path = project_path / "data" / "raw"
df1 = pd.read_excel(data_path / "1401.xlsx",
                    dtype={"IRC": "string","کد ژنریک": "string","فروش ریالی مصرف کننده": "Int64"})
df2 = pd.read_excel(data_path / "1402.xlsx",
                    dtype={"IRC": "string","کد ژنریک": "string","فروش ریالی مصرف کننده": "Int64"})
#####################################################################
# %%
# Cleaning and check data
# add year column
df1["year"] = 1401
df2["year"] = 1402

# create one data set
df = pd.concat([df1, df2], ignore_index=True)

# rename columns
df = df.rename(columns={
    "نام شرکت تولید کننده": "manufacturer",
    "نام شرکت تامین کننده": "supplier",
    "نام صاحب برند": "brand_owner",
    "توزیع کننده": "distributor",
    "IRC": "IRC",
    "کشور تولید  کننده": "manufacturer_country",
    "نام برند": "brand_name",
    "نام لاتین برند": "brand_name_english",
    "نام ژنریک": "generic_name",
    "نام ماده موثره": "active_ingredient",
    "تعداد فروش (بسته)": "package_sales",
    "تعداد در بسته": "units_per_package",
    "فروش عددی": "sales_volume",
    "فروش ریالی مصرف کننده": "sales_value",
    "کد ژنریک": "generic_code",
    "OTC": "OTC",
    "بیولوژیک": "biological_flag",
    "ثبتی/فوریتی": "registration_type",
    "تولیدی/وارداتی": "product_origin",
    "ATC Code": "atc_code"
})

# data overview
print(f"Dimensions:{df.shape}")
df.info()
print(df.groupby("year").apply(lambda x: x.isnull().sum()).T)
print(f"\ncolumn data types:\n{df.dtypes}")
#print(f"\ncolumn names:{df.columns.tolist()}")

# %%
# check duplicate records
key_columns = ["IRC", "supplier", "distributor", "year"]

duplicate_count = df.duplicated(subset=key_columns).sum()

print(f"\nDuplicate records: {duplicate_count}")

if duplicate_count > 0:
    duplicates = df[df.duplicated(subset=key_columns, keep=False)]
    print(duplicates.sort_values(key_columns).head(20))


#output_path = project_path / "data" / "processed" / "pharma_sales.csv"
#df.to_csv(output_path, index=False, encoding="utf-8-sig")
## --------------------------------------------------------------------

# %%
# check negative values
negative_sales_value = df[df["sales_value"] < 0].groupby("year").size()
negative_sales_volume = df[df["sales_volume"] < 0].groupby("year").size()
print(f"Negative sales value: {negative_sales_value}")
print(f"\nNegative sales volume: {negative_sales_volume}")

# negative records
negative_sales = df[(df["sales_volume"] < 0) | (df["sales_value"] < 0)]
negative_sales = negative_sales[["IRC","package_sales","units_per_package","sales_volume","sales_value"]]

print(negative_sales.to_string(index=False))

# %%
# check flag values
print(f"\nOTC values: {df["OTC"].value_counts(dropna=False)}")
print(f"\nBiological values: {df["biological_flag"].value_counts(dropna=False)}")

# %%
# yearly summary

summary = df.groupby("year").agg(
    total_records=("IRC", "count"),
    unique_products=("IRC", "nunique"),
    unique_suppliers=("supplier", "nunique"),
    unique_distributors=("distributor", "nunique"),
    total_volume=("sales_volume", "sum"),
    total_value=("sales_value", "sum")
)

print("\nYearly Summary:")
print(summary)
# %%
'''# check inconsistent product attributes

product_columns = [
    "manufacturer",
    "brand_name",
    "generic_name",
    "active_ingredient",
    "generic_code",
    "units_per_package",
    "atc_code"
]

print("\nInconsistencies by column:")

for col in product_columns:
    count = (df.groupby(["IRC", "year"])[col].nunique(dropna=False) > 1).sum()
    print(f"{col}: {count}")'''

# %%
# check sales volume calculation
df["calculated_volume"] = (df["package_sales"] * df["units_per_package"])
invalid_volume = df[df["calculated_volume"] != df["sales_volume"]]
print("Invalid volume records:", len(invalid_volume))

# check volume differences
df["volume_difference"] = df["sales_volume"] - df["calculated_volume"]
print("\nInvalid records by year:")
print(df[df["volume_difference"] != 0].groupby("year").size())
print("\nVolume difference summary:")
print(df[df["volume_difference"] != 0].groupby("year")["volume_difference"].agg(["count", "sum", "min", "max"]))
# %%
df["manufacturer"].unique()
# %%

# load database configuration
load_dotenv(project_path / ".env")

# connect to PostgreSQL
engine = create_engine(os.getenv("DATABASE_URL"))

# load data into PostgreSQL
with engine.begin() as connection:

    # clear previous staging data
    connection.execute(text("TRUNCATE TABLE stg_pharma_sales"))

    # insert new data
    df.to_sql(
        name="stg_pharma_sales",
        con=connection,
        if_exists="append",
        index=False,
        chunksize=2000
    )

print("Data successfully loaded into PostgreSQL.")
# %%
len(df["distributor"].unique())
# %%
