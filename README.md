# ETL-Pipeline-Titanic-TelcoChurn

ETL Pipeline: Titanic & Telco Churn
Overview

This repository contains two end-to-end ETL pipelines for:

Titanic Dataset – Passenger survival dataset.

Telco Customer Churn Dataset – Customer churn prediction for a telecom company (TeleConnect).

The ETL pipeline extracts raw data, transforms it with cleaning and feature engineering, loads it into Supabase, validates the data, and generates an analytics summary.

Folder Structure

Titanic ETL
```
titanic/
├─ data/
│  ├─ raw/         # Raw dataset (titanic_raw.csv)
│  ├─ staged/      # Transformed dataset
├─ scripts/
│  ├─ extract.py   # Extract raw Titanic dataset
│  ├─ transform.py # Transform & feature engineering
│  ├─ load.py      # Load into Supabase
```
Telco ETL
```
telco/
├─ data/
│  ├─ raw/         # Raw dataset (churn_raw.csv)
│  ├─ staged/      # Cleaned/transformed dataset
│  └─ processed/   # Analytics summaries
├─ scripts/
│  ├─ extract.py   # Extract raw Telco dataset
│  ├─ transform.py # Transform & feature engineering
│  ├─ load.py      # Load into Supabase
│  ├─ validate.py  # Data validation checks
│  └─ etl_analysis.py # Analytics and reporting
```
Environment Variables

Create a .env file in the root directory:
```
SUPABASE_URL=<your_supabase_url>
SUPABASE_KEY=<your_supabase_key>
```

Supabase is used as the cloud database for storing processed data.

Pipeline Steps
1️⃣ Extract (extract.py)

Load raw dataset:

Titanic: Using seaborn.load_dataset("titanic")

Telco: Download CSV churn_raw.csv to data/raw/

Save extracted data as CSV in the raw folder.

Returns the raw CSV path for the transform step.

Example: Titanic extract function
```
def extract_data():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, "data", "raw")
    os.makedirs(data_dir, exist_ok=True)
    df = sns.load_dataset("titanic")
    raw_path = os.path.join(data_dir, "titanic_raw.csv")
    df.to_csv(raw_path, index=False)
    return raw_path
```
2️⃣ Transform (transform.py)

Cleaning Tasks

Convert TotalCharges to numeric (spaces → NaN)

Fill missing numeric values using median

Fill missing categorical values with "Unknown"

Feature Engineering

tenure_group → "New", "Regular", "Loyal", "Champion"

monthly_charge_segment → "Low", "Medium", "High"

has_internet_service → 1 if DSL/Fiber, 0 if No

is_multi_line_user → 1 if MultipleLines = Yes, 0 otherwise

contract_type_code → Month-to-month:0, One year:1, Two year:2

Drop unnecessary columns

customerID, gender

Save transformed dataset to data/staged/.

3️⃣ Load (load.py)

Connect to Supabase using .env credentials.

Create table with schema:
```
id BIGSERIAL PRIMARY KEY,
tenure INTEGER,
MonthlyCharges FLOAT,
TotalCharges FLOAT,
Churn TEXT,
InternetService TEXT,
Contract TEXT,
PaymentMethod TEXT,
tenure_group TEXT,
monthly_charge_segment TEXT,
has_internet_service INTEGER,
is_multi_line_user INTEGER,
contract_type_code INTEGER
```

Batch insert rows (batch size = 200)

Convert NaN → None

Includes retry logic and error handling.

4️⃣ Validation (validate.py) – Telco only

Checks:

No missing values in tenure, MonthlyCharges, TotalCharges

Unique row count matches original CSV

Row count matches Supabase table

All segments (tenure_group, monthly_charge_segment) exist

Contract codes only {0,1,2}

Prints a validation summary.

5️⃣ Analytics (etl_analysis.py) – Telco only

Generate metrics:

Churn percentage

Average monthly charges per contract

Count of new, regular, loyal, champion customers

Internet service distribution

Create pivot tables and visualizations:

Churn vs Tenure Group

Churn rate by Monthly Charge Segment

Histogram of TotalCharges

Bar plot of Contract types

Save summary CSV to data/processed/analysis_summary.csv.

Requirements
```
Python >= 3.11
```
Libraries:
```
pandas
numpy
seaborn
supabase
python-dotenv
opendatasets
```

Install via:
```
pip install pandas numpy seaborn supabase python-dotenv opendatasets
```
Usage

Run ETL for Titanic
```
cd titanic/scripts
python extract.py
python transform.py
python load.py
```

Run ETL for Telco
```
cd telco/scripts
python extract.py
python transform.py
python load.py
python validate.py
python etl_analysis.py
```
Notes

Separate pipelines for Titanic and Telco make the repository modular.

Supabase connection details are managed via .env.

All data transformations are reproducible.

Analytics summary provides actionable insights for churn prediction.

This README covers full ETL pipeline, folder structure, .env setup, extraction, transformation, loading, validation, and analytics.
