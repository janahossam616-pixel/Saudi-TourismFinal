import os
import pyodbc
import pandas as pd

# 1. مسار الفولدر الرئيسي على الـ Desktop
BASE_FOLDER = r"C:\Users\hosam\Desktop\TOURISM MAIN FOLDER"

# 2. الاتصال بـ SQL Server
conn_str = (
    r"DRIVER={ODBC Driver 17 for SQL Server};"
    r"SERVER=.\SQLEXPRESS;"
    r"DATABASE=SaudiTourism_DW;"
    r"Trusted_Connection=yes;"
)
conn = pyodbc.connect(conn_str)

exports = {
    "Bronze": [
        "bronze.google_tourism_reviews",
        "bronze.lsahr_hotel_reviews",
        "bronze.booking_hotel_reviews",
        "bronze.hotel_listings",
        "bronze.landmark_images",
        "audit.load_log",
    ],
    "Silver": [
        "silver.google_tourism_reviews",
        "silver.lsahr_hotel_reviews",
        "silver.booking_hotel_reviews",
        "silver.hotel_listings",
        "silver.landmark_images",
        "silver.reject_log",
    ],
    "Gold": [
        "gold.dim_city",
        "gold.dim_source",
        "gold.dim_property",
        "gold.dim_landmark_images",
        "gold.fact_reviews",
        "gold.fact_hotel_listings",
    ],
    "Flatten Gold Dataset": [
        "semantic.vw_ai_nlp_dataset",
        "semantic.vw_city_tourism_kpis",
        "semantic.vw_hotel_pricing_vs_rating",
    ],
}

for folder_name, tables in exports.items():
    target_dir = os.path.join(BASE_FOLDER, folder_name)
    os.makedirs(target_dir, exist_ok=True)
    for table in tables:
        df = pd.read_sql(f"SELECT * FROM {table}", conn)
        file_name = table.replace(".", "_") + ".csv"
        out_path = os.path.join(target_dir, file_name)
        df.to_csv(out_path, index=False, encoding="utf-8-sig")
        print(f"Exported: {folder_name}/{file_name} ({len(df)} rows)")

conn.close()
print("\nDone! All CSVs exported successfully.")