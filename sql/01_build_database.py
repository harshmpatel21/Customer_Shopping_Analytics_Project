"""
Build SQLite database from the shopping behavior CSV.
Run this once before running the SQL queries.
"""
import sqlite3
import pandas as pd
from pathlib import Path

CSV_PATH = Path(__file__).parent.parent / "data" / "shopping_behavior.csv"
DB_PATH = Path(__file__).parent.parent / "data" / "shopping.db"

df = pd.read_csv(CSV_PATH)

# Clean column names: lowercase, snake_case, no special chars
df.columns = (
    df.columns
    .str.lower()
    .str.replace(r"[^\w\s]", "", regex=True)
    .str.replace(r"\s+", "_", regex=True)
)

# Standardize Yes/No to 1/0 for cleaner SQL
for col in ["subscription_status", "discount_applied", "promo_code_used"]:
    df[col] = (df[col] == "Yes").astype(int)

con = sqlite3.connect(DB_PATH)
df.to_sql("transactions", con, if_exists="replace", index=False)

# Add indexes for the columns we filter/group on most
cur = con.cursor()
for col in ["category", "gender", "season", "location", "subscription_status"]:
    cur.execute(f"CREATE INDEX IF NOT EXISTS idx_{col} ON transactions({col});")
con.commit()

print(f"Database created: {DB_PATH}")
print(f"Rows loaded: {len(df):,}")
print(f"Columns: {list(df.columns)}")
con.close()
