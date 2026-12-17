import os
import requests
import pandas as pd
from dotenv import load_dotenv
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from sqlalchemy import create_engine, URL

load_dotenv()
API_KEY = os.environ["EIA_API_KEY"]

# --- Extract ---
url = "https://api.eia.gov/v2/petroleum/crd/crpdn/data/"
params = {
    "api_key": API_KEY,
    "frequency": "monthly",
    "data[0]": "value",
    "facets[duoarea][]": "SOK",
    "facets[series][]": "MCRFPOK1",
    "length": 5000,
}

session = requests.Session()
retries = Retry(total=3, backoff_factor=2, status_forcelist=[429, 500, 502, 503, 504])
session.mount("https://", HTTPAdapter(max_retries=retries))

resp = session.get(url, params=params, timeout=90)
resp.raise_for_status()
df = pd.DataFrame(resp.json()["response"]["data"])
print(f"Pulled {len(df)} rows")

# --- Transform ---
df.columns = df.columns.str.replace("-", "_")
df["value"] = pd.to_numeric(df["value"], errors="coerce")
df["period"] = pd.to_datetime(df["period"])
df = df.dropna(subset=["value"]).sort_values("period")

# --- Load ---

db_url = URL.create(
    "mysql+pymysql",
    username=os.environ["MYSQL_USER"],
    password=os.environ["MYSQL_PASSWORD"],
    host="localhost",
    port=3306,
    database="ok_energy",
)
engine = create_engine(db_url)
df.to_sql("crude_production", engine, if_exists="replace", index=False)
print(f"Loaded {len(df)} rows into MySQL")