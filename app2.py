import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Superstore Sales Dashboard", layout="wide")


@st.cache_data
def load_data():
    return pd.read_csv("sales_clean.csv", parse_dates=["order_date"])


df = load_data()
st.title("Superstore sales dashboard")

# Filters
regions = sorted(df["region"].unique())
categories = sorted(df["category"].unique())
picked_regions = st.sidebar.multiselect("Region", regions, default=regions)
picked_categories = st.sidebar.multiselect("Category", categories, default=categories)
data = df[df["region"].isin(picked_regions) & df["category"].isin(picked_categories)]

if data.empty:
    st.info("Select at least one region and one category.")
    st.stop()

# Key numbers
sales = data["sales_price"].sum()
profit = data["profit"].sum()
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total sales", f"{sales:,.0f}")
c2.metric("Total profit", f"{profit:,.0f}")
c3.metric("Orders", f"{data['order_id'].nunique():,}")
c4.metric("Profit margin", f"{profit / sales:.2%}")

# Yearly trend and region comparison
left, right = st.columns(2)
yearly = data.groupby(data["order_date"].dt.year)[["sales_price", "profit"]].sum()
yearly.index = yearly.index.astype(str)
left.plotly_chart(px.bar(yearly, barmode="group", title="Sales and profit by year",
                         labels={"order_date": "Year", "value": "Amount"}))
by_region = data.groupby("region", as_index=False)["profit"].sum()
right.plotly_chart(px.bar(by_region, x="region", y="profit", title="Profit by region"))

# Where money is lost
left, right = st.columns(2)
by_sub = data.groupby("sub_category", as_index=False)["profit"].sum().sort_values("profit")
left.plotly_chart(px.bar(by_sub, x="profit", y="sub_category", orientation="h",
                         title="Profit by sub-category"))
by_disc = data.groupby("discount", as_index=False)["profit"].sum()
by_disc["discount"] = (by_disc["discount"] * 100).round().astype(int).astype(str) + "%"
right.plotly_chart(px.bar(by_disc, x="discount", y="profit", title="Profit by discount level"))

st.subheader("Top 10 products by sales")
top = data.groupby("product_name")[["sales_price", "profit"]].sum()
st.dataframe(top.nlargest(10, "sales_price").round(2))

# ---------- AI question box ----------
st.subheader("Ask your data (AI)")
st.caption("Answers use the full dataset, not the sidebar filters.")
api_key = st.text_input("Gemini API key", type="password")
question = st.text_input("Question", placeholder="Which state has the lowest profit?")

if st.button("Ask") and api_key and question:
    import sqlite3
    from google import genai

    prompt = f"""Write one SQLite SELECT query that answers the question.
Table: sales. Columns: {", ".join(df.columns)}.
sales_price is the total sales of the line. discount is a fraction (0.2 = 20%).
order_date is text like 2016-11-08 00:00:00.
Return only the SQL, with no explanation or markdown.
Question: {question}"""
    try:
        client = genai.Client(api_key=api_key)
        reply = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
        sql = reply.text.replace("```sql", "").replace("```", "").strip()
        st.code(sql, language="sql")
        if not sql.lower().startswith(("select", "with")):
            st.warning("Only read queries are allowed. Try rewording the question.")
        else:
            con = sqlite3.connect(":memory:")  # temporary copy, your data stays safe
            df.to_sql("sales", con, index=False)
            st.dataframe(pd.read_sql(sql, con))
            con.close()
    except Exception as e:
        st.error(f"Could not answer: {e}")
