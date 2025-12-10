# validate.py
import os
import pandas as pd
from supabase import create_client
from dotenv import load_dotenv
def get_supabase_client():
    load_dotenv()
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")
    if not url or not key:
        raise ValueError("Missing SUPABASE_URL or SUPABASE_KEY in .env")
    return create_client(url, key)
def load_staged_csv(path):
    if not os.path.exists(path):
        raise FileNotFoundError(f"CSV not found: {path}")
    df = pd.read_csv(path)
    df.columns = [c.lower() for c in df.columns]
    df = df.drop_duplicates()
    return df
def validate_data(staged_df, table_name="telco_churn_data"):
    supabase = get_supabase_client()
    missing_tenure = staged_df['tenure'].isna().sum()
    missing_monthly = staged_df['monthlycharges'].isna().sum()
    missing_total = staged_df['totalcharges'].isna().sum()
    # 2 Check unique row count matches original dataset
    unique_rows = staged_df.drop_duplicates().shape[0]
    total_rows = staged_df.shape[0]
    # 3 Fetch Supabase table row count (exact)
    response = supabase.table(table_name).select("id", count="exact").execute()
    if hasattr(response, "error") and response.error:
        raise Exception(f"Error fetching data from Supabase: {response.error}")
    supabase_rows = response.count if response.count is not None else 0
    # 4 Check all segments exist
    tenure_groups = staged_df['tenure_group'].dropna().unique()
    monthly_segments = staged_df['monthly_charge_segment'].dropna().unique()
    # 5 Check contract codes
    contract_codes = staged_df['contract_type_code'].unique()
    # Print validation summary
    print("====== Validation Summary ======")
    print(f"Missing 'tenure': {missing_tenure}")
    print(f"Missing 'MonthlyCharges': {missing_monthly}")
    print(f"Missing 'TotalCharges': {missing_total}")
    print(f"Total rows in CSV: {total_rows}")
    print(f"Unique rows in CSV: {unique_rows}")
    print(f"Rows in Supabase table: {supabase_rows}")
    print(f"Tenure groups found: {list(tenure_groups)}")
    print(f"Monthly charge segments found: {list(monthly_segments)}")
    print(f"Contract type codes found: {list(contract_codes)}")
    # Validation results
    valid = True
    if missing_tenure + missing_monthly + missing_total > 0:
        valid = False
        print(" Some key numeric columns have missing values.")
    if unique_rows != total_rows:
        valid = False
        print(" CSV has duplicate rows.")
    if total_rows != supabase_rows:
        valid = False
        print(" Row count mismatch between CSV and Supabase table.")
    if not set(tenure_groups).issubset({"New","Regular","Loyal","Champion"}):
        valid = False
        print(" Unexpected tenure groups found.")
    if not set(monthly_segments).issubset({"Low","Medium","High"}):
        valid = False
        print(" Unexpected monthly charge segments found.")
    if not set(contract_codes).issubset({0,1,2}):
        valid = False
        print("Contract type codes out of expected range {0,1,2}.")
    
    if valid:
        print(" All validations passed!")
    else:
        print(" Validation failed. Check above messages.")
if __name__ == "__main__":
    staged_csv_path = os.path.join("..", "data", "staged", "churn_transformed.csv")
    df = load_staged_csv(staged_csv_path)
    validate_data(df)