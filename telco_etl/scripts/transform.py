# transform.py
import os
import pandas as pd
def transform_data():
    # Base directory (project root)
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    raw_dir = os.path.join(base_dir, "data", "raw")
    staged_dir = os.path.join(base_dir, "data", "staged")
    os.makedirs(staged_dir, exist_ok=True)
    # Load raw CSV
    raw_path = os.path.join(raw_dir, "churn_raw.csv")
    df = pd.read_csv(raw_path)
    # Cleaning Tasks
    # Convert TotalCharges to numeric
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
    # Fill missing numeric values with median
    for col in ["tenure", "MonthlyCharges", "TotalCharges"]:
        df[col] = df[col].fillna(df[col].median())
    # Fill missing categorical values with 'Unknown'
    df.fillna("Unknown", inplace=True)
    # Feature Engineering
    # 1. tenure_group
    def tenure_group(tenure):
        if tenure <= 12:
            return "New"
        elif 13 <= tenure <= 36:
            return "Regular"
        elif 37 <= tenure <= 60:
            return "Loyal"
        else:
            return "Champion"
    df["tenure_group"] = df["tenure"].apply(tenure_group)
    # 2. monthly_charge_segment
    def monthly_segment(mc):
        if mc < 30:
            return "Low"
        elif 30 <= mc <= 70:
            return "Medium"
        else:
            return "High"
    df["monthly_charge_segment"] = df["MonthlyCharges"].apply(monthly_segment)
    # 3. has_internet_service
    df["has_internet_service"] = df["InternetService"].apply(lambda x: 0 if x == "No" else 1)
    # 4. is_multi_line_user
    df["is_multi_line_user"] = df["MultipleLines"].apply(lambda x: 1 if x == "Yes" else 0)
    # 5. contract_type_code
    contract_map = {"Month-to-month": 0, "One year": 1, "Two year": 2}
    df["contract_type_code"] = df["Contract"].map(contract_map).fillna(-1).astype(int)
    # Drop unnecessary fields
    df.drop(columns=["customerID", "gender"], inplace=True, errors="ignore")
    df = df.drop_duplicates()
    # Save transformed CSV
    staged_path = os.path.join(staged_dir, "churn_transformed.csv")
    df.to_csv(staged_path, index=False)
    print(f" Data transformed and saved at: {staged_path}")
    return staged_path
if __name__ == "__main__":
    transform_data()