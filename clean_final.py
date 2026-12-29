import sqlite3
import pandas as pd

df = pd.read_csv("Sales.csv", encoding="utf-8-sig")
print("Rows before:", len(df))

# Remove exact duplicate rows
df = df.drop_duplicates()

# Convert text dates into real dates. The file mixes two styles:
# 27/08/14 (day/month/year) and 2014-9-1 (year-month-day)
for col in ["Order Date", "Ship Date"]:
    short = pd.to_datetime(df[col], format="%d/%m/%y", errors="coerce")
    iso = pd.to_datetime(df[col], format="%Y-%m-%d", errors="coerce")
    df[col] = short.fillna(iso)

# Sales cannot be negative here: these are sign errors
print("Negative sales:", (df["Sales Price"] < 0).sum())
df["Sales Price"] = df["Sales Price"].abs()

# Keep one row per Row ID, preferring the row that has a quantity
df = df.sort_values(["Row ID", "Quantity"]).drop_duplicates("Row ID")

# Label missing values instead of guessing them
df["Ship Mode"] = df["Ship Mode"].fillna(
    df.groupby("Order ID")["Ship Mode"].transform("first")
)
df["Ship Mode"] = df["Ship Mode"].fillna("Unknown")

# Flag impossible dates instead of deleting those rows
df["date_issue"] = df["Ship Date"] < df["Order Date"]

# Simpler column names for SQL
# Standardise state names (remove stray symbols, expand short forms)
df["State"] = df["State"].str.replace(r"[^A-Za-z ]", "", regex=True).str.strip()
df["State"] = df["State"].replace(
    {"CA": "California", "NY": "New York", "NJ": "New Jersey", "TX": "Texas", "WA": "Washington"}
)
print("States:", df["State"].nunique())

df.columns = df.columns.str.lower().str.replace(" ", "_").str.replace("-", "_")

print("Rows after:", len(df))
print("Repeated row IDs:", df["row_id"].duplicated().sum())
print("Missing quantity:", df["quantity"].isna().sum())
print("Unreadable dates:", df[["order_date", "ship_date"]].isna().sum().sum())
print("Orders shipped before ordered:", (df["ship_date"] < df["order_date"]).sum())

df.to_csv("sales_clean.csv", index=False)
with sqlite3.connect("sales.db") as con:
    df.to_sql("sales", con, if_exists="replace", index=False)
