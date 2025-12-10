# extract.py
import os
import pandas as pd
import shutil

def extract_data():
    # Project directories
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    raw_dir = os.path.join(base_dir, "data", "raw")
    os.makedirs(raw_dir, exist_ok=True)
    local_csv = r"C:\Users\Nishath Tabassum\OneDrive\Folder\Sessions\10-12-25\telco_etl\WA_Fn-UseC_-Telco-Customer-Churn.csv"
    # Copy to project raw folder
    raw_path = os.path.join(raw_dir, "churn_raw.csv")
    shutil.copy(local_csv, raw_path)

    print(f" Data extracted and saved at: {raw_path}")
    return raw_path

if __name__ == "__main__":
    extract_data()