import os
import pandas as pd
import matplotlib.pyplot as plt
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL

load_dotenv()
engine = create_engine(URL.create(
    "mysql+pymysql",
    username=os.environ["MYSQL_USER"],
    password=os.environ["MYSQL_PASSWORD"],
    host="localhost", port=3306, database="ok_energy",
))

df = pd.read_sql("SELECT period, value FROM crude_production ORDER BY period", engine)
df["rolling_12"] = df["value"].rolling(12).mean()   # smooths out monthly noise

plt.figure(figsize=(12, 5))
plt.plot(df["period"], df["value"], alpha=0.4, label="Monthly")
plt.plot(df["period"], df["rolling_12"], linewidth=2, label="12-month average")
plt.title("Oklahoma Crude Oil Production")
plt.xlabel("Year")
plt.ylabel("Thousand barrels (MBBL)")
plt.legend()
plt.tight_layout()
plt.savefig("production_trend.png", dpi=150)   # save it for your README
plt.show()