# load.py
import os
import pandas as pd
from supabase import create_client
from dotenv import load_dotenv
import time
def get_supabase_client():
    """Initialize and return Supabase client."""
    load_dotenv()
    url=os.getenv("SUPABASE_URL")
    key=os.getenv("SUPABASE_KEY")
    if not url or not key:
        raise ValueError("Missing SUPABASE_URL or SUPABASE_KEY in .env")
    return create_client(url, key)
# Step 1: Create table if not exists
def create_table_if_not_exists():
    """Ensures the telco_churn_data table exists in Supabase."""
    print("ℹ Make sure the table 'telco_churn_data' exists in Supabase with columns:")
    print("""
        id BIGSERIAL PRIMARY KEY,
        tenure INTEGER,
        monthlycharges FLOAT,
        totalcharges FLOAT,
        churn TEXT,
        internetservice TEXT,
        contract TEXT,
        paymentmethod TEXT,
        tenure_group TEXT,
        monthly_charge_segment TEXT,
        has_internet_service INTEGER,
        is_multi_line_user INTEGER,
        contract_type_code INTEGER
    """)
# Step 2: Load CSV data into Supabase table
def load_to_supabase(staged_path: str, table_name: str = "telco_churn_data"):
    """Load transformed CSV into Supabase table in batches with error handling."""
    if not os.path.exists(staged_path):
        print(f" File not found: {staged_path}")
        return
    supabase = get_supabase_client()
    df = pd.read_csv(staged_path)
    df.columns = [c.lower() for c in df.columns]
    total_rows = len(df)
    batch_size = 200
    print(f" Loading {total_rows} rows into '{table_name}' in batches of {batch_size}...")
    for start in range(0, total_rows, batch_size):
        end = min(start + batch_size, total_rows)
        batch = df.iloc[start:end].copy()
        # 🔹 Convert NaN → None for Supabase
        batch = batch.where(pd.notnull(batch), None)
        records = batch.to_dict('records')
        retry_count = 0
        while retry_count < 3:
            try:
                response = supabase.table(table_name).insert(records).execute()
                if hasattr(response, "error") and response.error:
                    raise Exception(response.error)
                print(f" Inserted rows {start+1}-{end} of {total_rows}")
                break
            except Exception as e:
                retry_count += 1
                print(f" Error inserting batch {start+1}-{end}. Retry {retry_count}/3...")
                time.sleep(2)
                if retry_count == 3:
                    print(f" Failed to insert batch {start+1}-{end}: {e}")

    print(f" Finished loading data into '{table_name}'.")
# Step 3: Run as standalone script
if __name__ == "__main__":
    staged_csv_path = os.path.join("..", "data", "staged", "churn_transformed.csv")
    create_table_if_not_exists()
    load_to_supabase(staged_csv_path)