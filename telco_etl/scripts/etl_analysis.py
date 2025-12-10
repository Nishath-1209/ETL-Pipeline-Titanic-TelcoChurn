# etl_analysis.py
import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from supabase import create_client
from dotenv import load_dotenv
# Initialize Supabase client
def get_supabase_client():
    load_dotenv()
    url = os.getenv("SUPABASE_URL")
    key = os.getenv("SUPABASE_KEY")
    if not url or not key:
        raise ValueError("Missing SUPABASE_URL or SUPABASE_KEY in .env")
    return create_client(url, key)
# Fetch Supabase table
def fetch_supabase_table(table_name="telco_churn_data"):
    supabase = get_supabase_client()
    response = supabase.table(table_name).select("*").execute()
    if hasattr(response, "error") and response.error:
        raise Exception(f"Error fetching data from Supabase: {response.error}")
    df = pd.DataFrame(response.data)
    return df
# Generate analysis
def generate_analysis(df):
    # Churn percentage
    churn_pct = df['churn'].value_counts(normalize=True).get('Yes', 0) * 100
    # Average monthly charges per contract
    avg_monthly_contract = df.groupby('contract')['monthlycharges'].mean().reset_index()
    # Count of customers by tenure group
    tenure_counts = df['tenure_group'].value_counts()
    # Internet service distribution
    internet_dist = df['internetservice'].value_counts()
    # Pivot: Churn vs Tenure Group
    churn_tenure_pivot = pd.pivot_table(
        df, 
        index='tenure_group', 
        columns='churn', 
        values='id', 
        aggfunc='count',
        fill_value=0
    ).reset_index()
    # Optional visualizations
    os.makedirs(os.path.join("..", "data", "processed"), exist_ok=True)
    output_dir = os.path.join("..", "data", "processed")

    # 1️⃣ Churn rate by Monthly Charge Segment
    plt.figure(figsize=(6,4))
    sns.barplot(x='monthly_charge_segment', y='churn', data=df.replace({'No':0,'Yes':1}).groupby('monthly_charge_segment')['churn'].mean().reset_index())
    plt.title("Churn Rate by Monthly Charge Segment")
    plt.ylabel("Churn Rate")
    plt.savefig(os.path.join(output_dir, "churn_by_monthly_segment.png"))
    plt.close()

    # 2️⃣ Histogram of TotalCharges
    plt.figure(figsize=(6,4))
    sns.histplot(df['totalcharges'], bins=50, kde=False)
    plt.title("Distribution of TotalCharges")
    plt.xlabel("TotalCharges")
    plt.savefig(os.path.join(output_dir, "hist_total_charges.png"))
    plt.close()

    # 3️⃣ Bar plot of Contract types
    plt.figure(figsize=(6,4))
    sns.countplot(x='contract', data=df)
    plt.title("Contract Types Distribution")
    plt.savefig(os.path.join(output_dir, "contract_types.png"))
    plt.close()
    summary = {
        'churn_percentage': [churn_pct],
        'total_customers': [len(df)]
    }
    summary_df = pd.DataFrame(summary)
    # Save pivot tables and distributions separately as CSV
    churn_tenure_pivot.to_csv(os.path.join(output_dir, "churn_vs_tenure_group.csv"), index=False)
    avg_monthly_contract.to_csv(os.path.join(output_dir, "avg_monthly_per_contract.csv"), index=False)
    tenure_counts.to_csv(os.path.join(output_dir, "customer_count_by_tenure_group.csv"))
    internet_dist.to_csv(os.path.join(output_dir, "internet_service_distribution.csv"))
    # Save main summary CSV
    summary_df.to_csv(os.path.join(output_dir, "analysis_summary.csv"), index=False)
    print(f"Analysis summary and visualizations saved to {output_dir}")
# Run analysis
if __name__ == "__main__":
    df = fetch_supabase_table()
    generate_analysis(df)