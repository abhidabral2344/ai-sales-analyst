from getpass import getpass
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

url = URL.create("mysql+pymysql", username="root",
                 password=getpass("MySQL password: "),
                 host="localhost", database="sales_project")

df = pd.read_csv("sales_clean.csv", parse_dates=["order_date", "ship_date"])
df.to_sql("sales", create_engine(url), if_exists="replace", index=False)
print("Loaded rows:", len(df))
